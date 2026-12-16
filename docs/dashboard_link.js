// DASHBOARD_PejuangSkripsi_PolstatSTIS — berkas utama berisi tautan dashboard (ketentuan pengumpulan karya)
const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, AlignmentType, WidthType, BorderStyle,
  ShadingType, ExternalHyperlink, VerticalAlign,
} = require("docx");

const URL_APP = process.env.URL_APP || "https://dashboard-tim-pejuang-skripsi.streamlit.app";
const URL_GIT = process.env.URL_GIT || "https://github.com/nabhanathaa/dashboard-tim-pejuang-skripsi";
const URL_VID = process.env.URL_VID || "[tempel tautan video demo YouTube/Google Drive di sini]";
const URL_DATA = process.env.URL_DATA || "https://github.com/nabhanathaa/dashboard-tim-pejuang-skripsi/tree/main/raw";
const F = "Times New Roman";
const r = (t, o = {}) => new TextRun({ text: t, font: F, size: 24, ...o });
const b = (t, o = {}) => r(t, { bold: true, ...o });
const SP = { line: 360, before: 0, after: 40 };
const link = (u, t) => u.startsWith("http")
  ? new ExternalHyperlink({ link: u, children: [r(t || u, { color: "1F5FBF", underline: {} })] })
  : r(u, { color: "B42318", bold: true });
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
const line = { style: BorderStyle.SINGLE, size: 4, color: "C9D1DE" };
const W = 9072;

const baris = (lab, u, qr) => new TableRow({ children: [
  new TableCell({ width: { size: 2300, type: WidthType.DXA }, borders: { top: line, bottom: line, left: none, right: none },
    verticalAlign: VerticalAlign.CENTER, margins: { top: 60, bottom: 60, left: 60, right: 60 },
    shading: { fill: "F3F6FB", type: ShadingType.CLEAR, color: "auto" },
    children: [new Paragraph({ children: [b(lab)], spacing: { line: 300 } })] }),
  new TableCell({ width: { size: qr ? 5272 : 6772, type: WidthType.DXA }, columnSpan: qr ? 1 : 2,
    borders: { top: line, bottom: line, left: none, right: none }, verticalAlign: VerticalAlign.CENTER,
    margins: { top: 60, bottom: 60, left: 100, right: 60 },
    children: [new Paragraph({ children: [link(u)], spacing: { line: 300 } })] }),
  ...(qr ? [new TableCell({ width: { size: 1500, type: WidthType.DXA }, borders: { top: line, bottom: line, left: none, right: none },
    margins: { top: 40, bottom: 40, left: 40, right: 40 },
    children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data: fs.readFileSync(qr),
      transformation: { width: 66, height: 66 }, altText: { title: "QR", description: "Kode QR " + lab, name: "qr" } })] })] })] : []),
] });

const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 24 } } } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1200, left: 1417, right: 1417 } } },
    children: [
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 20 }, children: [b("AI & CODING DASHBOARD CHALLENGE · FESTIVAL & EXPO SAINS DATA NASIONAL 2026", { size: 20, color: "8A5A00" })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 320, after: 40 }, children: [b("SATRIA: Membaca Kemiskinan 514 Kabupaten/Kota dari Luar Angkasa dengan Machine Learning yang Dapat Dijelaskan", { size: 28 })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 300, after: 120 }, children: [r("Tim Pejuang Skripsi — Nabhan Athallah (Ketua) & Maulidia Destariani · Politeknik Statistika STIS · Subtema: Sosial dan Kependudukan")] }),
      new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: [2300, 5272, 1500], rows: [
        baris("Tautan dashboard", URL_APP, "/tmp/qr_app.png"),
        baris("Source code (GitHub)", URL_GIT, "/tmp/qr_git.png"),
        baris("Video demo", URL_VID),
        baris("Dataset & sumber", URL_DATA),
      ] }),
      new Paragraph({ spacing: { line: 300, before: 100, after: 40 }, children: [r("Dashboard dapat dibuka langsung tanpa login atau izin khusus. Bila tampil layar “app is asleep”, klik tombol ", { size: 22 }), b("Yes, get this app back up", { size: 22 }), r(" dan tunggu ±30 detik.", { size: 22 })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 60, after: 0 }, children: [new ImageRun({ type: "jpg", data: fs.readFileSync("/tmp/fig_ring.jpg"),
        transformation: { width: 400, height: 225 }, altText: { title: "Tab Ringkasan", description: "Tampilan tab Ringkasan SATRIA", name: "ring" } })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [r("Tampilan tab Ringkasan: KPI, peta P0 2026, temuan utama, dan rekomendasi kunci.", { size: 20, italics: true })] }),
      new Paragraph({ spacing: SP, children: [b("Panduan singkat untuk juri (9 tab, masing-masing satu layar penuh tanpa gulir)")] }),
      ...[
        ["Ringkasan", "6 KPI, peta P0 resmi / perkiraan satelit / selisih, 5 temuan utama, 3 rekomendasi kunci."],
        ["Masalah & Data", "masalah & urgensi, 4 pertanyaan analisis, 14 dataset (sumber–periode–jumlah–variabel), alur kerja."],
        ["Peta Radar", "9 lapisan + 17 fitur satelit, animasi 2019→2026, fokus provinsi, klik wilayah → profil & tren."],
        ["Lab Model", "(A) 3 skenario validasi; (B) deteksi dini out-of-time 2025–2026; (C) audit: permutasi, kurva belajar, AlphaEarth."],
        ["Mengapa Miskin?", "SHAP global, dependence plot, pangsa orang miskin, tiga wajah kemiskinan."],
        ["Prioritas & Rekomendasi", "slider bobot (skor dihitung ulang langsung), peta & 11 prioritas teratas, unduh CSV 514 wilayah, paket intervensi."],
        ["Simulator Kebijakan", "anggaran untuk k kab/kota → % orang miskin terjangkau per aturan penargetan; biaya keterlambatan data."],
        ["Profil Wilayah", "narasi otomatis per kab/kota, lintasan P0 + nowcast + proyeksi 2027, waterfall SHAP."],
        ["Metodologi", "metode, keterbatasan & etika, AI Assistance Disclosure, sumber terverifikasi."],
      ].map(([t, d]) => new Paragraph({ spacing: { line: 252, after: 0 }, indent: { left: 200 }, children: [b("• " + t + ": ", { size: 22 }), r(d, { size: 22 })] })),
    ],
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(process.argv[2] || "/home/claude/docs/DASHBOARD_PejuangSkripsi_PolstatSTIS.docx", buf); console.log("ok"); });
