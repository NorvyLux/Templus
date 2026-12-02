#!/usr/bin/env python3
"""Vidéo Templus (~18 s, 1280x720, 30 i/s), version FR et EN.
Usage : make_video.py frames  -> images de contrôle ; make_video.py render -> MP4."""
import sys, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1280, 720, 30
U = "/mnt/user-data/uploads/"
F = "/usr/share/fonts/opentype/inter/"
NAVY = (23, 59, 78); NAVY2 = (31, 74, 96); YEL = (244, 198, 81); WHITE = (255, 255, 255)
XF = 0.45  # durée du fondu entre scènes (s)

def font(w, s): return ImageFont.truetype(F + {"xb": "Inter-ExtraBold.otf", "b": "Inter-Bold.otf", "sb": "Inter-SemiBold.otf", "m": "Inter-Medium.otf"}[w], s)
ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3

TXT = {
 "fr": dict(t1="Un SMS,", t2="et on s'occupe du reste.", tag="Votre super assistant par SMS",
            c=["Dépôt et retrait au pressing", "Contrôle de votre véhicule", "Prise en charge de votre voiture"],
            duo1="On s'occupe de votre voiture…", duo2="…vous gardez votre journée.",
            end1="Écrivez-nous.", end2="Réponse en 5 minutes · 7h – 20h", zones="Metz · Thionville · Luxembourg"),
 "en": dict(t1="One text,", t2="and we handle the rest.", tag="Your personal assistant by text",
            c=["Dry cleaning drop-off & pick-up", "Checking your car", "Collecting your car"],
            duo1="We take care of your car…", duo2="…you keep your day.",
            end1="Text us.", end2="Reply within 5 minutes · 7am – 8pm", zones="Luxembourg · Metz · Thionville"),
}

