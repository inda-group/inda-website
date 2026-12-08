"""Rebuild the single case-study pages (track-record/<slug>/) in every language.

Reads the existing generated page (old layout: case-hero / case-facts / case-body)
plus the case card on the language's track-record index (metric, tags), and writes
the new layout: photo hero with the headline metric, facts strip, result first,
situation, a 4-step timeline, services row. Text stays exactly as it was.

Run from the repo root:  python3 scripts/gen/case_pages.py
"""
import re, pathlib
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parents[2] / "site/src/pages"
LANGS = ["", "de", "es", "fr", "sr"]
CASES = {
    "private-bank-austria-transact-upgrade": ("core", "/media/hero-integrators.jpg"),
    "manufacturer-germany-s4hana-conversion": ("sap", "/media/hero-sap.jpg"),
    "temenos-partner-switzerland-team-extension": ("team", "/media/about-team.jpg"),
    "private-bank-luxembourg-temenos-data-hub": ("data", "/media/industries/banking-detail.jpg"),
}


def inner(el):
    return el.decode_contents().strip() if el else ""


def cards(lang):
    p = ROOT / lang / "track-record/index.astro"
    soup = BeautifulSoup(p.read_text(), "html.parser")
    out = {}
    for c in soup.select("article.case2"):
        href = c.select_one("a.case__link")["href"].rstrip("/").split("/")[-1]
        m = c.select_one(".case2__metric")
        out[href] = {
            "line": inner(c.select_one(".case2__line")),
            "metric": inner(m.find("b")),
            "metric_txt": inner(m.find("span")),
            "tags": [inner(li) for li in c.select(".case2__tags li")],
        }
    return out


def build(path, card, line, img):
    src = path.read_text()
    a, b = src.index("<main>"), src.index("</main>") + len("</main>")
    soup = BeautifulSoup(src[a:b], "html.parser")
    if soup.select_one(".case3-hero"):
        return False  # already converted
    hero = soup.select_one(".case-hero")
    back = hero.select_one(".case-hero__back")
    eyebrow = inner(hero.select_one(".eyebrow"))
    h1 = inner(hero.find("h1"))
    lead = inner(hero.select_one(".lead"))
    rgn = hero.select_one(".case-hero__map svg")
    rgn["class"] = "rgn"
    rgn["width"] = rgn["height"] = "56"
    rgn["aria-hidden"] = "true"
    for k in ("role", "aria-label"):
        if rgn.has_attr(k):
            del rgn[k]
    facts = soup.select_one(".case-facts")
    stats = facts.select(".stat")
    dl = facts.select(".case-facts__list > div")
    blocks = soup.select(".case-body__block")
    sit, did, res = blocks[0], blocks[1], blocks[2]
    aside = soup.select_one(".case-body__aside")
    rest = "".join(str(s) for s in soup.select("main > section")[3:])

    sit_h, sit_p = inner(sit.find("h2")), "".join(str(p) for p in sit.find_all("p") if "eyebrow" not in (p.get("class") or []))
    did_h = inner(did.find("h2"))
    steps = did.select(".case-steps li")
    res_h, res_p = inner(res.find("h2")), "".join(str(p) for p in res.find_all("p") if "eyebrow" not in (p.get("class") or []))
    # first fact pair that is the country gets the region map
    facts_html = ""
    for i, d in enumerate(dl):
        dt, dd = inner(d.find("dt")), inner(d.find("dd"))
        map_ = f'<span class="case3-facts__map">{rgn}</span>' if i == 1 else ""
        facts_html += f'<div><dt>{dt}</dt><dd>{map_}{dd}</dd></div>'
    labels = aside.select(".case-body__label")
    svc_lists = aside.select(".case-body__services")
    links = "".join(str(li) for li in svc_lists[0].find_all("li"))
    ind_label = inner(labels[1]) if len(labels) > 1 else ""
    ind_links = "".join(str(li) for li in svc_lists[1].find_all("li")) if len(svc_lists) > 1 else ""
    note = inner(aside.select_one(".case-body__note"))
    stats_html = "".join(
        f'<div class="case3-stat"><b>{inner(s.find("b"))}</b><span>{inner(s.find("span"))}</span></div>' for s in stats
    )
    tl = "".join(
        f'<li><span class="case3-tl__dot" aria-hidden="true">{i+1:02d}</span><h3>{inner(li.find("h3"))}</h3><p>{inner(li.find("p"))}</p></li>'
        for i, li in enumerate(steps)
    )
    tags = "".join(f"<li>{t}</li>" for t in card["tags"])

    html = f"""<main> <section class="case3-hero" data-line="{line}"> <div class="wrap case3-hero__grid"> <div class="case3-hero__text"> {back} <p class="eyebrow case3-hero__eyebrow">{eyebrow}</p> <h1>{h1}</h1> <p class="lead">{lead}</p> <ul class="case3-tags">{tags}</ul> </div> <figure class="case3-hero__media"> <img src="{img}" alt="" loading="eager" decoding="async" width="1200" height="900"> <figcaption class="case3-hero__metric"><b>{card['metric']}</b><span>{card['metric_txt']}</span></figcaption> </figure> </div> </section> <section class="case3-facts" data-line="{line}"> <div class="wrap"> <dl class="case3-facts__list">{facts_html}</dl> </div> </section> <section class="section case3-result" data-line="{line}"> <div class="wrap case3-split"> <div class="case3-split__head"> <p class="eyebrow">01</p> <h2>{res_h}</h2> </div> <div class="case3-split__body"> <div class="case3-stats">{stats_html}</div> {res_p} </div> </div> </section> <section class="section case3-situation"> <div class="wrap case3-split"> <div class="case3-split__head"> <p class="eyebrow">02</p> <h2>{sit_h}</h2> </div> <div class="case3-split__body case3-prose">{sit_p}</div> </div> </section> <section class="section section--surface case3-did" data-line="{line}"> <div class="wrap"> <div class="case3-split__head"><p class="eyebrow">03</p><h2>{did_h}</h2></div> <ol class="case3-tl">{tl}</ol> </div> </section> <section class="section case3-links"> <div class="wrap case3-links__grid"> <div><p class="case-body__label">{inner(labels[0])}</p><ul class="case3-chips">{links}</ul></div> <div><p class="case-body__label">{ind_label}</p><ul class="case3-chips">{ind_links}</ul></div> <p class="case3-links__note">{note}</p> </div> </section> {rest} </main>"""
    path.write_text(src[:a] + html + src[b:])
    return True


