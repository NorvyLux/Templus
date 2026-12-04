"""Logo Templus en vectoriel, redessiné d'après le logo d'origine (PNG 250x130) : mêmes unités."""
import pathlib
SW = 4.2  # épaisseur du trait des lettres

BUBBLE = ("M42.5 20H63Q68.3 20 68.3 25.5V34.5H102Q114.1 34.5 114.1 46.5V96Q114.1 116 94 116H68.5"
          "Q70.5 123 75 130.5Q61 126.5 51 120Q37.5 112 36.9 96V75H23Q17.9 75 17.9 70V48.5Q17.9 43.5 23 43.5H36.9V26Q36.9 20 42.5 20Z")

def mark(gid):
    return f'''<defs>
<linearGradient id="{gid}" x1="40" y1="28" x2="112" y2="112" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F7E80E"/><stop offset=".5" stop-color="#F8C80C"/><stop offset="1" stop-color="#F27A06"/></linearGradient>
<linearGradient id="{gid}s" x1="0" y1="0" x2="30" y2="52" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F9DC10"/><stop offset="1" stop-color="#F6C70C"/></linearGradient>
</defs>
<g fill="url(#{gid}s)">
<rect x="1.3" y="8" width="8.3" height="8.3" rx="2"/>
<rect x="26" y="1.6" width="11.5" height="11.5" rx="2.6"/>
<rect x="11.2" y="17.8" width="18.3" height="18.3" rx="3.8"/>
<rect x="0" y="40.6" width="10.9" height="11.6" rx="2.6"/>
</g>
<path fill="url(#{gid})" d="{BUBBLE}"/>'''

def word(ink):
    return f'''<g fill="none" stroke="{ink}" stroke-width="{SW}">
<path d="M61.9 57.5H82.4M72.1 57.5V91.4"/>
<path d="M86.4 80.45H105.3A9.45 9.45 0 1 0 102.5 87.1"/>
<path d="M114.9 92V79.45A7.45 7.45 0 0 1 129.8 79.45V92M129.8 79.45A7.45 7.45 0 0 1 144.7 79.45V92"/>
<path d="M156.4 98.4V72"/><ellipse cx="165.8" cy="80.6" rx="9.4" ry="9.3"/>
<path d="M187 63.1V92"/>
<path d="M199.2 69.6V81.25A8.65 8.65 0 0 0 216.5 81.25V69.6"/>
<path d="M201 94.6Q207.85 100.4 214.7 94.6" stroke-linecap="round"/>
<path d="M242.6 72H231A4.5 4.5 0 0 0 231 81H236.05A4.45 4.45 0 0 1 236.05 89.9H224.4"/>
</g>
<circle cx="246.5" cy="66.2" r="3.2" fill="{ink}"/>'''

def tagline(ink, txt):
    return f'<text x="62" y="118" font-family="Plus Jakarta Sans,Poppins,Segoe UI,Arial,sans-serif" font-size="15" font-weight="600" fill="{ink}" letter-spacing=".3">{txt}</text>'

def svg(vb, body, label="Templus"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" role="img" aria-label="{label}">\n{body}\n</svg>\n'

out = pathlib.Path("out"); out.mkdir(exist_ok=True)
for name, ink in [("noir", "#111111"), ("marine", "#173B4E"), ("blanc", "#FFFFFF")]:
    (out / f"templus-logo-{name}.svg").write_text(svg("0 0 250 131", mark("tg-" + name) + word(ink)))
(out / "templus-symbole.svg").write_text(svg("0 0 115 131", mark("tg-sym"), "Templus"))
