"""Generate site/sitemap.xml from every index.html under site/.

Each directory containing an index.html becomes one URL (with trailing slash).
<lastmod> is the date of the last git commit that touched that page, falling
back to today for uncommitted pages. Runs in CI before deploy; safe to run
locally too (output is gitignored).

Exclude a page by adding <meta name="robots" content="noindex"> to it.
"""
import datetime
import pathlib
import subprocess
from xml.sax.saxutils import escape

BASE = "https://johnhugh.com"
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"


def lastmod(path: pathlib.Path) -> str:
    out = subprocess.run(
        ["git", "log", "-1", "--format=%cs", "--", str(path.relative_to(ROOT))],
        cwd=ROOT, capture_output=True, text=True,
    ).stdout.strip()
    return out or datetime.date.today().isoformat()


def main() -> None:
    entries = []
    for page in sorted(SITE.rglob("index.html")):
        if 'name="robots" content="noindex' in page.read_text(encoding="utf-8"):
            continue
        rel = page.parent.relative_to(SITE).as_posix()
        url = f"{BASE}/" if rel == "." else f"{BASE}/{rel}/"
        entries.append(f"  <url>\n    <loc>{escape(url)}</loc>\n    <lastmod>{lastmod(page)}</lastmod>\n  </url>")
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries)
        + "\n</urlset>\n"
    )
    (SITE / "sitemap.xml").write_text(xml, encoding="utf-8", newline="\n")
    print(f"Wrote {len(entries)} URLs to site/sitemap.xml")


if __name__ == "__main__":
    main()
