#!/usr/bin/env python3
"""Build the 90-second story proof cut for lecture 1 (scenes 1-2).

Charts are drawn from Anscombe's quartet, the four datasets the deck uses
(verified against the deck's own table: A/B/C x = 10,8,13,9,11,14,6,4,12,7,5
and D x = 8,8,8,8,8,8,8,19,8,8,8).
"""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (12, 15, 20)
INK = (240, 242, 246)
DIM = (150, 158, 170)
ACC = (90, 140, 255)
F_AR = "/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf"
F_AR_R = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
F_EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_EN_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

A = {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
     "y": [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]}
B = {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
     "y": [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]}
C = {"x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
     "y": [7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]}
D = {"x": [8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8],
     "y": [6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]}


def chart(d, title, path, mode="scatter", hi=None):
    im = Image.new("RGB", (1500, 950), (17, 21, 28))
    dr = ImageDraw.Draw(im)
    L, R, T, Bm = 150, 1430, 150, 830
    dr.rectangle([L, T, R, Bm], outline=(60, 68, 82), width=2)
    # grid
    for i in range(1, 5):
        y = T + (Bm - T) * i / 5
        dr.line([L, y, R, y], fill=(34, 40, 50), width=1)
        x = L + (R - L) * i / 5
        dr.line([x, T, x, Bm], fill=(34, 40, 50), width=1)
    f = ImageFont.truetype(F_EN, 46)
    dr.text((L, 84), title, font=f, fill=INK)
    fs = ImageFont.truetype(F_EN_R, 30)
    dr.text((L, Bm + 30), "x", font=fs, fill=DIM)
    dr.text((L - 40, T - 46), "y", font=fs, fill=DIM)
    xmin, xmax = 3, 20
    ymin, ymax = 2.5, 13.5
    px = lambda v: L + (v - xmin) / (xmax - xmin) * (R - L)
    py = lambda v: Bm - (v - ymin) / (ymax - ymin) * (Bm - T)
    if mode == "scatter":
        for i, (xv, yv) in enumerate(zip(d["x"], d["y"])):
            cx, cy = px(xv), py(yv)
            r = 13
            col = ACC if (hi is None or i == hi) else (120, 130, 150)
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    im.save(path)
    return path


def zoompan(src, out, dur, z="1.0", x="iw/2", y="ih/2", scale=1.12):
    """Slow push toward (x,y) plus a small drift, rendered at 24 fps."""
    frames = max(2, int(dur * 24))
    vf = (f"scale=2400:-2,zoompan=z='min(zoom+0.0012,{1+0.0012*frames:.3f})':"
          f"x='{x}':y='{y}':d={frames}:s={W}x{H}:fps=24,format=yuv420p")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", src,
                           "-t", f"{dur:.2f}", "-vf", vf, "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "21", out])


def card(lines, out, dur, kicker=None):
    im = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(im)
    dr.rectangle([0, 0, W, 6], fill=ACC)
    y = 330
    if kicker:
        dr.text((140, y - 90), kicker, font=ImageFont.truetype(F_EN, 34), fill=ACC)
    for txt, fnt, col in lines:
        dr.text((140, y), txt, font=fnt, fill=col)
        y += 96
    p = out.replace(".mp4", ".png")
    im.save(p)
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", p,
                           "-t", f"{dur:.2f}", "-vf", "format=yuv420p,fps=24",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", out])


def tag(text, out, color=(90,140,255)):
    f = ImageFont.truetype(F_AR, 54)
    tmp = Image.new("RGB", (10, 10))
    d0 = ImageDraw.Draw(tmp)
    w = int(d0.textlength(text, font=f, direction="rtl", language="ar")) + 90
    im = Image.new("RGBA", (w, 108), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, w - 1, 107], radius=26, fill=(10, 13, 18, 215),
                         outline=color + (255,), width=3)
    dr.text((w - 45, 54), text, font=f, fill=(240, 242, 246), anchor="rm",
            direction="rtl", language="ar")
    im.save(out)


