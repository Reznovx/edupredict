import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from predictor import Predictor, ContractError, ROOT

st.set_page_config(page_title="EduPredict | Student Performance",page_icon="🎓",layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1280px; padding-top: 2.3rem; padding-bottom: 3rem;}
[data-testid="stMetric"] {background: #fff; border: 1px solid #dbe4ef; border-radius: 12px; padding: 14px 18px;}
[data-testid="stSidebar"] {background: #edf3fa;}
[data-testid="stMetricValue"] {font-weight: 650; letter-spacing: -0.04em;}
h1,h2,h3 {letter-spacing: -0.025em;}
</style>
""",unsafe_allow_html=True)

@st.cache_resource
def service():
    return Predictor()

@st.cache_data
def table(path):
    return pd.read_csv(ROOT/path)

@st.cache_data
def dataset_summary():
    return json.loads((ROOT/"data/summary.json").read_text(encoding="utf-8"))

def chart(data,x,y,x_title,y_title,color="#2563eb",sort=None):
    return alt.Chart(data).mark_bar(color=color,cornerRadiusEnd=3).encode(
        x=alt.X(x,title=x_title,sort=sort),y=alt.Y(y,title=y_title),
        tooltip=[alt.Tooltip(x,title=x_title),alt.Tooltip(y,title=y_title,format=".3f")]
    ).properties(height=260).configure_view(stroke=None)

def scenario_label(v):
    return {"A":"A — Prediksi awal","B":"B — Prediksi setelah G2"}[v]

def section_header(title,description):
    st.title(title)
    st.caption(description)

def metrics_for(s,model="SVR"):
    t=table("reports/holdout_metrics.csv")
    return t[(t.scenario==s)&(t.model==model)].iloc[0]

with st.sidebar:
    st.markdown("## 🎓 EduPredict")
    st.caption("Student Academic Performance")
    st.divider()
    page=st.radio("Navigasi",["Dashboard","Data Exploration","Model Evaluation","Student Prediction"],
                  label_visibility="collapsed",key="nav")
    st.divider()
    st.caption("Dataset UCI Student Performance • Bahasa Portugis")
    st.caption("Demonstrasi akademik. Bukan penilaian rapor atau keputusan kelulusan.")

if page=="Dashboard":
    section_header("Dashboard","Ringkasan dataset dan hasil evaluasi model prediksi nilai akhir.")
    d=dataset_summary()
    a,b=metrics_for("A"),metrics_for("B")
    cols=st.columns(4)
    cols[0].metric("Total observasi",d["rows"])
    cols[1].metric("Training",d["training_rows"])
    cols[2].metric("Holdout",d["test_rows"])
    cols[3].metric("Target nilai","0–20")
    st.markdown("### Performa pada data holdout")
    c1,c2=st.columns(2)
    for col,s,r in [(c1,"A",a),(c2,"B",b)]:
        with col:
            with st.container(border=True):
                st.subheader(scenario_label(s))
                st.caption("9 fitur sebelum nilai periode tersedia" if s=="A" else "11 fitur termasuk nilai G1 dan G2")
                c=st.columns(2)
                c[0].metric("MAE SVR",f"{r.mae:.3f}")
                c[1].metric("R² SVR",f"{r.r2:.3f}")
                st.markdown("**Default:** SVR — RBF" if s=="A" else "**Default:** G2 baseline")
                st.caption("Skenario A: model cenderung overpredict nilai rendah." if s=="A" else "Baseline G2 memiliki MAE sedikit lebih rendah daripada SVR.")
    st.markdown("### Distribusi nilai akhir — training set")
    st.altair_chart(chart(table("data/grade_distribution.csv"),"grade:O","count:Q","G3 (0–20)","Jumlah observasi",sort=list(range(21))),width="stretch")
    st.info("Data berasal dari dua sekolah Portugal. Model belum divalidasi untuk siswa SMP Indonesia. Hasil tidak digunakan sebagai satu-satunya dasar pendampingan.")

elif page=="Data Exploration":
    section_header("Data Exploration","Eksplorasi agregat dari 519 observasi training, tanpa memuat data individu.")
    d=dataset_summary()
    c=st.columns(4)
    c[0].metric("Atribut",d["columns"])
    c[1].metric("Missing values",d["missing_values"])
    c[2].metric("Duplikasi",d["duplicate_rows"])
    c[3].metric("Mean G3 training",f"{d['training_mean_G3']:.2f}")
    p1,p2=st.columns(2)
    with p1:
        st.markdown("### Distribusi G3")
        st.altair_chart(chart(table("data/grade_distribution.csv"),"grade:O","count:Q","Nilai akhir","Jumlah",sort=list(range(21))),width="stretch")
    with p2:
        st.markdown("### Waktu belajar")
        g=table("data/studytime.csv").assign(category=lambda d:d.studytime.map({1:"<2 jam",2:"2–5 jam",3:"5–10 jam",4:">10 jam"}))
        st.altair_chart(chart(g,"category:N","mean:Q","Waktu belajar per minggu","Mean G3",color="#0f766e",sort=["<2 jam","2–5 jam","5–10 jam",">10 jam"]),width="stretch")
        st.caption("Jumlah per kategori: "+", ".join(f"{r.category}: {r.count}" for r in g.itertuples()))
    st.markdown("### Korelasi Pearson terhadap G3")
    corr=table("data/correlation.csv").sort_values("correlation",ascending=False)
    st.altair_chart(alt.Chart(corr).mark_bar(cornerRadiusEnd=3).encode(
        y=alt.Y("feature:N",sort="-x",title=None),x=alt.X("correlation:Q",title="Korelasi",scale=alt.Scale(domain=[-1,1])),
        color=alt.condition("datum.correlation >= 0",alt.value("#2563eb"),alt.value("#d97706")),
        tooltip=["feature",alt.Tooltip("correlation:Q",format=".3f")]).properties(height=250).configure_view(stroke=None),width="stretch")
    st.caption("Absensi hanya dianalisis secara retrospektif; tidak digunakan sebagai input. Korelasi bukan sebab-akibat.")
    st.markdown("### Data dictionary")
    schema=table("data/data_dictionary.csv")
    show=st.toggle("Tampilkan hanya fitur model dan target",value=True,key="dict_filter")
    if show: schema=schema[schema.role!="excluded"]
    st.dataframe(schema[["column","type","description_id","domain","role"]],hide_index=True,width="stretch")
    st.markdown("[Sumber dataset: UCI Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance) · CC BY 4.0")

elif page=="Model Evaluation":
    section_header("Model Evaluation","Cross-validation Phase 2 dan hasil holdout Phase 3.")
    s=st.radio("Skenario",["A","B"],format_func=scenario_label,horizontal=True,key="eval_scenario")
    r=metrics_for(s); baseline=metrics_for(s,"Median baseline" if s=="A" else "G2 baseline")
    c=st.columns(3)
    c[0].metric("MAE SVR",f"{r.mae:.3f}")
    c[1].metric("RMSE SVR",f"{r.rmse:.3f}")
    c[2].metric("R² SVR",f"{r.r2:.3f}")
    tabs=st.tabs(["Holdout metrics","Cross-validation & tuning","Error & interpretasi"])
    with tabs[0]:
        h=table("reports/holdout_metrics.csv")
        h=h[h.scenario==s]
        st.altair_chart(chart(h,"model:N","mae:Q","Metode","MAE (lebih rendah lebih baik)",sort="-y"),width="stretch")
        st.dataframe(h[["model","n","mae","rmse","r2","bias_pred_minus_actual","within_1_point"]].round(4),
                     hide_index=True,width="stretch")
        st.caption(f"MAE baseline pembanding: {baseline.mae:.4f}. Bias = predicted − actual. Skor R² bukan persentase accuracy.")
        st.image(str(ROOT/"reports/figures/01_actual_vs_predicted.png"),caption="Actual vs predicted — data holdout")
    with tabs[1]:
        cv=table("reports/cv_comparison.csv")
        cv=cv[cv.scenario==s]
        st.dataframe(cv[["model","cv_mae","cv_rmse","cv_r2","best_params"]].round(4),hide_index=True,width="stretch")
        st.caption("5-fold CV, 650 candidate fits pada dua skenario; tidak menggunakan test set.")
        with st.expander("Ruang pencarian hyperparameter"):
            cfg=json.loads((ROOT/"config/search_space.json").read_text(encoding="utf-8"))
            st.json(cfg["search_space"])
    with tabs[2]:
        imp=table("reports/permutation_importance.csv")
        imp=imp[imp.scenario==s]
        st.markdown("#### Permutation importance")
        st.altair_chart(alt.Chart(imp).mark_bar(color="#0f766e").encode(
            x=alt.X("mean_mae_increase:Q",title="Kenaikan MAE"),
            y=alt.Y("feature:N",sort="-x",title=None),
            tooltip=["feature",alt.Tooltip("mean_mae_increase:Q",format=".4f")]
        ).properties(height=300).configure_view(stroke=None),width="stretch")
        st.caption("30 pengacakan per fitur; bukan bukti sebab-akibat.")
        grade=table("reports/grade_band_errors.csv")
        st.dataframe(grade[grade.scenario==s][["model","actual_grade_band","n","mae","bias_pred_minus_actual"]].round(4),hide_index=True,width="stretch")
        st.image(str(ROOT/"reports/figures/02_residuals.png"),caption="Residual pada data holdout")
        st.image(str(ROOT/"reports/figures/04_grade_band_mae.png"),caption="Error per rentang nilai")
        st.caption("Rentang nilai hanya untuk analisis, bukan aturan kelulusan.")

elif page=="Student Prediction":
    section_header("Student Prediction","Perkirakan nilai G3 menggunakan pipeline terlatih. Input berupa profil contoh tanpa nama atau ID siswa.")
    try:
        predictor=service()
    except (OSError,ValueError,KeyError,ImportError) as exc:
        st.error(f"Model tidak dapat dimuat: {exc}")
        st.stop()
    s=st.radio("Waktu prediksi",["A","B"],format_func=scenario_label,horizontal=True,key="predict_scenario")
    st.caption("Skenario A memakai 9 fitur; skenario B menambahkan G1 dan G2 setelah periode kedua.")
    with st.form(key=f"predict_form_{s}",border=True):
        st.markdown("#### Kebiasaan belajar & riwayat akademik")
        c1,c2,c3=st.columns(3)
        values={}
        values["studytime"]=c1.selectbox("Waktu belajar / minggu",[1,2,3,4],index=1,format_func=lambda x:{1:"<2 jam",2:"2–5 jam",3:"5–10 jam",4:">10 jam"}[x],key=f"{s}_studytime")
        values["failures"]=c2.selectbox("Riwayat kegagalan kelas (kode)",[0,1,2,3],help="Kode 0–3 pada dataset asli; definisi sumber kurang konsisten.",key=f"{s}_failures")
        values["traveltime"]=c3.selectbox("Waktu perjalanan ke sekolah",[1,2,3,4],format_func=lambda x:{1:"<15 menit",2:"15–30 menit",3:"30–60 menit",4:">60 menit"}[x],key=f"{s}_traveltime")
        st.markdown("#### Dukungan dan aktivitas")
        cols=st.columns(3)
        labels={"schoolsup":"Dukungan sekolah","famsup":"Dukungan keluarga","paid":"Kelas tambahan berbayar",
                "activities":"Ekstrakurikuler","higher":"Minat pendidikan tinggi","internet":"Akses internet di rumah"}
        defaults={"schoolsup":"no","famsup":"yes","paid":"no","activities":"yes","higher":"yes","internet":"yes"}
        for i,(key,label) in enumerate(labels.items()):
            values[key]=cols[i%3].selectbox(label,["yes","no"],index=0 if defaults[key]=="yes" else 1,format_func=lambda x:"Ya" if x=="yes" else "Tidak",key=f"{s}_{key}")
        if s=="B":
            st.markdown("#### Nilai akademik sebelumnya")
            col1,col2=st.columns(2)
            values["G1"]=col1.number_input("G1 · Nilai periode pertama",min_value=0,max_value=20,value=14,step=1,key="B_G1")
            values["G2"]=col2.number_input("G2 · Nilai periode kedua",min_value=0,max_value=20,value=16,step=1,key="B_G2")
        st.caption("Nilai awal formulir merupakan contoh. Ubah sesuai skenario yang ingin diuji.")
        submitted=st.form_submit_button("Prediksi nilai akhir",type="primary",width="stretch")
    if submitted:
        try:
            result=predictor.predict(s,values)
        except (ContractError,ValueError) as exc:
            st.error(str(exc))
        else:
            st.markdown("### Hasil prediksi")
            r=st.columns(3)
            r[0].metric(f"Default — {result.recommended_method}",f"{result.recommended_value:.2f} / 20")
            r[1].metric("SVR terlatih",f"{result.svr:.2f} / 20")
            r[2].metric(result.baseline_method,f"{result.baseline_value:.2f} / 20")
            if result.outside_grade_range:
                st.warning("SVR menghasilkan nilai di luar 0–20. Nilai mentah ditampilkan transparan, bukan diubah menjadi nilai rapor.")
            st.caption("Hasil berasal dari input terakhir yang dikirim; tidak disimpan sebagai data siswa.")
            st.info("Dasar pilihan default adalah CV MAE Phase 2, bukan pemilihan ulang berdasarkan holdout.")
    st.warning("Khusus prediksi awal, model cenderung melebihkan nilai siswa aktual rendah. Gunakan hanya sebagai demonstrasi/diskusi pendampingan dan jangan sebagai penetapan nilai, kelulusan, atau keputusan otomatis.")
