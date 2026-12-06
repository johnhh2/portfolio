"""Fill the "recent projects" cards on the home page.

Reads every project card from site/projects/index.html, looks up each
project's "dateModified" in its own page's TechArticle JSON-LD, and writes the
3 most recently updated into site/index.html between the
<!-- recent-projects:start --> and <!-- recent-projects:end --> markers.
Ties keep the order of the projects page. Also sets the total in the
"All N Projects" link.

Runs in CI before deploy so the live site is always current. Run it locally
after changing a project's dateModified (or adding a project) and commit the
result, so the checked-in home page matches what gets deployed.
"""
import datetime
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
HOME = SITE / "index.html"
LIST = SITE / "projects" / "index.html"
COUNT = 3
MAX_TAGS = 4

START = "<!-- recent-projects:start -->"
END = "<!-- recent-projects:end -->"

CARD_RE = re.compile(
    r'<a class="project-card project-card--link" href="(?P<href>[^"]+)">(?P<body>.*?)</a>',
    re.S,
)
ARROW = (
    '<svg class="project-card-arrow" fill="none" stroke="currentColor" viewBox="0 0 24 24">'
    '<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/></svg>'
)


def first(pattern: str, text: str) -> str:
    m = re.search(pattern, text, re.S)
    if not m:
        raise SystemExit(f"gen_home_projects: no match for {pattern!r}")
    return m.group(1).strip()


def modified(href: str) -> str:
    page = (SITE / href.strip("/") / "index.html").read_text(encoding="utf-8")
    m = re.search(r'"dateModified":\s*"([\d-]+)"', page) or re.search(
        r'"datePublished":\s*"([\d-]+)"', page
    )
    if not m:
        raise SystemExit(f"gen_home_projects: {href} has no dateModified/datePublished")
    return m.group(1)


def render(card: dict, indent: str) -> str:
    d = datetime.date.fromisoformat(card["date"])
    pretty = f"{d:%b} {d.day}, {d.year}"
    tags = "".join(
        f'\n{indent}\t\t\t<span class="tech-tag">{t}</span>' for t in card["tags"][:MAX_TAGS]
    )
    return (
        f'{indent}<a class="project-card project-card--link" href="{card["href"]}">\n'
        f'{indent}\t<div class="project-card-body">\n'
        f'{indent}\t\t<h3>{card["title"]}</h3>\n'
        f'{indent}\t\t<p class="project-card-date">Updated <time datetime="{card["date"]}">{pretty}</time></p>\n'
        f'{indent}\t\t<p>{card["desc"]}</p>\n'
        f'{indent}\t\t<div class="project-tech">{tags}\n'
        f'{indent}\t\t</div>\n'
        f'{indent}\t</div>\n'
        f'{indent}\t{ARROW}\n'
        f'{indent}</a>'
    )


def main() -> None:
    cards = []
    for m in CARD_RE.finditer(LIST.read_text(encoding="utf-8")):
        body = m.group("body")
        cards.append({
            "href": m.group("href"),
            "title": first(r"<h2>(.*?)</h2>", body),
            "desc": re.sub(r"\s+", " ", first(r"<p>(.*?)</p>", body)),
            "tags": re.findall(r'<span class="tech-tag">(.*?)</span>', body),
            "date": modified(m.group("href")),
        })
    if not cards:
        raise SystemExit("gen_home_projects: no project cards found")
    recent = sorted(cards, key=lambda c: c["date"], reverse=True)[:COUNT]

    raw = HOME.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    text = raw.replace("\r\n", "\n")
    m = re.search(rf"^([ \t]*){re.escape(START)}\n.*?^[ \t]*{re.escape(END)}", text, re.S | re.M)
    if not m:
        raise SystemExit("gen_home_projects: markers not found in site/index.html")
    indent = m.group(1)
    block = (
        f"{indent}{START}\n"
        + "\n".join(render(c, indent) for c in recent)
        + f"\n{indent}{END}"
    )
    text = text[: m.start()] + block + text[m.end():]
    text, found = re.subn(
        r'(<a class="see-all" href="/projects/">All )\d+( Projects)',
        rf"\g<1>{len(cards)}\g<2>",
        text,
    )
    if found != 1:
        raise SystemExit('gen_home_projects: "All N Projects" link not found in site/index.html')
    HOME.write_bytes(text.replace("\n", nl).encode("utf-8"))
    print(f"Home page projects ({len(cards)} total): " + ", ".join(f'{c["href"]} ({c["date"]})' for c in recent))


if __name__ == "__main__":
    main()
