# EduPredict — Phase 2: Model Development & Hyperparameter Tuning

## Metode
Dataset dan split Phase 1 diverifikasi. 519 training, 130 holdout tidak dievaluasi.
KFold 5-fold shuffle seed 42; pipeline encoding dan scaling dilatih dalam fold. GridSearchCV refit dengan MAE. 
RF menggunakan grid 24 kandidat yang lebih kecil daripada usulan awal untuk menekan waktu CPU; SVR gamma hanya diuji pada RBF.
CV fits: 650 kandidat-fit, di luar refit dan baseline.

## Perbandingan CV
| Skenario | Algoritma | MAE | SD MAE | RMSE | R² |
|---|---|---:|---:|---:|---:|
| A | SVR | 2.0173 | 0.1395 | 2.7863 | 0.2398 |
| A | Ridge | 2.0736 | 0.1525 | 2.8244 | 0.2145 |
| A | Random Forest | 2.0929 | 0.1600 | 2.7655 | 0.2496 |
| A | Median baseline | 2.4064 | 0.2412 | 3.2253 | -0.0145 |
| B | G2 baseline | 0.7899 | 0.0889 | 1.3358 | 0.8246 |
| B | SVR | 0.8092 | 0.1129 | 1.2884 | 0.8385 |
| B | Ridge | 0.8166 | 0.1087 | 1.2787 | 0.8404 |
| B | Random Forest | 0.8432 | 0.1213 | 1.2854 | 0.8371 |
| B | Median baseline | 2.4064 | 0.2412 | 3.2253 | -0.0145 |

![CV MAE](figures/cv_mae_comparison.png)

## Model terpilih
- A: SVR; MAE CV 2.0173; best params {"model__C": 1, "model__epsilon": 1, "model__gamma": "scale", "model__kernel": "rbf"}.
  Baseline terbaik: Median baseline (2.4064); model lebih baik pada CV: True.
- B: SVR; MAE CV 0.8092; best params {"model__C": 1, "model__epsilon": 0.1, "model__kernel": "linear"}.
  Baseline terbaik: G2 baseline (0.7899); model lebih baik pada CV: False.

## Keterbatasan dan berikutnya
Skor CV dipakai untuk tuning, bukan kinerja test final. Phase 3 mengevaluasi holdout, baseline, residual dan kesalahan pada siswa dengan nilai rendah.
Dataset historis Portugal; tidak mewakili SMP Indonesia. Waktu pengisian kuesioner tidak jelas. Skenario A/B berupa eksperimen proxy. Tidak membuktikan kausalitas atau fairness.
