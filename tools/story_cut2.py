#!/usr/bin/env python3
"""Cut the lecture-1 story proof (scenes 1-2) to the voiced lines."""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (12, 15, 20)
INK = (240, 242, 246)
ACC = (90, 140, 255)
F_AR = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
F_EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

ROOM = "/downloads/shot1_room.png"
CLERK = "/downloads/shot2_table.png"
STAT = "/downloads/shot3_stat.png"
EYE = "/downloads/shot4_eye.png"

# line -> (audio file, character, shots[(image, focus_x, focus_y, zoom)])
LINES = [
    ("s1_01", "/downloads/speech-20261226-214342.wav", "jadwal", [(CLERK, 0.50, 0.45)]),
    ("s1_02", "/downloads/speech-20261226-214345.wav", "jadwal", [(CLERK, 0.50, 0.40)]),
    ("s1_03", "/downloads/speech-20261226-214347.wav", "jadwal", [(CLERK, 0.45, 0.50)]),
    ("s1_04", "/downloads/speech-20261226-214351.wav", "jadwal", [(CLERK, 0.42, 0.62)]),
    ("s1_05", "/downloads/speech-20261226-214353.wav", "jadwal", [(CLERK, 0.55, 0.55)]),
    ("s1_06", "/downloads/speech-20261226-214355.wav", "jadwal", [(CLERK, 0.52, 0.42)]),
    ("s1_10", "/downloads/speech-20261226-214357.wav", "ehsai", [(STAT, 0.50, 0.45)]),
    ("s1_11", "/downloads/speech-20261226-214400.wav", "ehsai", [(STAT, 0.46, 0.38)]),
    ("s1_12", "/downloads/speech-20261226-214401.wav", "ehsai", [(STAT, 0.54, 0.48)]),
    ("s2_19", "/downloads/speech-20261226-214403.wav", "ain", [(EYE, 0.50, 0.45)]),
    ("s2_20", "/downloads/speech-20261226-214406.wav", "ain", [(EYE, 0.48, 0.40)]),
    ("s2_21", "/downloads/speech-20261226-214410.wav", "ain",
     [("CH_A", 0.5, 0.5), ("CH_B", 0.5, 0.5), ("CH_C", 0.5, 0.5), ("CH_D", 0.5, 0.5)]),
    ("s2_22", "/downloads/speech-20261226-214414.wav", "ain", [(EYE, 0.52, 0.46)]),
    ("s2_13", "/downloads/speech-20261226-214418.wav", "ehsai", [(STAT, 0.50, 0.44)]),
    ("s2_14", "/downloads/speech-20261226-214422.wav", "ehsai", [(STAT, 0.46, 0.40)]),
    ("s2_15", "/downloads/speech-20261226-214430.wav", "ehsai", [("CH_A", 0.5, 0.5)]),
    ("s2_16", "/downloads/speech-20261226-214435.wav", "ehsai", [(STAT, 0.52, 0.42)]),
    ("s2_17", "/downloads/speech-20261226-214439.wav", "ehsai", [("CH_B", 0.5, 0.5)]),
]

A = {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
     "y": [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]}
B = {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
     "y": [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]}
C = {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
     "y": [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]}
D = {"x": [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8],
     "y": [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]}


def chart(d, title, path):
    im = Image.new("RGB", (1920, 1080), (16, 20, 27))
    dr = ImageDraw.Draw(im)
    L, R, T, Bm = 190, 1790, 190, 930
    dr.rectangle([L, T, R, Bm], outline=(58, 66, 80), width=2)
    for i in range(1, 5):
        y = T + (Bm - T) * i / 5
        dr.line([L, y, R, y], fill=(33, 39, 49), width=1)
        x = L + (R - L) * i / 5
        dr.line([x, T, x, Bm], fill=(33, 39, 49), width=1)
    dr.text((L, 100), title, font=ImageFont.truetype(F_EN, 60), fill=INK)
    fs = ImageFont.truetype(F_EN, 34)
    dr.text((L, Bm + 34), "x", font=fs, fill=(150, 158, 170))
    dr.text((L - 44, T - 52), "y", font=fs, fill=(150, 158, 170))
    px = lambda v: L + (v - 3) / (20 - 3) * (R - L)
    py = lambda v: Bm - (v - 2.5) / (13.5 - 2.5) * (Bm - T)
    for xv, yv in zip(d["x"], d["y"]):
        cx, cy = px(xv), py(yv)
        dr.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=ACC)
    im.save(path)
    return path


def pill(text, out):
    f = ImageFont.truetype(F_AR, 58)
    tmp = Image.new("RGB", (10, 10))
    w = int(ImageDraw.Draw(tmp).textlength(text, font=f, direction="rtl", language="ar")) + 100
    im = Image.new("RGBA", (w, 118), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w - 1, 117], radius=28, fill=(9, 12, 17, 220),
                         outline=ACC + (255,), width=3)
    dr.text((w - 50, 59), text, font=f, fill=INK, anchor="rm", direction="rtl", language="ar")
    im.save(out)
    return out


def en_card(kicker, lines, out, dur=4.0):
    im = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 8], fill=ACC)
    dr.text((160, 380), kicker, font=ImageFont.truetype(F_EN, 38), fill=ACC)
    y = 470
    for ln in lines:
        dr.text((160, y), ln, font=ImageFont.truetype(F_EN, 62), fill=INK)
        y += 92
    p = out.replace(".mp4", ".png")
    im.save(p)
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", p, "-t",
                           f"{dur:.2f}", "-vf", "format=yuv420p,fps=24", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "20", out])
    return dur


