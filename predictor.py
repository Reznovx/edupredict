"""Read-only inference using the exact Phase 3 model artifacts."""
from pathlib import Path
from dataclasses import dataclass
from numbers import Integral
import hashlib
import importlib.metadata
import json
import math
import joblib
import pandas as pd
from sklearn.svm import SVR

ROOT = Path(__file__).resolve().parent

class ContractError(ValueError):
    """Invalid request or incompatible artifact."""

@dataclass(frozen=True)
class Prediction:
    scenario: str
    recommended_method: str
    recommended_value: float
    svr: float
    baseline_method: str
    baseline_value: float
    outside_grade_range: bool

class Predictor:
    def __init__(self, root=ROOT):
        self.root=Path(root).resolve()
        self.contract=json.loads((self.root/"models/deployment_contract.json").read_text(encoding="utf-8"))
        meta=json.loads((self.root/"models/model_metadata.json").read_text(encoding="utf-8"))
        if self.contract["model_versions"]!=meta["versions"] or self.contract["grade_range"]!=[0,20]:
            raise ContractError("Metadata Phase 3 tidak konsisten.")
        for package,expected in self.contract["model_versions"].items():
            if package=="python":
                continue
            actual=importlib.metadata.version(package)
            if actual!=expected:
                raise ContractError(f"Versi {package}={actual}; model memerlukan {expected}. Instal requirements.txt.")
        self.models={}
        for name in ("A","B"):
            row=self.contract["scenarios"][name]
            phase2=meta["scenarios"][name]
            expected_file=f"models/best_model_{name}.joblib"
            if row["svr_file"]!=expected_file or row["svr_sha256"]!=phase2["sha256"] or row["features"]!=phase2["features"]:
                raise ContractError("Kontrak model tidak konsisten.")
            p=self.root/expected_file
            if hashlib.sha256(p.read_bytes()).hexdigest()!=row["svr_sha256"]:
                raise ContractError(f"Integritas model {name} tidak cocok.")
            # Only the bundled self-trained files are loaded. Never accept user-uploaded joblib.
            model=joblib.load(p)
            if list(model.feature_names_in_)!=row["features"] or not isinstance(model.named_steps["model"],SVR):
                raise ContractError("Fitur atau tipe model tidak cocok.")
            self.models[name]=model

    def validate(self, scenario, values):
        if scenario not in self.contract["scenarios"]:
            raise ContractError("Skenario tidak valid.")
        if not isinstance(values,dict):
            raise ContractError("Input harus berupa dictionary.")
        features=self.contract["scenarios"][scenario]["features"]
        missing=set(features)-set(values)
        extra=set(values)-set(features)
        if missing or extra:
            raise ContractError(f"Input tidak sesuai: missing={sorted(missing)}, extra={sorted(extra)}.")
        clean={}
        for key in features:
            value=values[key]; domain=self.contract["input_domains"][key]
            if isinstance(domain,dict):
                if isinstance(value,bool) or not isinstance(value,Integral) or not domain["min"]<=value<=domain["max"]:
                    raise ContractError(f"{key} harus bilangan bulat dalam rentang 0–20.")
                value=int(value)
            elif isinstance(domain[0],int):
                if isinstance(value,bool) or not isinstance(value,Integral) or value not in domain:
                    raise ContractError(f"Kode {key} tidak valid. Pilihan: {domain}.")
                value=int(value)
            elif not isinstance(value,str) or value not in domain:
                raise ContractError(f"{key} harus 'yes' atau 'no'.")
            clean[key]=value
        return pd.DataFrame([clean],columns=features)

    def predict(self,scenario,values):
        X=self.validate(scenario,values)
        info=self.contract["scenarios"][scenario]
        svr=float(self.models[scenario].predict(X)[0])
        if not math.isfinite(svr):
            raise ContractError("Prediksi tidak finite.")
        baseline=float(info["training_median"] if scenario=="A" else X.iloc[0]["G2"])
        recommended=svr if info["recommended_default"]=="SVR" else baseline
        return Prediction(scenario,info["recommended_default"],recommended,svr,
                          info["comparison_baseline"],baseline,not(0<=svr<=20))
