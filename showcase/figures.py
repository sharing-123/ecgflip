"""Draws the number card and the forest plot of the README, light and dark, from docs/evidence.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = json.loads((ROOT / "docs/evidence.json").read_text(encoding="utf-8"))
SERIF, SANS = "Cormorant, Didot, 'Bodoni 72', Georgia, serif", "'Instrument Sans', 'Segoe UI', Helvetica, Arial, sans-serif"
THEMES = {
    "dark": dict(a="#3a0d1b", b="#14060b", ink="#f6ebdd", soft="#c9a9a6", rose="#e8a98f", ruby="#ff5f7d", line="#e8a98f"),
    "light": dict(a="#ffffff", b="#f9f0ea", ink="#2a1016", soft="#6f5054", rose="#a85a3f", ruby="#a80c30", line="#c98a72"),
}


def text(x, y, s, size, fill, family=SANS, anchor="start", extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'


def frame(w, h, t, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img"><defs><linearGradient id="g" x2="0.5" y2="1"><stop stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient></defs>{body}</svg>'


def stats(t):
    n, p = E["n"], E["primary"]
    cells = [
        (f'{n["ecg"]:,}', ["ECGs read, from", f'{n["patients"]:,} patients'], t["ink"]),
        (f'{p["n"]:,}', ["patients whose first ECG", "named an acute infarct"], t["rose"]),
        (f'{100 * p["p"]:.0f}%', ["lost that statement on an", "ECG within ten minutes"], t["ruby"]),
        (f'{100 * E["sens"]["stable"]["p"]:.0f}%', ["lost it although the trace", "was clean and steady"], t["rose"]),
    ]
    body = ""
    for i, (v, words, c) in enumerate(cells):
        x = 6 + i * 299
        body += f'<rect x="{x}" y="6" width="288" height="188" rx="3" fill="url(#g)" stroke="{t["line"]}" stroke-opacity=".5"/><path d="M{x} 40V6h34M{x + 288} 160v34h-34" fill="none" stroke="{t["line"]}" stroke-width="2.5"/>'
        body += text(x + 28, 92, v, 62, c, SERIF, extra='font-weight="500" style="font-variant-numeric:lining-nums"')
        body += f'<path d="M{x + 28} 121h40l4-5 5 11 7-22 5 16h6q8-12 16 0h{288 - 28 - 28 - 83}" fill="none" stroke="{c}" stroke-width="1.6" stroke-opacity=".85" stroke-linejoin="round"/>'
        body += "".join(text(x + 28, 150 + 22 * j, w, 17, t["soft"]) for j, w in enumerate(words))
    return frame(1200, 200, t, body)


def forest(t):
    s, g = E["sens"], E["longer"]
    rows = [("All patients", E["primary"], "ruby"), ("No quality remark on either ECG", s["clean"], "rose"), ("Clean, and axis, rate and QRS steady", s["stable"], "rose"), ("Same machine both times", s["same_cart"], "rose"),
            ("Red banner on the first ECG", s["banner_first"], "rose"), ("Next ECG after 10 to 30 minutes", g["10_30min"], "ink"), ("After 30 minutes to 2 hours", g["30_120min"], "ink"), ("After 2 to 24 hours", g["2_24h"], "ink")]
    X = lambda v: 400 + v / 0.8 * 500
    y0, step = 92, 46
    end = y0 + step * (len(rows) - 1) + 30
    body = f'<rect x="4" y="4" width="1192" height="{end + 62}" rx="3" fill="url(#g)" stroke="{t["line"]}" stroke-opacity=".5"/><path d="M{X(0.25)} 56V{end}" stroke="{t["line"]}" stroke-dasharray="5 5"/>' + text(X(0.25), 42, "25%, set in advance", 15, t["rose"], anchor="middle")
    for i, (name, e, c) in enumerate(rows):
        y = y0 + i * step
        body += text(40, y + 6, name, 18, t["ink"]) + f'<path d="M{X(e["lo"]):.1f} {y}H{X(e["hi"]):.1f}" stroke="{t[c]}" stroke-width="12" stroke-opacity=".2" stroke-linecap="round"/><path d="M{X(e["lo"]):.1f} {y}H{X(e["hi"]):.1f}" stroke="{t[c]}" stroke-width="2"/><circle cx="{X(e["p"]):.1f}" cy="{y}" r="6.5" fill="{t[c]}"/>'
        body += text(1160, y + 6, f'<tspan font-family="{SERIF}" font-size="23">{100 * e["p"]:.1f}%</tspan><tspan fill="{t["soft"]}" font-size="15" dx="10">{100 * e["lo"]:.1f} to {100 * e["hi"]:.1f}</tspan>', 21, t["ink"], anchor="end")
    for v in (0, 0.2, 0.4, 0.6, 0.8):
        body += text(X(v), end + 24, f"{100 * v:.0f}%", 14, t["soft"], anchor="middle")
    return frame(1200, end + 70, t, body + text(40, end + 46, "Patients whose acute infarct statement was gone, with 95% intervals", 14.5, t["soft"]))


for name, theme in THEMES.items():
    (ROOT / f"assets/stats-{name}.svg").write_text(stats(theme), encoding="utf-8")
    (ROOT / f"assets/forest-{name}.svg").write_text(forest(theme), encoding="utf-8")
print("4 plates")
