// Naskah voice-over video demo SATRIA — sinkron dengan DEMO_SATRIA_PejuangSkripsi.mp4 (waktu mulai–selesai per adegan)
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, AlignmentType, WidthType, BorderStyle, ShadingType,
  VerticalAlign, LevelFormat } = require("docx");

const N = JSON.parse(fs.readFileSync("/tmp/rec/naskah.json", "utf8"));
const F = "Arial";
const r = (t, o = {}) => new TextRun({ text: t, font: F, size: 21, ...o });
const b = (t, o = {}) => r(t, { bold: true, ...o });
const bd = { style: BorderStyle.SINGLE, size: 4, color: "C9D1DE" };
const W = 9638;
const col = [520, 1250, 2500, 4568, 800];
const sel = (t, w, o = {}) => new TableCell({
  width: { size: w, type: WidthType.DXA }, borders: { top: bd, bottom: bd, left: bd, right: bd }, verticalAlign: VerticalAlign.CENTER,
  margins: { top: 60, bottom: 60, left: 90, right: 90 }, shading: o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: "auto" } : undefined,
  children: [new Paragraph({ alignment: o.al || AlignmentType.LEFT, spacing: { line: 288, after: 0 },
    children: [o.hdr ? b(t, { color: "FFFFFF", size: 19 }) : o.bold ? b(t, { size: o.size || 20 }) : r(t, { size: o.size || 20, color: o.color })] })],
});
const hdr = new TableRow({ tableHeader: true, children: ["No", "Waktu", "Layar / aksi di video", "Naskah voice-over (dibaca)", "Kata"]
  .map((t, j) => sel(t, col[j], { hdr: true, fill: "0F2A5C" })) });
const rows = N.baris.map((x, i) => new TableRow({ cantSplit: true, children: [
  sel(String(x.no), col[0], { al: AlignmentType.CENTER, fill: i % 2 ? "F6F8FB" : undefined }),
  sel(`${x.mulai}–${x.selesai}`, col[1], { bold: true, fill: i % 2 ? "F6F8FB" : undefined }),
  sel(x.adegan, col[2], { fill: i % 2 ? "F6F8FB" : undefined, color: "46546B", size: 19 }),
  sel(`“${x.naskah}”`, col[3], { fill: i % 2 ? "F6F8FB" : undefined, size: 21 }),
  sel(`${x.kata} (${x.detik}s)`, col[4], { al: AlignmentType.CENTER, fill: i % 2 ? "F6F8FB" : undefined, color: "7A8699", size: 17 }),
] }));
const tot = N.baris.reduce((s, x) => s + x.kata, 0);
const mm = (s) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const doc = new Document({
  styles: { default: { document: { run: { font: F, size: 21 } } } },
  numbering: { config: [{ reference: "dot", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 360, hanging: 240 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1000, bottom: 1000, left: 1134, right: 1134 } } },
    children: [
      new Paragraph({ spacing: { after: 40 }, children: [b("Naskah Voice-Over · Video Demo SATRIA", { size: 32, color: "0F2A5C" })] }),
      new Paragraph({ spacing: { after: 100 }, children: [r(`Tim Pejuang Skripsi · AI & Coding Dashboard Challenge 2026 · video DEMO_SATRIA_PejuangSkripsi.mp4 (1920×1080, ${mm(N.total)} menit, tanpa suara) · ${tot} kata ≈ 115–140 kata/menit`, { size: 19, color: "46546B" })] }),
      ...[
        [b("Cara pakai: "), r("baca kolom naskah saat waktu di kolom kedua tiba. Setiap baris sudah dihitung agar terbaca santai di dalam durasinya; jeda kecil di akhir baris itu wajar.")],
        [b("Rekam: "), r("CapCut/Clipchamp → impor MP4 → Record voiceover, atau rekam sekali jalan sambil menonton. Subtitle DEMO_SATRIA_PejuangSkripsi.srt berisi naskah yang sama (bisa diimpor sebagai teks).")],
        [b("Nada: "), r("tenang, jelas, sedikit lebih lambat dari bicara biasa; tekankan angka kunci (8 bulan, 75%, 117 hari, 71%, 8% vs 36%).")],
      ].map((c) => new Paragraph({ numbering: { reference: "dot", level: 0 }, spacing: { line: 288, after: 30 }, children: c })),
      new Paragraph({ spacing: { after: 60 }, children: [] }),
      new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: col, rows: [hdr, ...rows] }),
    ],
  }],
});
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(process.argv[2] || "/home/claude/docs/NASKAH_VoiceOver_SATRIA.docx", buf); console.log("ok"); });
