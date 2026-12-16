# -*- coding: utf-8 -*-
"""Naskah voice-over yang sinkron dengan video demo → SRT + JSON (dipakai docs/naskah.js untuk DOCX/PDF)."""
import json
import os
from pathlib import Path

REC = Path("/tmp/rec")
OUT = Path(os.environ.get("SATRIA_VIDEO_OUT", Path(__file__).resolve().parents[2] / "video"))
NASKAH = {
    "Pembuka (kartu judul)": "Maret 2026, 22,93 juta penduduk Indonesia masih miskin. Kenalkan SATRIA: sistem analitik citra satelit untuk deteksi dini kemiskinan.",
    "Ringkasan — KPI & peta": "Masalahnya, angka kemiskinan kabupaten/kota baru terbit delapan bulan setelah survei. Petanya pun timpang: dari 1,7 persen di Denpasar hingga 43,7 persen di Intan Jaya.",
    "Ringkasan — lapisan perkiraan satelit": "Ini peta yang sama, diperkirakan hanya dari citra satelit tanpa data survei. Polanya serupa: R-kuadrat 0,75.",
    "Ringkasan — kemiskinan tersembunyi (selisih)": "Selisih keduanya mengungkap kemiskinan tersembunyi. Wilayah merah lebih miskin daripada tampak fisiknya; biru lebih sejahtera daripada kondisi fisiknya.",
    "Ringkasan — temuan utama": "Lima temuan utama, termasuk deteksi dini 117 hari dan sebuah paradoks: 71 persen orang miskin justru tinggal di wilayah yang terang.",
    "Masalah & Data": "Tab Masalah dan Data memuat urgensi, empat pertanyaan analisis, dan 14 sumber data terbuka, dari BPS hingga sensor satelit yang diolah di Google Earth Engine, beserta alur kerjanya.",
    "Peta Radar — animasi 2019→2026": "Peta Radar menyimpan sembilan lapisan analisis. Tombol putar menampilkan perjalanan kemiskinan dari 2019 sampai 2026, tahun demi tahun. Kemiskinan sempat naik saat pandemi 2020 hingga 2021, lalu turun bertahap. Namun kantong di pegunungan Papua tetap paling gelap sepanjang periode.",
    "Peta Radar — tipologi wajah kemiskinan": "Lapisan tipologi mengelompokkan wilayah menurut alasan model menilainya miskin, hasil klaster nilai SHAP. Oranye adalah pedalaman gelap dan terisolasi, hijau perdesaan minim cahaya, dan biru wilayah terang yang terhubung.",
    "Peta Radar — klik wilayah → profil": "Klik satu wilayah: profil, status, prioritas, dan tren kemiskinannya hingga proyeksi 2027 langsung muncul.",
    "Lab Model — validasi 3 skenario": "Lab Model menguji kejujuran model dengan tiga skenario. Setiap titik diprediksi oleh model yang tidak pernah melihat angka kemiskinannya. Bahkan untuk provinsi yang sepenuhnya tersembunyi, R-kuadrat masih 0,58.",
    "Lab Model — deteksi dini": "Deteksi dini: begitu P0 provinsi rilis Agustus, SATRIA menebak P0 seluruh kabupaten/kota 117 hari sebelum rilis resminya. Diuji jujur pada 2025 dan 2026, galatnya hanya 0,27 hingga 0,28 poin persen.",
    "Lab Model — audit & AlphaEarth": "Audit kami membuktikan sinyalnya nyata. Bahkan foundation model AlphaEarth dari Google DeepMind tidak menembus 0,77. Sisanya adalah kesejahteraan yang tak tampak dari orbit.",
    "Mengapa Miskin? — SHAP & tipologi": "Explainable AI menunjukkan faktor yang paling menaikkan dan menurunkan kemiskinan, bagaimana pengaruhnya berubah, serta pangsa orang miskin di setiap tipologi.",
    "Simulator Kebijakan — kurva penargetan": "Simulator Kebijakan menjawab dilema anggaran. Bila dana hanya cukup untuk 50 wilayah, memilih menurut persentase kemiskinan hanya menjangkau 8 persen orang miskin, sedangkan menurut jumlah orang miskin 36 persen. Geser anggarannya, kurva dan tabel langsung berubah. Data yang terlambat juga membuat dua wilayah salah pilih.",
    "Prioritas & Rekomendasi — atur bobot": "Di tab Prioritas, pengambil kebijakan mengatur bobot sesuai sudut pandangnya, misalnya menaikkan bobot keterpencilan. Skor, peta, dan daftar prioritas dihitung ulang seketika, lengkap dengan rentang peringkat dari 5.000 simulasi dan paket intervensi yang berbeda untuk setiap tipologi.",
    "Profil Wilayah — Asisten SATRIA": "Profil Wilayah menulis narasi otomatis dari angka yang sudah dihitung, tanpa halusinasi. Contohnya Lampung Utara di provinsi tuan rumah, lengkap dengan alasan model.",
    "Profil Wilayah — kemiskinan tersembunyi terbesar": "Satu klik membawa kita ke Kabupaten Supiori, wilayah dengan kemiskinan tersembunyi terbesar: citra satelit memperkirakan 23 persen, kenyataannya 42 persen.",
    "Metodologi & AI disclosure": "Seluruh metode, keterbatasan, 15 sumber terverifikasi, dan deklarasi penggunaan AI terbuka di tab Metodologi, sehingga setiap angka dapat ditelusuri.",
    "Kembali ke Ringkasan": "Dengan data terbuka dan gratis, SATRIA siap menjadi radar dini kemiskinan setiap Agustus, bagi pemerintah daerah dan kementerian.",
    "Penutup (kartu akhir)": "SATRIA, dari Tim Pejuang Skripsi. From data to insight, from insight to solution. Terima kasih.",
}
J = json.loads((REC / "jadwal.json").read_text(encoding="utf-8"))
ts = lambda s: f"{int(s // 3600):02d}:{int(s % 3600 // 60):02d}:{int(s % 60):02d},{int(round(s % 1 * 1000)):03d}".replace(",1000", ",999")
mm = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
srt, rows = [], []
for i, j in enumerate(J["jadwal"], 1):
    teks = NASKAH[j["adegan"]]
    dur = j["selesai"] - j["mulai"]
    kata = len(teks.split())
    laju = kata / dur * 60
    rows.append(dict(no=i, mulai=mm(j["mulai"]), selesai=mm(j["selesai"]), detik=round(dur, 1), adegan=j["adegan"], naskah=teks,
                     kata=kata, laju=round(laju)))
    flag = "  << terlalu cepat" if laju > 165 else ""
    print(f"{mm(j['mulai'])}-{mm(j['selesai'])} {dur:5.1f}s {kata:3d} kata {laju:4.0f} kpm  {j['adegan']}{flag}")
    # pecah subtitle panjang menjadi 2 baris ±42 karakter
    w, l1 = teks.split(), ""
    while w and len(l1 + " " + w[0]) <= max(42, len(teks) // 2 + 6):
        l1 = (l1 + " " + w.pop(0)).strip()
    srt.append(f"{i}\n{ts(j['mulai'] + .15)} --> {ts(j['selesai'] - .1)}\n{l1}\n{' '.join(w)}\n")
(OUT / "DEMO_SATRIA_PejuangSkripsi.srt").write_text("\n".join(srt), encoding="utf-8")
(REC / "naskah.json").write_text(json.dumps(dict(total=J["total"], baris=rows), ensure_ascii=False, indent=1), encoding="utf-8")
print("total", mm(J["total"]), "·", sum(r["kata"] for r in rows), "kata")
