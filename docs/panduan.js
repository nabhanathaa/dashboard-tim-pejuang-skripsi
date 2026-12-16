// Panduan submit, naskah video demo, naskah presentasi final, dan prediksi tanya-jawab juri — Tim Pejuang Skripsi
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, AlignmentType, WidthType, BorderStyle, ShadingType,
  LevelFormat, HeadingLevel } = require("docx");
const F = "Arial";
const r = (t, o = {}) => new TextRun({ text: t, font: F, size: 21, ...o });
const b = (t, o = {}) => r(t, { bold: true, ...o });
const P = (runs, o = {}) => new Paragraph({ children: Array.isArray(runs) ? runs : [r(runs)], spacing: { line: 300, after: 80 }, ...o });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: t, font: F })] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: t, font: F })] });
const li = (runs, ref = "dot") => new Paragraph({ children: Array.isArray(runs) ? runs : [r(runs)], numbering: { reference: ref, level: 0 }, spacing: { line: 300, after: 40 } });
const W = 9638;
const bd = { style: BorderStyle.SINGLE, size: 4, color: "C9D1DE" };
const tbl = (cols, rows) => new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: cols,
  rows: rows.map((row, i) => new TableRow({ tableHeader: i === 0, children: row.map((t, j) => new TableCell({
    width: { size: cols[j], type: WidthType.DXA }, borders: { top: bd, bottom: bd, left: bd, right: bd },
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    shading: i === 0 ? { fill: "0F2A5C", type: ShadingType.CLEAR, color: "auto" } : undefined,
    children: String(t).split("\n").map((s) => new Paragraph({ spacing: { line: 276, after: 0 },
      children: [i === 0 ? b(s, { color: "FFFFFF", size: 20 }) : r(s, { size: 20 })] })) })) })) });

