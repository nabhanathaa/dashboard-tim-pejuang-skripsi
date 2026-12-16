# -*- coding: utf-8 -*-
"""
Rakit video demo dari bingkai screencast (laju bingkai bervariasi) → MP4 1920×1080 30 fps (H.264), lalu tulis
jadwal adegan (detik pada video akhir) ke /tmp/rec/jadwal.json untuk naskah voice-over & SRT.
Urutan: kartu pembuka → aplikasi → kartu penutup, disambung crossfade 0,6 s.
"""
import json
import os
import subprocess
from pathlib import Path

REC = Path("/tmp/rec")
OUT = Path(os.environ.get("SATRIA_VIDEO_OUT", Path(__file__).resolve().parents[2] / "video"))
OUT.mkdir(exist_ok=True)
XF = 0.6  # durasi crossfade


def konkat(nama, ekor=0.0):
    """daftar concat ffmpeg dari stempel waktu tiap bingkai (durasi = selisih ke bingkai berikut)."""
    d = REC / nama
    fr = json.loads((d / "frames.json").read_text())
    lines = []
    for (t, f), (t2, _) in zip(fr, fr[1:] + [(fr[-1][0] + 1 / 30 + ekor, None)]):
        lines += [f"file '{d / f}'", f"duration {max(t2 - t, 1 / 60):.4f}"]
    lines.append(f"file '{d / fr[-1][1]}'")
    (d / "list.txt").write_text("\n".join(lines))
    return fr[-1][0] - fr[0][0] + 1 / 30 + ekor, fr[0][0]


def enc(nama, ekor=0.0):
    dur, t0 = konkat(nama, ekor)
    mp4 = REC / f"{nama}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(REC / nama / "list.txt"),
                    "-vf", "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "18", str(mp4)], check=True)
    real = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)]))
    return mp4, real, t0


a_mp4, a_dur, _ = enc("intro", 0.4)
b_mp4, b_dur, b_t0 = enc("app", 0.5)
c_mp4, c_dur, _ = enc("outro", 0.8)
print("durasi", a_dur, b_dur, c_dur)
akhir = OUT / "DEMO_SATRIA_PejuangSkripsi.mp4"
off1 = a_dur - XF
off2 = off1 + b_dur - XF
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(a_mp4), "-i", str(b_mp4), "-i", str(c_mp4), "-filter_complex",
                f"[0][1]xfade=transition=fade:duration={XF}:offset={off1:.3f}[ab];[ab][2]xfade=transition=fade:duration={XF}:offset={off2:.3f},"
                "format=yuv420p[v]", "-map", "[v]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-movflags", "+faststart",
                "-r", "30", str(akhir)], check=True)
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(akhir)]))
# jadwal adegan pada linimasa video akhir
fr0 = json.loads((REC / "app" / "frames.json").read_text())[0][0]
ad = [x for x in json.loads((REC / "adegan.json").read_text(encoding="utf-8")) if x["adegan"] != "selesai"]
# adegan.t diukur dari rec.t0 (time.time saat startScreencast); bingkai pertama ≈ t0 → selaraskan memakai bingkai pertama
jadwal = [dict(adegan="Pembuka (kartu judul)", mulai=0.0)]
for x in ad:
    jadwal.append(dict(adegan=x["adegan"], mulai=round(off1 + x["t"], 2)))
jadwal.append(dict(adegan="Penutup (kartu akhir)", mulai=round(off2 + 0.3, 2)))
for i, j in enumerate(jadwal):
    j["selesai"] = round(jadwal[i + 1]["mulai"], 2) if i + 1 < len(jadwal) else round(total, 2)
(REC / "jadwal.json").write_text(json.dumps(dict(total=total, jadwal=jadwal), ensure_ascii=False, indent=1), encoding="utf-8")
print("video", akhir, round(total, 1), "detik")
for j in jadwal:
    print(f"{j['mulai']:7.2f}–{j['selesai']:7.2f}  {j['adegan']}")
