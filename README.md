# EduPredict | Phase 4 — Deployment & Functional Testing

Aplikasi Streamlit lokal untuk demonstrasi Student Academic Performance Prediction. Menggunakan dua pipeline SVR asli (frozen) dari Phase 3, lengkap dengan encoding dan scaling. Tidak melakukan training ulang. Target G3 adalah nilai akhir Bahasa Portugis pada dataset UCI dengan skala 0–20.

## 1. Menjalankan di Windows (VS Code / CMD)

Ekstrak ZIP, buka folder `edupredict-phase4` (pastikan terminal berada pada folder yang berisi app.py), kemudian jalankan:

```bat
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py
```

Buka http://localhost:8501 di browser. Python 3.12 dan dependensi yang sudah dipin direkomendasikan karena artefak model dilatih dengan scikit-learn 1.8.0. Tidak membutuhkan GPU, internet ketika runtime, layanan database, maupun ZIP training lain. Untuk menghentikan aplikasi tekan Ctrl+C.

Jika port 8501 sudah dipakai, jalankan dengan `--server.port 8502`. Bila versi package berbeda, buat virtual environment bersih dan pasang requirements; predictor menolak versi yang tidak cocok guna menghindari ketidakcocokan joblib.

## 2. Fitur dan alur

- **Dashboard:** jumlah observasi, train/holdout, MAE dan R², ringkasan tiap skenario.
- **Data Exploration:** agregat 519 baris training (distribusi, waktu belajar, korelasi) dan data dictionary yang dapat difilter.
- **Model Evaluation:** tabel hasil holdout dan baseline, CV tiga model, ruang pencarian, permutation importance, residual, dan error per rentang nilai.
- **Student Prediction:** pilih A (9 fitur) atau B (11 fitur); isi input lalu Prediksi nilai akhir. Model menghasilkan nilai asli SVR dan baseline pembanding. A memakai SVR sebagai default; B memakai G2 baseline sebagai default berdasar MAE CV, dengan SVR sebagai pembanding. Hasil di luar 0–20 ditampilkan dengan warning tanpa clipping.

Form berisi profil contoh yang bisa diubah. Baseline A adalah median 12 dari training; baseline B = G2. Nilai G1/G2 wajib 0–20 bilangan bulat pada B, tidak diterima pada A. Semua input diperiksa terhadap kontrak. Pipeline hanya dimuat dari file joblib hasil training sendiri; tidak ada fitur upload model. Checksum mendeteksi perubahan file, bukan membuktikan provenance secara kriptografis.

## 3. Functional testing

```bat
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m pytest -q --junitxml=reports/test-results.xml
```

Hasil QA tersedia di reports/phase4_qa_report.md dan reports/test-results.xml.

## 4. Opsi deployment online (belum dilakukan)

Setelah local demo berhasil, buat repository GitHub berisi seluruh folder app (termasuk models, reports, data, config, .streamlit dan requirements.txt) dengan app.py di root. Jangan upload virtual environment atau data siswa pribadi. Di https://share.streamlit.io, pilih Create app, tentukan repository, branch dan app.py sebagai entrypoint. Gunakan Advanced settings untuk memilih Python 3.12, lalu deploy. Verifikasi bahwa semua halaman dan dua skenario bekerja di URL yang diberikan. Jangan gunakan aplikasi publik untuk data siswa sungguhan.

Rujukan: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

## 5. Struktur project

```
edupredict-phase4/
├── app.py
├── predictor.py
├── requirements.txt
├── requirements-dev.txt
├── .streamlit/config.toml
├── config/
├── data/                     # agregat training + data dictionary
├── models/                   # contract, metadata, 2 frozen SVR pipelines
├── reports/                  # CV, holdout, grafik dan QA evidence
└── tests/                    # backend dan Streamlit AppTest
```

## 6. Keterbatasan

Dataset historis dua sekolah Portugal, satu mata pelajaran, belum mewakili siswa SMP Indonesia. Skenario awal adalah eksperimen proxy karena waktu pengisian kuesioner tidak lengkap. Error pada kelompok nilai rendah lebih besar dan cenderung overprediction. Prediksi harus dianggap demonstrasi akademik, bukan nilai rapor, keputusan kelulusan, diagnosis, atau rekomendasi otomatis.

Aplikasi tidak meminta nama, NIS atau identitas siswa, tidak menyimpan prediksi pengguna, tidak mengirim input ke API eksternal. Hanya agregat training dan evaluasi yang disertakan; CSV mentah dan prediksi holdout individual tidak dibundel. Data bersumber dari UCI Student Performance (Cortez, 2008), CC BY 4.0; atribusi di data/raw/SOURCE.md.
