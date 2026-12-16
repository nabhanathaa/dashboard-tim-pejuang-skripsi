// Ringkasan Proyek SATRIA — A4, Times New Roman 12 pt, spasi 1,5, maks. 3 halaman (ketentuan guidebook)
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, WidthType,
  BorderStyle, ShadingType, LevelFormat, ExternalHyperlink, Footer, PageNumber,
} = require("docx");

const URL_APP = process.env.URL_APP || "https://dashboard-tim-pejuang-skripsi.streamlit.app";
const URL_GIT = process.env.URL_GIT || "https://github.com/nabhanathaa/dashboard-tim-pejuang-skripsi";
const F = "Times New Roman";
const SP = { line: 360, before: 0, after: 60 };          // spasi 1,5
const r = (t, o = {}) => new TextRun({ text: t, font: F, size: 24, ...o });
const b = (t, o = {}) => r(t, { bold: true, ...o });
const P = (runs, o = {}) => new Paragraph({ children: runs, spacing: SP, alignment: AlignmentType.JUSTIFIED, ...o });
const H = (t) => new Paragraph({ children: [b(t)], spacing: { line: 360, before: 80, after: 0 }, keepNext: true });
const bullet = (runs) => new Paragraph({ children: runs, numbering: { reference: "dot", level: 0 }, spacing: SP, alignment: AlignmentType.JUSTIFIED });
const num = (runs) => new Paragraph({ children: runs, numbering: { reference: "num", level: 0 }, spacing: SP, alignment: AlignmentType.JUSTIFIED });

const W = 9072;                                           // lebar isi: A4 11906 − 2×1417
const border = { style: BorderStyle.SINGLE, size: 4, color: "8A93A3" };
const borders = { top: border, bottom: border, left: border, right: border };
const cell = (t, w, hdr = false) => new TableCell({
  borders, width: { size: w, type: WidthType.DXA }, margins: { top: 30, bottom: 30, left: 80, right: 80 },
  shading: hdr ? { fill: "E8EDF5", type: ShadingType.CLEAR, color: "auto" } : undefined,
  children: [new Paragraph({ children: [r(t, { bold: hdr })], spacing: { line: 360, before: 0, after: 0 } })],
});
const colW = [560, 2100, 4012, 2400];
const aiRows = [
  ["No", "Tools AI", "Tujuan penggunaan", "Bagian karya"],
  ["1", "Claude (Anthropic)", "Brainstorming rancangan analisis, penulisan & debugging kode Python/Streamlit/GEE, perbaikan bahasa, skrip perekam video demo", "Kode pipeline & dashboard, teks, video"],
  ["2", "Tanpa AI generatif", "“Asisten SATRIA” = narasi berbasis aturan dari angka terhitung (bukan model bahasa)", "Tab Profil Wilayah"],
];
const tabelAI = new Table({
  width: { size: W, type: WidthType.DXA }, columnWidths: colW,
  rows: aiRows.map((row, i) => new TableRow({ tableHeader: i === 0, children: row.map((t, j) => cell(t, colW[j], i === 0)) })),
});