const qa = [
  ["Pertanyaan juri", "Jawaban inti"],
  ["Kenapa posisi geografis (lintang/bujur) paling penting?", "Koordinat menangkap ketimpangan struktural barat–timur yang tak terekam sensor (sejarah pembangunan, harga, konektivitas antarpulau). Tanpa koordinat R² turun 0,75 → 0,59; kami tunjukkan transparan di tab XAI dan memakai SHAP fisik untuk tipologi."],
  ["Apakah ini kebocoran data (leakage)?", "Tidak. Semua metrik out-of-fold: skenario A menyembunyikan satu provinsi utuh; uji deteksi dini latih ≤ t−1 lalu uji t. Fitur model satelit tidak memuat variabel kesejahteraan survei."],
  ["Kenapa model sederhana (rasio provinsi) menang di deteksi dini?", "Perubahan P0 setahun hanya ±0,3–0,7 poin, lebih kecil dari derau survei & sensor. Kami laporkan jujur: ML + satelit tidak menurunkan galat. Satelit unggul untuk TINGKAT, bukan perubahan kecil."],
  ["Seberapa yakin prediksinya?", "Interval konformal 90% (cakupan 90,1%); untuk nowcast dipakai Mondrian per pulau: Jawa ±0,3 poin, Papua ±1,1 poin. Cakupan 2025 lebih rendah (79%) karena pergeseran pola di Papua — kami tampilkan."],
  ["Kenapa VIIRS tahunan, bukan bulanan?", "QA menunjukkan deret bulanan punya derau latar yang menumpuk (korelasi 0,68 dengan produk tahunan resmi, tren nasional naik 2,5× tak wajar). Produk tahunan VNL sudah menyaring derau & cahaya sesaat."],
  ["Kenapa R² hanya 0,75? Bisa lebih tinggi?", "Plafon derau survei ≈ 0,997, jadi batasnya bukan derau. Kami sudah mencoba tuning, logit, target 3-tahun, interaksi, ensembel LightGBM+ExtraTrees, regression-kriging, dan foundation model AlphaEarth (64 dimensi): semua hanya ±0,01 (maks. 0,767). Sisa variasi = kesejahteraan yang tak tampak dari orbit (pendidikan, kesehatan, jaringan sosial). Studi rujukan (Jean dkk. 2016; Yeh dkk. 2020) juga berada di kisaran ini."],
  ["Apa itu AlphaEarth dan kenapa tidak dipakai?", "Embedding satelit Google DeepMind (2024). Sendirian sudah R² 0,65 tanpa fitur buatan tim — bukti sinyalnya nyata. Digabung naik ke 0,767 di skenario B, tetapi turun di skenario A (0,57 → 0,56). Kami memilih model yang lebih stabil untuk provinsi tanpa data."],
  ["Bagaimana tipologi dibentuk?", "k-means (k = 3) pada vektor SHAP tanpa koordinat → wilayah dikelompokkan berdasarkan ALASAN model menilai miskin. k = 3 dipilih agar dapat dibedakan pembaca buta warna di peta; silhouette 0,26 dilaporkan."],
  ["Apa bedanya dengan peta P0 BPS biasa?", "(1) Mengisi celah & memberi sinyal 4 bulan lebih awal, (2) menjelaskan penyebab per wilayah, (3) mendeteksi kemiskinan tersembunyi, (4) prioritas yang teruji ketahanannya, (5) paket intervensi per tipologi."],
  ["Bisa dipakai pemda sungguhan?", "Ya: semua data terbuka & gratis, pipeline dapat diulang (benih tetap), GEE gratis untuk riset/nonprofit. Siklus: Agustus jalankan nowcast → susun prioritas → November validasi dengan rilis BPS."],
  ["Keterbatasan terbesar?", "Asosiasi bukan kausalitas; P0 kab/kota sendiri estimasi survei; aksesibilitas faskes Oxford 2019 rusak di GEE (diganti akses ke kota 2015); VIIRS 2026 baru Jan–Sep."],
  ["Mengapa Lampung Utara di demo?", "Tuan rumah Lampung: P0 Lampung Utara 14,59% (tertinggi di provinsi), turun 5,3 poin sejak 2019, dan tergolong lebih miskin dari citra satelitnya — contoh nyata kemiskinan tersembunyi."],
];
const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 21 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F, size: 30, bold: true, color: "0F2A5C" }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: F, size: 24, bold: true, color: "8A5A00" }, paragraph: { spacing: { before: 160, after: 60 }, keepNext: true, outlineLevel: 1 } },
    ] },
  numbering: { config: [
    { reference: "dot", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] },
    { reference: "n1", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 300 } } } }] },
    { reference: "n2", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 300 } } } }] },
  ] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    children: [
      new Paragraph({ children: [b("SATRIA · Panduan Submit, Naskah Video & Presentasi Final", { size: 34, color: "0F2A5C" })], spacing: { after: 60 } }),
      P([r("Tim Pejuang Skripsi · AI & Coding Dashboard Challenge 2026 · batas pengumpulan "), b("16 Desember 2026, 23.59 WIB")]),

      H1("1. Checklist pengumpulan (sesuai guidebook)"),
      tbl([3400, 4038, 2200], [
        ["Berkas / syarat", "File / keterangan", "Status"],
        ["Tautan dashboard tanpa izin khusus", "https://satria-pejuang-skripsi.streamlit.app (setelah deploy)", "Deploy (langkah 2)"],
        ["Ringkasan proyek ≤ 3 hlm PDF", "RINGKASAN_PejuangSkripsi_PolstatSTIS.pdf (3 hlm, TNR 12, spasi 1,5)", "Siap"],
        ["Dataset / tautan sumber", "Folder raw/ di repo GitHub + tab Metodologi", "Siap setelah push"],
        ["Video demo", "DEMO_SATRIA_PejuangSkripsi.mp4 (sudah direkam) + voice-over dari NASKAH_VoiceOver", "Isi suara, unggah"],
        ["Source code", "github.com/nabhanathaa/dashboard-tim-pejuang-skripsi", "Push oleh ketua"],
        ["Surat Orisinalitas PDF", "ORISINALITAS_PejuangSkripsi_PolstatSTIS (ketua + anggota tim, tanpa pembimbing)", "TTD + materai"],
        ["Berkas utama", "DASHBOARD_PejuangSkripsi_PolstatSTIS.pdf (isi tautan video)", "Isi tautan video"],
        ["Pendaftaran", "Formulir + KTM 2 anggota (1 PDF) + bukti bayar Rp45.000 — hanya ketua yang mendaftar", "Ketua"],
        ["Form pengumpulan karya", "https://forms.gle/JRfgFmwBh9vfLyWA8", "Ketua"],
      ]),
      P([b("Tips: "), r("Buka Word di laptop Windows → File → Save As → PDF agar font Times New Roman asli tertanam (PDF dari sini memakai Liberation Serif yang ukurannya identik).")], { spacing: { before: 80, after: 60 } }),

      H1("2. Push ke GitHub & deploy (dikerjakan sendiri oleh ketua)"),
      li([r("Buka terminal di folder "), b("SATRIA_Dashboard"), r(", lalu jalankan: "), b("git init"), r(" → "), b("git add ."), r(" → "), b("git commit -m \"SATRIA dashboard\""), r(" → "), b("git branch -M main"), r(".")], "n1"),
      li([b("git remote add origin https://github.com/nabhanathaa/dashboard-tim-pejuang-skripsi.git"), r(" → "), b("git push -u origin main"), r(".")], "n1"),
      li([r("Buka "), b("share.streamlit.io"), r(" → Create app → repo "), b("dashboard-tim-pejuang-skripsi"), r(", branch main, file "), b("app.py"), r(".")], "n1"),
      li([b("Advanced settings"), r(": Python 3.12; custom subdomain "), b("satria-pejuang-skripsi"), r(" (agar sama dengan dokumen). Deploy.")], "n1"),
      li([r("Uji di HP & laptop teman (mode penyamaran) bahwa tautan terbuka tanpa login; buka minimal sekali sehari sampai 22 Desember agar aplikasi tidak tertidur.")], "n1"),

      H1("3. Video demo"),
      P("Video tanpa suara (1920×1080, ±3,5 menit) sudah direkam otomatis dari dashboard: kartu pembuka → 9 tab → kartu penutup, dengan kursor & efek klik terlihat. Langkah Anda:"),
      li([r("Buka "), b("NASKAH_VoiceOver_SATRIA.pdf"), r(": setiap baris punya waktu mulai–selesai yang sinkron dengan video. Subtitle "), b("DEMO_SATRIA_PejuangSkripsi.srt"), r(" berisi naskah yang sama.")], "n2"),
      li([r("Rekam suara di CapCut / Clipchamp / DaVinci: impor MP4, rekam voice-over per baris, atau rekam sekali jalan sambil menonton (narasi ±140 kata/menit).")], "n2"),
      li([r("Ekspor 1080p, unggah ke YouTube (Unlisted) atau Google Drive (Anyone with the link), lalu tempel tautannya di berkas DASHBOARD.")], "n2"),

      H1("4. Presentasi final (13 menit: 5 presentasi + 3 demo + 5 tanya jawab)"),
      H2("Alur 5 menit — masalah, data, insight"),
      li([b("Hook (30 dtk): "), r("“8 bulan” — jeda antara survei Maret dan rilis kab/kota; tunjuk peta ketimpangan 1,73%–43,74%.")], "n2"),
      li([b("Data (60 dtk): "), r("BPS P0 2019–2026 (4.112 observasi) + 21 fitur dari 8 sensor satelit via Google Earth Engine + embedding AlphaEarth; QA: buang Hansen, koreksi GHSL, pilih VIIRS tahunan.")], "n2"),
      li([b("Metode (60 dtk): "), r("3 skenario validasi, uji out-of-time, konformal, SHAP, LISA, MCDA + Monte Carlo, audit (uji permutasi p = 0,032).")], "n2"),
      li([b("Insight (90 dtk): "), r("R² 0,75; deteksi dini 117 hari (galat 0,27 poin); tiga wajah kemiskinan; 71% orang miskin di wilayah terang; 29 kemiskinan tersembunyi.")], "n2"),
      li([b("Solusi (60 dtk): "), r("radar dini Agustus, paket per tipologi, verifikasi lapangan, 50 prioritas yang stabil; Simulator: aturan jumlah orang miskin menjangkau 36% vs 8% bila memakai persentase (k = 50).")], "n2"),
      H2("Pembagian peran"),
      li([b("Nabhan: "), r("presentasi metode & insight, demo, menjawab pertanyaan teknis (model, validasi, GEE).")]),
      li([b("Maulidia: "), r("pembuka masalah & urgensi, rekomendasi kebijakan, menjawab pertanyaan implementasi & dampak.")]),

      H1("5. Prediksi pertanyaan juri & jawaban"),
      tbl([3300, 6338], qa),
    ] }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync("/home/claude/docs/PANDUAN_Submit_Video_Presentasi_SATRIA.docx", buf); console.log("ok"); });