def main():
    tmp = tempfile.mkdtemp(prefix="story")
    charts = {}
    for k, d in (("A", A), ("B", B), ("C", C), ("D", D)):
        charts[k] = chart(d, f"Group {k}", os.path.join(tmp, f"chart{k}.png"))

    tags = {}
    for name, key in (("الجدول", "table"), ("الإحصائي", "stat"), ("العين", "eye")):
        pth = os.path.join(tmp, f"tag_{key}.png")
        tag(name, pth)
        tags[key] = pth

    shots = []
    tag_at = []
    def add(src, dur, **kw):
        out = os.path.join(tmp, f"s{len(shots):02d}.mp4")
        dur = dur * 1.38
        start = sum(d for _, d in shots)
        zoompan(src, out, dur, **kw)
        shots.append((out, dur))
        return start

    room = "/downloads/shot2_table.png"
    table = "/downloads/shot1_room.png"
    stat = "/downloads/shot3_stat.png"
    eye = "/downloads/shot4_eye.png"

    t = add(room, 3.0, x="iw/2", y="ih/2")                    # 1 establishing
    t = add(table, 4.0, x="iw/2", y="ih/2"); tag_at.append((tags["table"], t, t + 3.2))
    t = add(table, 2.6, x="iw*0.58", y="ih*0.42")            # 3 الجدول closer
    t = add(stat, 3.6, x="iw/2", y="ih/2"); tag_at.append((tags["stat"], t, t + 3.0))
    t = add(stat, 2.4, x="iw*0.45", y="ih*0.38")             # 5 closer
    t = add(charts["A"], 3.2)                                # 6 chart A
    t = add(eye, 3.6, x="iw/2", y="ih/2"); tag_at.append((tags["eye"], t, t + 3.0))
    t = add(eye, 2.4, x="iw*0.5", y="ih*0.44")               # 8 closer
    t = add(charts["B"], 2.6)                                # 9 chart B
    t = add(charts["C"], 2.6)                                # 10 chart C
    t = add(charts["D"], 2.6)                                # 11 chart D
    t = add(table, 2.4, x="iw*0.52", y="ih*0.4")             # 12 table beat
    t = add(charts["A"], 2.6)                                # 13 chart A again
    t = add(stat, 2.4, x="iw*0.5", y="ih*0.42")              # 14 statistician
    t = add(charts["B"], 2.4)                                # 15 chart B again
    t = add(eye, 2.6)                                        # 16 eye
    t = add(charts["C"], 2.4)                                # 17 chart C again
    t = add(room, 2.8)                                       # 18 room
    t = add(charts["D"], 2.4)                                # 19 chart D again
    t = add(table, 2.2, x="iw*0.5", y="ih*0.42")             # 20 table
    t = add(eye, 2.2)                                        # 21 eye
    # English statement cards (written, never spoken)
    card([("Four datasets can share the same mean, variance and", ImageFont.truetype(F_EN, 54), INK),
          ("correlation and still be completely different data.", ImageFont.truetype(F_EN, 54), INK)],
         os.path.join(tmp, "en1.mp4"), 4.0, kicker="SCENE 1")
    shots.append((os.path.join(tmp, "en1.mp4"), 4.0))
    card([("Visualising the data reveals structure", ImageFont.truetype(F_EN, 54), INK),
          ("that summary statistics hide.", ImageFont.truetype(F_EN, 54), INK)],
         os.path.join(tmp, "en2.mp4"), 4.0, kicker="SCENE 2")
    shots.append((os.path.join(tmp, "en2.mp4"), 4.0))

    listfile = os.path.join(tmp, "list.txt")
    with open(listfile, "w") as fh:
        for p, _ in shots:
            fh.write(f"file '{p}'\n")
    silent = os.path.join(tmp, "sil.mp4")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                           "anullsrc=r=24000:cl=mono", "-t", "1", "-c:a", "aac", silent])

    out = "/downloads/L1-story-proof.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", listfile]
    for i, (tp, a, b) in enumerate(tag_at):
        cmd += ["-i", tp]
    cmd += ["-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono"]
    fc = []
    last = "0:v"
    for i, (tp, a, b) in enumerate(tag_at):
        fc.append(f"[{last}][{i+1}:v]overlay=x=W-w-90:y=90:"
                  f"enable='between(t,{a:.2f},{b:.2f})'[v{i}]")
        last = f"v{i}"
    if fc:
        cmd += ["-filter_complex", ";".join(fc), "-map", f"[{last}]"]
    else:
        cmd += ["-map", "0:v"]
    cmd += ["-map", f"{len(tag_at)+1}:a", "-shortest", "-c:v", "libx264",
            "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "64k",
            "-movflags", "+faststart", out]
    subprocess.check_call(cmd)
    total = sum(d for _, d in shots)
    print("wrote", out, os.path.getsize(out) // 1024 // 1024, "MB", "runtime", round(total, 1), "s")


if __name__ == "__main__":
    main()
