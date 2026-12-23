# Data Science Christmas Tree — Cinematic Edition

Video ucapan Natal orisinal untuk Tim Data MKAP. Bentuk pohon Natal disusun oleh 19 ekspresi statistik dan data science, dirender dari LaTeX asli. Background crimson, rumus hijau neon, pita emas, salju, aliran bit, histogram, scatter plot, line chart dan jaringan neural. Grafik dekoratif hanya ilustrasi, bukan data perusahaan.

## Filosofi Data Science Christmas Tree

<p align="center">
  <img src="assets/data-science-pyramid.svg" alt="Piramida Data Science dari Dataset X dan y, Statistics &amp; Probability dan Data Analysis, Machine Learning dan Optimization, Model Evaluation, hingga Prediction." width="680">
</p>

Pohon Natal ini menggambarkan **hierarki konseptual Data Science**, dari data sebagai fondasi hingga prediksi sebagai hasil model.

| Bagian pohon | Makna |
| --- | --- |
| Batang — Dataset | Matriks fitur X dan vektor target y. |
| Dasar — Statistics & Probability / Data Analysis | Memahami distribusi, hubungan, dan pola data. |
| Tengah — Machine Learning / Optimization | Membangun model dan mengoptimalkan parameter. |
| Atas — Model Evaluation | Mengukur kinerja dan kualitas prediksi. |
| Puncak — Prediction | Menghasilkan estimasi atau prediksi dari data baru. |

Diagram ini bersifat konseptual; pada praktiknya, evaluasi dan optimisasi model dapat berlangsung secara iteratif.

## Render di Windows atau Linux
- Memerlukan Python 3.10+ dan FFmpeg yang tersedia di PATH.
- Atlas PNG transparan dan PDF hasil kompilasi LaTeX disertakan.
- Tectonic hanya diperlukan saat mengganti rumus.

PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python render_cinematic.py --output DataScienceChristmasTree_Cinematic_Tagline.mp4
```

Linux: aktifkan venv dengan `source .venv/bin/activate`.

Untuk mengganti formula: edit `formulas.py`, install Tectonic, lalu jalankan `python build_atlas.py`.
Opsi preview ringan: `--width 720 --fps 24`. Opsi `--stills` untuk lima gambar keyframe.

## Makna ekspresi (diurutkan dari dasar ke puncak)
- Mean sampel dan varians sampel (n >= 2).
- Korelasi Pearson dan standard score (simpangan baku tidak boleh nol).
- Teorema Bayes (P(B) > 0) dan entropy Shannon diskret (base 2).
- Model affine/linear dan sigmoid.
- Mean squared error.
- Categorical cross entropy dan F1 score.
- Pembaruan gradient descent.
- Softmax.
- Precision dan recall untuk klasifikasi biner.
- Koefisien determinasi R-squared (total sum of squares > 0).
- Batang: dimensi matriks fitur dan vektor target.
- Puncak: prediksi model parametrik.

## Pipeline
Python + Tectonic LaTeX + PyMuPDF + Pillow + NumPy + SciPy + FFmpeg.
1080 x 1920, 30 FPS, 17 detik, MP4 H.264/AAC; musik sintetis orisinal.
Animasi ini memakai renderer Python khusus, bukan Manim.

Edisi Tagline: teks tepat di bawah ucapan Natal: “Data brings us insights, but humanity brings us together”.
