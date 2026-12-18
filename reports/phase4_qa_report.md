# Phase 4 — Deployment & Testing Evidence

## Scope
Empat halaman Streamlit, input domain, integrasi pipeline asli, rekomendasi default sesuai Phase 3, dan eksekusi lokal. Tidak melakukan training ulang, mengubah fitur, atau menggunakan test set untuk tuning.

## Environment
- Python 3.12.16 / scikit-learn 1.8.0
- Streamlit 1.52.2 / Altair 6.4.0
- pytest 9.2.0
- Model asli Phase 3 diverifikasi berdasarkan SHA-256 (frozen joblib)

## Hasil
- 36 automated tests: PASS 36, FAIL 0.
- Unit/contract tests: 30 passed.
- Streamlit AppTest: 6 passed.
- Streamlit local server: HTTP GET /_stcore/health = 200, body 'ok'.
- Satu warning dari plugin anyio tentang alias pytest yang deprecated; tidak menyebabkan failure.

| ID | Skenario | Expected | Actual | Status |
|---|---|---|---|---|
| TC-01 | Prediksi A, input valid | Pipeline SVR + median 12; SVR default | Sesuai | PASS |
| TC-02 | Prediksi B, input valid | Pipeline SVR + G2 baseline; G2 default | Sesuai | PASS |
| TC-03 | G1/G2 pada batas 0/20 (empat kombinasi) | Diterima; baseline = G2, SVR finite | Sesuai | PASS |
| TC-04 | G1/G2 -1, 21, desimal, string, bool, null | Ditolak | Sesuai | PASS |
| TC-05 | Kode studytime/failures/traveltime di luar domain | Ditolak | Sesuai | PASS |
| TC-06 | Kategori non yes/no atau null | Ditolak | Sesuai | PASS |
| TC-07 | Fitur hilang/berlebih; G3/absences masuk; skenario invalid | Ditolak | Sesuai | PASS |
| TC-08 | Urutan input terbalik | Urutan fitur canonical dan prediksi sama | Sesuai | PASS |
| TC-09 | Input sama diulang | Prediksi deterministik | Sesuai | PASS |
| TC-10 | File model diubah | Checksum gagal, model ditolak | Sesuai | PASS |
| TC-11 | Navigasi empat halaman | Halaman terbuka tanpa exception | Sesuai (AppTest) | PASS |
| TC-12 | Form skenario A kemudian B | Hasil A sesuai; hasil lama terhapus; G2=20 memberi baseline 20 | Sesuai (AppTest) | PASS |
| TC-13 | Ganti skenario evaluasi ke B | MAE SVR 0.688 | Sesuai (AppTest) | PASS |
| TC-14 | Server Streamlit boot + HTTP health | Status 200 | 200 ok | PASS |

Test parametrized dihitung sebagai test individual di XML; tabel di atas mengelompokkan test. Health check terpisah dari 36 tests. Hasil rujukan: test-results.xml.

## Manual UAT (belum diuji)
- Visual layout desktop/mobile dan interaksi browser aktual. Chromium lokal tidak tersedia dan akses unduhan browser ditolak; AppTest memverifikasi fungsi, bukan tampilan visual.
- Deployment pada Windows pengguna.
- Deployment publik Streamlit Community Cloud dan tes URL dari device lain. Tidak dipublikasikan pada phase ini.

## Acceptance criteria
- Aplikasi berjalan lokal, form menggunakan seluruh fitur sesuai skenario, output konsisten dengan pipeline asli.
- Dashboard dan evaluasi menunjukkan angka aktual fase sebelumnya, bukan hasil simulasi.
- Input invalid ditolak; prediksi raw di luar rentang diberi peringatan; baseline dan SVR dibedakan.
- Tujuan prediksi, keterbatasan, data source, dan scope akademik jelas.

## Rekomendasi selanjutnya
Lakukan manual UAT di Windows, dokumentasikan screenshot sendiri sebagai bukti demo, siapkan laporan/presentasi Phase 5, lalu pertimbangkan deployment online dengan contoh data saja.