def shot_clip(src, out, dur, fx, fy, pill_png=None):
    """Pan across an upscaled still: real movement, exact duration."""
    D = max(dur, 0.2)
    x0 = max(0.0, min(0.7, fx - 0.15)); x1 = max(0.0, min(1.0, fx + 0.15))
    y0 = max(0.0, min(0.7, fy - 0.10)); y1 = max(0.0, min(1.0, fy + 0.10))
    vf = (f"scale=2560:-2,crop=1920:1080:"
          f"x='(iw-1920)*({x0:.3f}+({x1:.3f}-{x0:.3f})*min(t/{D:.3f},1))':"
          f"y='(ih-1080)*({y0:.3f}+({y1:.3f}-{y0:.3f})*min(t/{D:.3f},1))',"
          "fps=24,format=yuv420p")
    if pill_png:
        fc = (f"[0:v]{vf}[bg];[bg][1:v]overlay=x=W-w-110:y=110:"
              f"enable='between(t,0,3.0)'[v]")
        subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t",
                               f"{dur:.3f}", "-i", src, "-i", pill_png,
                               "-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.3f}",
                               "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
                               "-pix_fmt", "yuv420p", out])
        return
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-t", f"{dur:.3f}",
                           "-i", src, "-vf", vf, "-t", f"{dur:.3f}",
                           "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
                           "-pix_fmt", "yuv420p", out])


def resolve(p):
    import glob as _g
    if os.path.exists(p):
        return p
    stem = p[:-4]
    hits = sorted(_g.glob(stem + "*.wav"))
    return hits[0] if hits else p


def dur_of(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                          "format=duration", "-of", "csv=p=0", p]).decode())


def main():
    tmp = tempfile.mkdtemp(prefix="cut2")
    charts = {k: chart(d, f"Group {k[3]}", os.path.join(tmp, f"c{k[3]}.png"))
              for k, d in (("CH_A", A), ("CH_B", B), ("CH_C", C), ("CH_D", D))}

    pills = {}
    for who, label in (("jadwal", "الجدول"), ("ehsai", "الإحصائي"), ("ain", "العين")):
        pills[who] = pill(label, os.path.join(tmp, f"p_{who}.png"))

    clips, audio_parts = [], []
    pill_times, seen = [], set()
    t = 0.0

    # establishing shot, no line
    p = os.path.join(tmp, "est.mp4")
    shot_clip(ROOM, p, 1.6, 0.5, 0.5)
    clips.append(p)
    t += 1.6

    for name, wav, who, shots in LINES:
        wav = resolve(wav)
        d = dur_of(wav)
        per = d / len(shots)
        first = True
        for src, fx, fy in shots:
            srcp = charts.get(src, src)
            out = os.path.join(tmp, f"v{len(clips):03d}.mp4")
            pl = pills[who] if (first and who not in seen) else None
            shot_clip(srcp, out, per, fx, fy, pl)
            clips.append(out)
            first = False
        audio_parts.append((wav, 0.18))
        if who not in seen:
            seen.add(who)
            pill_times.append((who, t, t + 3.0))
        t += d + 0.18

    # english cards
    e1 = os.path.join(tmp, "en1.mp4")
    t += 0.4
    d1 = en_card("SCENE 1", ["Four datasets can share the same mean, variance and",
                             "correlation and still be completely different data."], e1, 4.2)
    clips.append(e1)
    audio_parts.append((None, 0.4 + d1))
    t += d1

    e2 = os.path.join(tmp, "en2.mp4")
    d2 = en_card("SCENE 2", ["Visualising the data reveals structure",
                             "that summary statistics hide."], e2, 4.2)
    clips.append(e2)
    audio_parts.append((None, d2))

    # audio track
    sil = os.path.join(tmp, "s.mp3")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                           "anullsrc=r=24000:cl=mono", "-t", "0.1", "-q:a", "9", sil])
    concat_a = os.path.join(tmp, "a.txt")
    with open(concat_a, "w") as fh:
        for wav, gap in audio_parts:
            if wav:
                fh.write(f"file '{wav}'\n")
            g = os.path.join(tmp, f"g{gap:.2f}.mp3")
            if not os.path.exists(g):
                subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                                       "anullsrc=r=24000:cl=mono", "-t", f"{gap:.2f}",
                                       "-q:a", "9", g])
            fh.write(f"file '{g}'\n")
    atrack = os.path.join(tmp, "a.m4a")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                           "-i", concat_a, "-c:a", "aac", "-b:a", "128k", "-ar", "24000",
                           "-ac", "1", atrack])

    # video concat
    listf = os.path.join(tmp, "v.txt")
    with open(listf, "w") as fh:
        for c in clips:
            fh.write(f"file '{c}'\n")
    vsil = os.path.join(tmp, "v.mp4")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                           "-i", listf, "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", vsil])

    out = "/downloads/L1-story-scenes1-2.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listf,
           "-i", atrack, "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
           "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out]
    subprocess.check_call(cmd)
    print("wrote", out, round(dur_of(out), 1), "s")


if __name__ == "__main__":
    main()
