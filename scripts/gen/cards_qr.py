"""QR codes and home-screen manifests for the digital business cards (site/src/data/cards.json).

For each person writes to site/public/card/<slug>/:
  qr-contact.svg / .png   the whole vCard inside the QR: scanning adds the contact, no internet needed
  qr-link.svg / .png      https://inda-group.com/card/<slug>/ (for the printed card)
  manifest.webmanifest    so the card can be added to the phone's home screen as an icon

Needs the `segno` package only on the machine that runs it (pip install segno); the outputs are committed.
Run from the repo root after changing cards.json:  python3 scripts/gen/cards_qr.py
"""
import json, pathlib, re, segno

ROOT = pathlib.Path(__file__).resolve().parents[2]
cards = json.loads((ROOT / "site/src/data/cards.json").read_text())
org_src = (ROOT / "site/src/data/card-org.mjs").read_text()
ORG = dict(re.findall(r"(\w+): '([^']*)'", org_src))

esc = lambda s: s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")

def vcard(c):
    lines = ["BEGIN:VCARD", "VERSION:3.0",
             f"N:{esc(c['last'])};{esc(c['first'])};;;", f"FN:{esc(c['first'])} {esc(c['last'])}",
             f"ORG:{esc(ORG['name'])}", f"TITLE:{esc(c['title'])}"]
    lines += [f"TEL;TYPE={p['type']},VOICE:{p['number'].replace(' ', '')}" for p in c["phones"]]
    lines += [f"EMAIL;TYPE=INTERNET,WORK:{c['email']}",
              f"ADR;TYPE=WORK:;;{esc(ORG['street'])};{esc(ORG['city'])};;{ORG['zip']};{esc(ORG['country'])}",
              f"URL:{ORG['url']}card/{c['slug']}/"]
    if c.get("linkedin"):
        lines.append(f"X-SOCIALPROFILE;TYPE=linkedin:{c['linkedin']}")
    lines.append("END:VCARD")
    return "\r\n".join(lines) + "\r\n"

for c in cards:
    out = ROOT / "site/public/card" / c["slug"]
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("qr-contact", vcard(c)), ("qr-link", f"{ORG['url']}card/{c['slug']}/")):
        q = segno.make(data, error="m", micro=False)
        q.save(out / f"{name}.svg", scale=8, border=4, dark="#0D0E12", light="#FFFFFF", xmldecl=False)
        q.save(out / f"{name}.png", scale=20, border=4, dark="#0D0E12", light="#FFFFFF")
    (out / "manifest.webmanifest").write_text(json.dumps({
        "name": f"{c['first']} {c['last']} · INDA Group",
        "short_name": f"{c['first']} · INDA",
        "start_url": f"/card/{c['slug']}/",
        "scope": f"/card/{c['slug']}/",
        "display": "standalone",
        "background_color": "#0D0E12",
        "theme_color": "#0D0E12",
        "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}],
    }, ensure_ascii=False, indent=2) + "\n")
    print(c["slug"], "ok")
