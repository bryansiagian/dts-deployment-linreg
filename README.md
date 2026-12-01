# Prediksi Jumlah Penumpang Pesawat Bulanan

Aplikasi Flask memperkirakan jumlah penumpang yang naik penerbangan domestik terjadwal maskapai Amerika Serikat. Masukan aplikasi adalah bulan target. Model dilatih dari awal dengan regresi linier satu fitur, yaitu jumlah penumpang pada bulan yang sama tahun sebelumnya.

## Data dan pelatihan

`data/enplaned.csv` adalah snapshot seri [ENPLANED](https://fred.stlouisfed.org/series/ENPLANED), bersumber dari U.S. Bureau of Transportation Statistics melalui FRED. Nilai seri bulanan tersedia dalam ribuan dan dikonversi ke jumlah penumpang sebelum pelatihan. Angkanya menghitung kejadian naik pesawat pada segmen penerbangan. Satu orang dapat tercatat lebih dari sekali ketika naik penerbangan lanjutan.

Untuk eksperimen ini, observasi dimulai Januari 2022. Observasi terakhir dalam snapshot adalah Juli 2026. Regresi memperkirakan jumlah penumpang melalui persamaan `intersep + koefisien × jumlah penumpang bulan yang sama tahun lalu`. Karena fitur tersebut harus tersedia dalam data aktual, aplikasi menampilkan 12 pilihan bulan setelah observasi terakhir.

Jalankan dari root repo dengan Python 3.12.

```cmd
python -m scripts.train_model
```

Skrip menyisihkan 12 bulan terakhir secara kronologis untuk menghitung metrik, lalu melatih model deployment pada seluruh data yang tersedia. Untuk memperbarui snapshot, unduh [CSV terbaru ENPLANED](https://fred.stlouisfed.org/graph/fredgraph.csv?id=ENPLANED) ke `data/enplaned.csv`, latih kembali, dan jalankan tes.

| Evaluasi Agustus 2025–Juli 2026 | Hasil |
|---|---:|
| MAE regresi linier | 2.617.431 penumpang |
| RMSE regresi linier | 3.123.046 penumpang |
| MAE baseline bulan yang sama tahun lalu | 1.057.250 penumpang |

Baseline lebih akurat pada periode uji ini. Aplikasi menampilkan regresi linier sebagai model praktikum dan angka tahun sebelumnya sebagai pembanding. Metrik dan koefisien yang dihitung oleh skrip tersimpan di `model.json`.

## Jalankan di Windows

```cmd
conda activate deploy-model-linreg
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python app.py
```

Jika environment belum ada, buat dengan `conda create -n deploy-model-linreg python=3.12 -y`. Buka [localhost:5000](http://127.0.0.1:5000), pilih bulan, dan jalankan prediksi.

## Deploy ke Vercel

Commit `model.json` bersama snapshot data, skrip pelatihan, dan aplikasi. Vercel menjalankan Flask dari `app.py` dan membaca model yang sudah dilatih. Push branch fitur untuk uji Preview. Merge PR ke branch produksi setelah Preview lulus uji. [Panduan Vercel Git](https://vercel.com/docs/git).