def bg():
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):  # léger dégradé
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * k) for i in range(3)))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse((W - 420, -260, W + 260, 420), fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    im.paste(Image.new("RGB", (W, H), YEL), (0, 0), glow)
    return im
BG = bg()
LOGO = Image.open("logo_w.png").convert("RGBA")

def cover(path, focus_y, zoom):
    im = Image.open(path).convert("RGB")
    s = W / im.width * zoom
    nw, nh = int(im.width * s), int(im.height * s)
    im = im.resize((nw, nh), Image.LANCZOS)
    cx = nw / 2; cy = focus_y * nh
    x0 = int(max(0, min(nw - W, cx - W / 2))); y0 = int(max(0, min(nh - H, cy - H / 2)))
    return im.crop((x0, y0, x0 + W, y0 + H))

def text_center(d, y, txt, f, fill, alpha=1.0, img=None):
    w = d.textlength(txt, font=f)
    d.text(((W - w) / 2, y), txt, font=f, fill=fill + (int(255 * alpha),))

def pill(d, x, y, txt, f, bgc, fg, alpha=1.0):
    w = d.textlength(txt, font=f); pad = 22; h = f.size + 26
    d.rounded_rectangle((x, y, x + w + pad * 2, y + h), radius=h // 2, fill=bgc + (int(235 * alpha),))
    d.text((x + pad, y + 11), txt, font=f, fill=fg + (int(255 * alpha),))

# ---------------------------------------------------------------- scènes
def s_intro(t, L, dur):
    im = BG.copy().convert("RGBA"); o = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(o)
    a = ease(t / 0.6)
    lg = LOGO.resize((300, int(300 * LOGO.height / LOGO.width)), Image.LANCZOS)
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    o.alpha_composite(lg, ((W - lg.width) // 2, 120 - int(16 * (1 - a))))
    f1 = font("xb", 84)
    a1 = ease((t - 0.5) / 0.6); text_center(d, 300 + 20 * (1 - a1), L["t1"], f1, WHITE, a1)
    a2 = ease((t - 1.2) / 0.6); text_center(d, 400 + 20 * (1 - a2), L["t2"], f1, YEL, a2)
    im.alpha_composite(o); return im.convert("RGB")

def s_photo(path, focus, caption, idx):
    src = Image.open(path).convert("RGB")
    PW = 600  # largeur du panneau photo (format portrait, photo entière)
    def f(t, L, dur):
        im = BG.copy().convert("RGBA")
        z = 1.0 + 0.07 * (t / dur)
        s = max(PW / src.width, H / src.height) * z
        ph = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
        x0 = (ph.width - PW) // 2; y0 = int((ph.height - H) * focus)
        ph = ph.crop((x0, y0, x0 + PW, y0 + H))
        right = idx % 2 == 0
        px = W - PW if right else 0
        im.paste(ph, (px, 0))
        o = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(o)
        tx = 70 if right else PW + 70
        a = ease((t - 0.25) / 0.55); dy = int(18 * (1 - a))
        d.rounded_rectangle((tx, 250 + dy, tx + 64, 314 + dy), radius=18, fill=YEL + (int(255 * a),))
        num = str(idx + 1); fn = font("xb", 38)
        d.text((tx + 32 - d.textlength(num, font=fn) / 2, 258 + dy), num, font=fn, fill=NAVY + (int(255 * a),))
        words = L["c"][idx]; fb = font("xb", 50)
        # retour à la ligne dans la largeur dispo
        maxw = W - PW - 140; lines = []; cur = ""
        for w in words.split():
            test = (cur + " " + w).strip()
            if d.textlength(test, font=fb) > maxw and cur: lines.append(cur); cur = w
            else: cur = test
        lines.append(cur)
        a2 = ease((t - 0.5) / 0.55)
        for k, ln in enumerate(lines):
            d.text((tx, 340 + k * 62 + int(16 * (1 - a2))), ln, font=fb, fill=WHITE + (int(255 * a2),))
        lg = LOGO.resize((190, int(190 * LOGO.height / LOGO.width)), Image.LANCZOS)
        o.alpha_composite(lg, (tx - 4, 70))
        im.alpha_composite(o); return im.convert("RGB")
    return f

def s_duo(t, L, dur):
    z = 1.02 + 0.05 * (t / dur)
    im = cover(U + "fcdb45e3-image.jpg", 0.5, z).convert("RGBA")
    g = Image.new("L", (1, 256)); g.putdata([int(max(0, (i - 130)) * 1.3) for i in range(256)])
    grad = Image.new("RGBA", (W, H), (10, 30, 40, 255)); grad.putalpha(g.resize((W, H))); im.alpha_composite(grad)
    o = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(o)
    a1 = ease((t - 0.3) / 0.5); a2 = ease((t - 1.3) / 0.5)
    pill(d, 50, 580, L["duo1"], font("b", 30), WHITE, NAVY, a1)
    pill(d, W // 2 + 30, 580, L["duo2"], font("b", 30), YEL, NAVY, a2)
    im.alpha_composite(o); return im.convert("RGB")

def s_end(t, L, dur, tel1, tel2):
    im = BG.copy().convert("RGBA"); o = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(o)
    a = ease(t / 0.6)
    lg = LOGO.resize((260, int(260 * LOGO.height / LOGO.width)), Image.LANCZOS)
    lg.putalpha(lg.getchannel("A").point(lambda v: int(v * a)))
    o.alpha_composite(lg, ((W - lg.width) // 2, 90))
    text_center(d, 230, L["tag"], font("sb", 30), (213, 228, 234), a)
    a1 = ease((t - 0.4) / 0.6); text_center(d, 290 + 16 * (1 - a1), L["end1"], font("xb", 78), WHITE, a1)
    a2 = ease((t - 0.9) / 0.6)
    f = font("b", 40)
    for i, (flag, tel) in enumerate((tel1, tel2)):
        txt = f"{flag}  {tel}"; w = d.textlength(txt, font=f) + 60; x = (W - w) / 2; y = 410 + i * 82
        d.rounded_rectangle((x, y, x + w, y + 66), radius=33, fill=(YEL if i == 0 else (255, 255, 255)) + (int(255 * a2) if i == 0 else int(40 * a2),))
        d.text((x + 30, y + 9), txt, font=f, fill=(NAVY if i == 0 else WHITE) + (int(255 * a2),))
    a3 = ease((t - 1.4) / 0.6)
    text_center(d, 600, L["end2"], font("m", 26), (213, 228, 234), a3)
    text_center(d, 640, L["zones"], font("m", 24), YEL, a3)
    im.alpha_composite(o); return im.convert("RGB")

def scenes(lang):
    fr = ("FR", "+33 7 49 54 32 10"); lu = ("LU", "+352 691 543 212")
    tel1, tel2 = (lu, fr) if lang == "en" else (fr, lu)
    return [
        (3.0, s_intro),
        (3.2, s_photo(U + "0c2c18a4-image.jpg", 0.4, "", 0)),
        (3.2, s_photo(U + "fa022506-image.jpg", 0.4, "", 1)),
        (3.2, s_photo(U + "3b782712-image.jpg", 0.3, "", 2)),
        (3.4, s_duo),
        (3.6, lambda t, L, d: s_end(t, L, d, tel1, tel2)),
    ]

def frame(sc, i, t, L):
    dur, fn = sc[i]
    im = fn(t, L, dur)
    if i > 0 and t < XF:  # fondu depuis la fin de la scène précédente, dans le même fichier
        pd, pf = sc[i - 1]
        prev = pf(pd, L, pd)
        im = Image.blend(prev, im, ease(t / XF))
    return im

def render(lang, out):
    L = TXT[lang]; sc = scenes(lang); parts = []
    for i, (dur, fn) in enumerate(sc):
        tmp = f"part_{lang}_{i}.tmp.mp4"; fin = f"part_{lang}_{i}.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
        prev_cache = None
        for k in range(int(round(dur * FPS))):
            p.stdin.write(frame(sc, i, k / FPS, L).tobytes())
        p.stdin.close()
        if p.wait() != 0: raise SystemExit("ffmpeg a échoué")
        os.replace(tmp, fin); parts.append(fin)
    with open(f"list_{lang}.txt", "w") as fh:
        fh.writelines(f"file '{x}'\n" for x in parts)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"list_{lang}.txt", "-c", "copy", "-movflags", "+faststart", out], check=True)

if __name__ == "__main__":
    if sys.argv[1] == "frames":
        for lang in ("fr", "en"):
            L = TXT[lang]; sc = scenes(lang)
            for i, (dur, fn) in enumerate(sc):
                fn(dur * 0.85, L, dur).save(f"check_{lang}_{i}.jpg", quality=88)
    else:
        for lang in ("fr", "en"):
            render(lang, f"templus-{lang}.mp4")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "4.5", "-i", f"templus-{lang}.mp4", "-frames:v", "1", "-q:v", "4", f"poster-{lang}.jpg"], check=True)
        print("OK")
