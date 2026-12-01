# Deploy Model Regresi Linier

Praktikum Kecerdasan Buatan Minggu 13. Aplikasi Flask menerima usia, jenis kelamin, dan status perokok, lalu menampilkan estimasi biaya asuransi dalam USD.

Model berasal dari [alfanme/dts-deployment-linreg](https://github.com/alfanme/dts-deployment-linreg/tree/1ad4474f878a7b5920be57ddcf6a7d088d335c64). Koefisien dan intersep dipertahankan saat menyimpan ulang estimator dari scikit-learn 0.24.2 ke 1.8.0. Aplikasi memuat `model.pkl` saat server mulai. Form mengubah masukan ke urutan `[usia, perempuan, laki-laki, bukan_perokok, perokok]` sebelum memanggil `model.predict()`.

## 1. Jalankan di Windows

Ekstrak ZIP, buka folder `deploy-model-linreg` di VS Code dan gunakan terminal **Anaconda Prompt**, atau PowerShell yang sudah mendukung `conda activate`.

```powershell
conda create -n deploy-model-linreg python=3.12 -y
conda activate deploy-model-linreg
python -m pip install -r requirements.txt
python app.py
```

Buka [http://127.0.0.1:5000](http://127.0.0.1:5000). Masukkan usia **20**, jenis kelamin **Laki-laki**, dan status perokok **Tidak**. Klik **Prediksi sekarang**. Hasil yang diharapkan **USD 3146.79**. Tekan **Ctrl+C** di terminal setelah pengujian.

## 2. Publikasikan ke Heroku

Siapkan akun Heroku yang terverifikasi, Git, dan [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli). Periksa paket dyno di akunmu sebelum menerbitkan karena proses web dapat menimbulkan biaya. Jalankan perintah dari folder yang berisi `app.py`.

```powershell
git init -b main
git add .
git commit -m "feat: deploy model regresi linier"
heroku login
heroku create
git push heroku main
heroku ps
heroku open
```

Jika sudah membuat aplikasi di dashboard sesuai modul, ganti `heroku create` dengan `heroku git:remote -a NAMA_APP`. Heroku membaca versi Python dari `.python-version` dan perintah proses web dari `Procfile`.

Ulangi pengujian usia 20, laki-laki, dan tidak merokok pada URL publik. Untuk bukti praktikum, ambil tangkapan layar dengan URL Heroku dan hasil prediksi terlihat. Jika halaman gagal dibuka, jalankan `heroku logs --tail` dari folder proyek.

Panduan resmi [deployment dengan Git](https://devcenter.heroku.com/articles/git) dan [pengaturan versi Python](https://devcenter.heroku.com/articles/python-runtimes).