const img = fs.readFileSync("/tmp/fig_ring.jpg");
const img2 = fs.readFileSync("/tmp/fig_sim.jpg");
const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 24 } } } },
  numbering: { config: [
    { reference: "dot", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] },
    { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 360, hanging: 300 } } } }] },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1417, bottom: 1300, left: 1417, right: 1417 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [r("RINGKASAN_PejuangSkripsi_PolstatSTIS · halaman ", { size: 18, color: "666666" }),
                 new TextRun({ children: [PageNumber.CURRENT], font: F, size: 18, color: "666666" })] })] }) },
    children: [
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 300, after: 40 },
        children: [b("SATRIA: Membaca Kemiskinan 514 Kabupaten/Kota dari Luar Angkasa dengan Machine Learning yang Dapat Dijelaskan", { size: 26 })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 300, after: 0 },
        children: [r("Tim Pejuang Skripsi — Nabhan Athallah (Ketua) & Maulidia Destariani · Politeknik Statistika STIS")] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 300, after: 80 }, children: [
        r("Subtema: Sosial dan Kependudukan · Dashboard: "),
        new ExternalHyperlink({ link: URL_APP, children: [r(URL_APP.replace("https://", ""), { color: "1F5FBF", underline: {} })] }),
        r(" · Kode: "),
        new ExternalHyperlink({ link: URL_GIT, children: [r(URL_GIT.replace("https://", ""), { color: "1F5FBF", underline: {} })] }),
      ] }),

      H("1. Permasalahan"),
      P([r("Pada Maret 2026 masih ada 22,93 juta penduduk miskin (8,07%), dengan P0 kabupaten/kota berkisar 1,73% hingga 43,74%. "),
         b("Masalah intinya adalah keterlambatan data: "),
         r("P0 kab/kota hanya terbit setahun sekali dan baru dirilis 30 November, delapan bulan setelah Susenas Maret, padahal alokasi bansos, DAK, dan program daerah disusun lebih awal. Citra satelit yang terbuka dan diperbarui rutin menyimpan jejak kesejahteraan (cahaya malam, permukiman, akses, vegetasi) yang dapat dibaca dengan machine learning.")]),
      H("2. Tujuan (pertanyaan analisis)"),
      P([r("(1) Seberapa akurat citra satelit, tanpa data survei kesejahteraan, memetakan P0 514 kab/kota? (2) Dapatkah P0 kab/kota diketahui sebelum rilis resmi, dan berapa galatnya? (3) Faktor fisik apa yang menjelaskan kemiskinan dan apakah “wajahnya” berbeda antarwilayah? (4) Di mana intervensi diprioritaskan dan seberapa stabil prioritas itu?")]),
      H("3. Data"),
      P([r("Unit analisis 514 kab/kota. Target: P0 BPS Maret 2019–2026 (tabel 621; 4.112 observasi) dan P0 38 provinsi. Fitur: 21 variabel yang diekstrak dengan statistik zonal di Google Earth Engine dari cahaya malam VIIRS (NOAA/EOG), aksesibilitas ke kota (Oxford MAP), kawasan terbangun (JRC GHSL), tutupan lahan (ESA WorldCover), NDVI dan suhu permukaan (MODIS), curah hujan (CHIRPS), NO₂ (Sentinel-5P), serta elevasi dan lereng (SRTM). Sebagai uji tambahan dipakai embedding AlphaEarth Foundations 2024 (Google DeepMind, 64 dimensi). Indikator BPS 2024 (penduduk, P1, IKK) hanya dipakai untuk indeks prioritas. Fitur deforestasi Hansen dibuang karena artefak resampling. Tidak ada data pribadi maupun data sintetis.")]),
      H("4. Metode"),
      P([b("(a) Peta dari satelit: "), r("Ridge, Random Forest, LightGBM, dan ensembel, diuji pada tiga skenario out-of-sample: leave-one-province-out, K-fold acak 10×3, dan downscaling dengan P0 provinsi; ketidakpastian dengan interval konformal 90%. "),
         b("(b) Deteksi dini: "), r("uji out-of-time (latih ≤ t−1, uji 2025 dan 2026) terhadap persistensi, estimator sintetis rasio-provinsi, serta koreksi LightGBM ± sinyal satelit; interval konformal Mondrian per pulau. "),
         b("(c) Penjelasan: "), r("TreeSHAP, klaster k-means pada vektor SHAP (tipologi), residual sebagai “kemiskinan tersembunyi”, Moran’s I dan LISA. "),
         b("(d) Prioritas & simulasi: "), r("indeks multikriteria enam komponen dengan 5.000 simulasi bobot Dirichlet; kurva penargetan anggaran. "),
         b("(e) Audit: "), r("uji permutasi, stabilitas benih, kurva belajar, kalibrasi, leave-one-island-out.")]),
      H("5. Visualisasi utama"),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40, after: 0 },
        children: [new ImageRun({ type: "jpg", data: img, transformation: { width: 520, height: 293 },
          altText: { title: "Tab Ringkasan SATRIA", description: "KPI, peta P0 2026, temuan utama, dan rekomendasi kunci", name: "fig_ringkasan" } })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 276, after: 60 },
        children: [r("Gambar 1. Tab Ringkasan: KPI, peta P0 2026 (dapat diganti ke perkiraan satelit dan selisih), temuan, dan rekomendasi.", { size: 20, italics: true })] }),
      P([r("Dashboard memiliki 9 tab interaktif yang masing-masing pas satu layar tanpa gulir: Ringkasan; Masalah & Data; Peta Radar (9 lapisan + 17 fitur satelit, animasi 2019→2026, klik wilayah untuk profil); Lab Model (validasi, deteksi dini, audit); Mengapa Miskin? (SHAP dan tipologi); Prioritas & Rekomendasi (slider bobot, unduh CSV); Simulator Kebijakan; Profil Wilayah (narasi otomatis dan waterfall SHAP); serta Metodologi.")]),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40, after: 0 }, keepNext: true,
        children: [new ImageRun({ type: "jpg", data: img2, transformation: { width: 520, height: 293 },
          altText: { title: "Tab Simulator Kebijakan", description: "Kurva penargetan orang miskin terjangkau per aturan, peta wilayah terpilih, dan biaya keterlambatan data", name: "fig_sim" } })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 276, after: 60 },
        children: [r("Gambar 2. Tab Simulator Kebijakan: berapa persen orang miskin terjangkau bila anggaran hanya cukup untuk k kab/kota.", { size: 20, italics: true })] }),
      H("6. Insight"),
      bullet([b("Satelit dapat “melihat” kemiskinan. "), r("R² 0,75 (ρ = 0,81) pada K-fold; 0,58 untuk provinsi yang tak terlihat; 0,71 bila dipadukan dengan P0 provinsi; interval 90% mencakup 90,1% wilayah. Uji permutasi p = 0,032. AlphaEarth saja mencapai R² 0,65, tetapi semua upaya hanya menaikkan ±0,01 (maks. 0,767): batasnya adalah kesejahteraan yang tak tampak dari orbit.")]),
      bullet([b("Deteksi dini 117 hari. "), r("Estimator rasio-provinsi menebak P0 kab/kota dengan galat rata-rata 0,28 poin (2025) dan 0,27 poin (2026). Koreksi ML dan sinyal satelit tidak memperbaikinya karena perubahan tahunan terlalu halus bagi sensor.")]),
      bullet([b("Tiga wajah kemiskinan. "), r("Pedalaman Gelap & Terisolasi (27 kab/kota, P0 28,6%), Perdesaan Hijau Minim Cahaya (156; 13,2%), dan Wilayah Terang & Terhubung (331; 7,2%). Tipologi terakhir justru menampung 71% orang miskin (16,7 juta): 50 wilayah ber-P0 tertinggi hanya menjangkau 8% orang miskin, sedangkan 50 wilayah dengan jumlah terbanyak menjangkau 36%.")]),
      bullet([b("Kemiskinan tersembunyi dan mengelompok. "), r("29 wilayah lebih miskin daripada kondisi fisiknya (mis. Supiori, Kepulauan Meranti, Maluku Barat Daya); Moran’s I = 0,76 dengan 69 kantong miskin (HH), 42 di Papua.")]),
      H("7. Rekomendasi"),
      num([b("Radar dini tahunan: "), r("jalankan SATRIA setiap Agustus agar alokasi bansos/DAK siap ±4 bulan sebelum rilis P0 kab/kota.")]),
      num([b("Paket per tipologi: "), r("konektivitas, listrik, dan layanan dasar yang menjemput warga di pedalaman; produktivitas, akses pasar, dan asuransi iklim di perdesaan; penargetan rumah tangga (DTSEN) dan perlindungan pekerja informal di wilayah terang.")]),
      num([b("Verifikasi dan koordinasi: "), r("survei lapangan pada 29 wilayah kemiskinan tersembunyi dan wilayah berinterval terlebar; koordinasi lintas kabupaten di 69 kantong miskin; 50 wilayah prioritas sangat tinggi sebagai sasaran awal.")]),
      H("8. Tools yang digunakan"),
      P([r("Google Earth Engine (JavaScript); Python (pandas, scikit-learn, LightGBM, SHAP, libpysal/esda); Streamlit dan Plotly; GitHub dan Streamlit Community Cloud.")]),
      H("9. Deklarasi penggunaan AI (AI Assistance Disclosure)"),
      tabelAI,
      new Paragraph({ spacing: { line: 360, before: 40, after: 0 }, alignment: AlignmentType.JUSTIFIED,
        children: [r("AI tidak dipakai untuk membuat data, hasil analisis, maupun referensi; seluruh angka dapat ditelusuri ke kode dan sumber data.")] }),
    ],
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(process.argv[2] || "/home/claude/docs/RINGKASAN_PejuangSkripsi_PolstatSTIS.docx", buf); console.log("ok"); });
