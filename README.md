# Prediksi Biaya Asuransi dengan Regresi Ridge

Praktikum Kecerdasan Buatan Minggu 13. Aplikasi Flask menerima usia, jenis kelamin, dan status perokok. Hasil prediksi ditampilkan dalam USD.

## Pelatihan

Model dilatih dari awal dengan target `charges` dari [Medical Insurance Costs](https://github.com/stedy/Machine-Learning-with-R-datasets/blob/ff933238d9c30da179b7e3ad4b6ca938d67efc53/insurance.csv). Skrip menghapus satu baris duplikat persis, lalu mengacak baris dengan seed 42 dan membaginya menjadi 1.069 baris latih serta 268 baris uji.

Regresi ridge adalah regresi linier dengan penalti L2. Model memakai usia terskala, kuadrat usia, indikator laki-laki, indikator perokok, dan interaksi usia × status perokok. Penalti ditetapkan ke 1 dan intersep tidak dipenalti. Aplikasi membaca koefisien dari `model.json` dan membatasi keluaran minimum ke USD 0. Untuk input di luar rentang usia latih 18–64 tahun, aplikasi menandai hasil sebagai ekstrapolasi. Aplikasi ini merupakan demo praktikum.

| Metrik pada data uji | Nilai |
|---|---:|
| MAE | USD 4.027,39 |
| RMSE | USD 6.210,53 |
| R² | 0,762 |

Jalankan dari root repo dengan Node.js 18 atau lebih baru untuk mengulang pelatihan dan menghasilkan `model.json`.

```cmd
node scripts/train_model.mjs
```

Skrip mengambil versi CSV yang sama dari tautan di atas. Untuk melatih dengan salinan CSV lokal, jalankan `node scripts/train_model.mjs insurance.csv`.

## Jalankan di Windows

```cmd
conda create -n deploy-model-linreg python=3.12 -y
conda activate deploy-model-linreg
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python app.py
```

Jika environment `deploy-model-linreg` sudah ada, mulai dari `conda activate`. Buka [http://127.0.0.1:5000](http://127.0.0.1:5000), masukkan **20 tahun**, **Laki-laki**, **Tidak merokok**. Aplikasi akan menampilkan **USD 4,050.06**. Untuk input yang sama dengan status perokok **Ya**, hasilnya **USD 26,294.27**.

## Redeploy di Vercel

Jika proyek Vercel sudah terhubung ke repo ini, perubahan pada branch produksi akan memicu deployment sesuai pengaturan Git proyek. Untuk impor baru, pilih repo ini di [Vercel](https://vercel.com/new) dan gunakan root directory `./`. `app.py` adalah entry point Flask dan `.python-version` menetapkan Python 3.12. `model.json` sudah tersedia di repo sehingga build dapat langsung menjalankan prediksi.
