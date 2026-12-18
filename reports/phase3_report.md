# EduPredict — Phase 3: Evaluation & Interpretation

## Protokol
Dua pipeline terpilih Phase 2 dievaluasi pada 130 holdout asli. Tidak ada fit ulang, tuning, clipping atau seleksi fitur menggunakan test set. Median dihitung hanya dari training.
Metrik utama MAE; RMSE dan R² pendukung. Bias = prediksi minus aktual.

## Holdout metrics
| scenario | model | n | mae | rmse | r2 | bias_pred_minus_actual | within_1_point |
|---|---|---|---|---|---|---|---|
| A | SVR | 130 | 2.019 | 2.7591 | 0.2194 | -0.1823 | 0.3231 |
| A | Median baseline | 130 | 2.3692 | 3.1428 | -0.0128 | -0.3538 | 0.4154 |
| B | SVR | 130 | 0.6879 | 1.1136 | 0.8728 | 0.053 | 0.8308 |
| B | Median baseline | 130 | 2.3692 | 3.1428 | -0.0128 | -0.3538 | 0.4154 |
| B | G2 baseline | 130 | 0.6769 | 1.1701 | 0.8596 | -0.3385 | 0.9385 |

![Perbandingan MAE](figures/03_holdout_mae.png)

## Actual versus predicted dan residual
![Actual vs predicted](figures/01_actual_vs_predicted.png)
![Residual](figures/02_residuals.png)

## Error analysis
Rentang aktual 0–9, 10–13, 14–20 merupakan pembagian deskriptif, bukan aturan kelulusan.
| scenario | model | actual_grade_band | n | mae | bias_pred_minus_actual |
|---|---|---|---|---|---|
| A | SVR | 0–9 | 15 | 3.5002 | 3.5002 |
| A | SVR | 10–13 | 71 | 1.2088 | 0.6717 |
| A | SVR | 14–20 | 44 | 2.8216 | -2.8156 |
| A | Median baseline | 0–9 | 15 | 4.8 | 4.8 |
| A | Median baseline | 10–13 | 71 | 1.0141 | 0.6479 |
| A | Median baseline | 14–20 | 44 | 3.7273 | -3.7273 |
| B | SVR | 0–9 | 15 | 1.3524 | 0.7531 |
| B | SVR | 10–13 | 71 | 0.6144 | 0.0548 |
| B | SVR | 14–20 | 44 | 0.5801 | -0.1883 |
| B | Median baseline | 0–9 | 15 | 4.8 | 4.8 |
| B | Median baseline | 10–13 | 71 | 1.0141 | 0.6479 |
| B | Median baseline | 14–20 | 44 | 3.7273 | -3.7273 |
| B | G2 baseline | 0–9 | 15 | 1.2667 | 0.2 |
| B | G2 baseline | 10–13 | 71 | 0.5775 | -0.3521 |
| B | G2 baseline | 14–20 | 44 | 0.6364 | -0.5 |

![Error per grade band](figures/04_grade_band_mae.png)

## Permutation importance
| scenario | feature | mean_mae_increase | std_mae_increase |
|---|---|---|---|
| A | failures | 0.2704 | 0.0505 |
| A | studytime | 0.103 | 0.0579 |
| A | higher | 0.0922 | 0.0307 |
| A | schoolsup | 0.0768 | 0.0231 |
| A | internet | 0.0486 | 0.0207 |
| B | G2 | 2.0955 | 0.1491 |
| B | G1 | 0.1218 | 0.0381 |
| B | schoolsup | 0.0124 | 0.0069 |
| B | traveltime | 0.0055 | 0.0048 |
| B | famsup | 0.0017 | 0.0008 |

![Permutation importance](figures/05_permutation_importance.png)

## Paired bootstrap
| scenario | baseline | mae_difference_svr_minus_baseline | ci95_lower | ci95_upper |
|---|---|---|---|---|
| A | Median baseline | -0.3502 | -0.5508 | -0.1483 |
| B | G2 baseline | 0.011 | -0.0709 | 0.0994 |
Interval bootstrap eksploratif dengan asumsi independensi baris; tidak mengukur generalisasi eksternal.

## Rekomendasi default berdasarkan CV Phase 2
- Skenario A: SVR; SVR tetap tersedia sebagai pembanding.
  Test MAE SVR 2.0190; baseline 2.3692.
- Skenario B: G2 baseline; SVR tetap tersedia sebagai pembanding.
  Test MAE SVR 0.6879; baseline 0.6769.

## Keterbatasan
Dataset historis mata pelajaran Bahasa Portugis dari dua sekolah Portugal; tidak mewakili SMP Indonesia. Waktu pengisian kuesioner tidak jelas. Skenario A/B adalah proxy, bukan bukti performa prospektif. Feature importance bukan sebab-akibat. Nilai rendah masih rentan overprediction. Perlu validasi lokal, privasi dan pengawasan guru. Aplikasi hanya demonstrasi.
