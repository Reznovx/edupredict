import copy
import math
import shutil
from pathlib import Path
import pytest
import pandas as pd
from predictor import Predictor, ContractError, ROOT

A={"studytime":2,"failures":0,"traveltime":1,"schoolsup":"no","famsup":"yes","paid":"no",
   "activities":"yes","higher":"yes","internet":"yes"}
B={**A,"G1":14,"G2":16}

@pytest.fixture(scope="module")
def engine():
    return Predictor()

@pytest.mark.parametrize("scenario,values,expected",[("A",A,"SVR"),("B",B,"G2 baseline")])
def test_valid_contract_and_model(engine,scenario,values,expected):
    result=engine.predict(scenario,values)
    assert result.recommended_method==expected
    X=pd.DataFrame([values],columns=engine.contract["scenarios"][scenario]["features"])
    assert result.svr==pytest.approx(engine.models[scenario].predict(X)[0])
    assert math.isfinite(result.svr)
    assert result.outside_grade_range==(not 0<=result.svr<=20)
    assert result.baseline_value==(12 if scenario=="A" else values["G2"])
    assert result.recommended_value==(result.svr if scenario=="A" else values["G2"])

@pytest.mark.parametrize("g1,g2",[(0,0),(0,20),(20,0),(20,20)])
def test_boundary_grades(engine,g1,g2):
    result=engine.predict("B",{**B,"G1":g1,"G2":g2})
    assert result.recommended_value==g2 and math.isfinite(result.svr)

@pytest.mark.parametrize("field,value",[("G1",-1),("G2",21),("G1",1.5),("G2","20"),
    ("G1",True),("G2",None),("studytime",0),("studytime",5),("failures",-1),("failures",4),
    ("traveltime",5),("schoolsup","maybe"),("internet","YES"),("internet",None),("studytime",True)])
def test_invalid_domain(engine,field,value):
    with pytest.raises(ContractError):engine.predict("B",{**B,field:value})

@pytest.mark.parametrize("scenario,values",[("A",B),("B",A),("Z",A),("A",{**A,"G3":10}),
    ("A",{**A,"absences":0}),("B",{k:v for k,v in B.items() if k!="internet"})])
def test_schema_errors(engine,scenario,values):
    with pytest.raises(ContractError):engine.predict(scenario,values)

def test_reordered_keys_are_canonical(engine):
    rev=dict(reversed(list(B.items())))
    assert engine.predict("B",B)==engine.predict("B",rev)

def test_deterministic(engine):
    assert engine.predict("A",A)==engine.predict("A",A)

def test_tampered_bundle_rejected(tmp_path):
    shutil.copytree(ROOT/"models",tmp_path/"models")
    p=tmp_path/"models/best_model_A.joblib"; p.write_bytes(p.read_bytes()+b"x")
    with pytest.raises(ContractError,match="Integritas"):Predictor(tmp_path)