if __name__ == "__main__":
    n = 0
    for lang in LANGS:
        cs = cards(lang)
        for slug, (line, img) in CASES.items():
            p = ROOT / lang / "track-record" / slug / "index.astro"
            n += build(p, cs[slug], line, img)
    print("rebuilt", n, "pages")


def more_cases():
    """'More cases': the other three cases as the same cards as on the Track record list."""
    n = 0
    for lang in LANGS:
        idx = BeautifulSoup((ROOT / lang / "track-record/index.astro").read_text(), "html.parser")
        arts = {a.select_one("a.case__link")["href"].rstrip("/").split("/")[-1]: a for a in idx.select("article.case2")}
        for slug in CASES:
            p = ROOT / lang / "track-record" / slug / "index.astro"
            src = p.read_text()
            a, b = src.index("<main>"), src.index("</main>") + len("</main>")
            soup = BeautifulSoup(src[a:b], "html.parser")
            sec = [s for s in soup.select("main > section.section--surface") if s.select_one(".head-row")][-1]
            others = []
            for s, art in arts.items():
                if s == slug:
                    continue
                art = BeautifulSoup(str(art), "html.parser").article
                art["class"] = [c for c in art["class"] if c != "case2--feature"]
                art.attrs.pop("hidden", None)
                others.append(str(art))
            grid = sec.select_one(".grid, .case2-grid")
            new = BeautifulSoup(f'<div class="case2-grid case3-more">{"".join(others)}</div>', "html.parser")
            grid.replace_with(new)
            p.write_text(src[:a] + str(soup) + src[b:])
            n += 1
    print("more cases:", n)


if __name__ == "__main__":
    more_cases()
