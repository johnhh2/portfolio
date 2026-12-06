"""Fill the site-wide navigation bar and the breadcrumbs on every page.

Every site/**/index.html (except redirect stubs) must carry
<!-- site-nav:start --> / <!-- site-nav:end --> markers right after <body>.
This writes the skip link and the top navigation bar between them, marking
the current page (or the section it sits in) with aria-current.

A page may also carry <!-- breadcrumb:start --> / <!-- breadcrumb:end -->
markers inside <main>. Those get a visible breadcrumb built from the page's
BreadcrumbList JSON-LD (minus "Home"), so the visible trail and the
structured data can't drift apart.

To add or reorder a top-level page, edit NAV below and rerun.

Runs in CI before deploy. Run it locally after adding a page or changing NAV
and commit the result, so the checked-in pages match what gets deployed.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"

NAME = "John-Hugh Hedrick"
NAV = [
    ("Work", "/work/"),
    ("Projects", "/projects/"),
    ("Experience", "/experience/"),
    ("About", "/about/"),
    ("Resume", "/resume.pdf"),
]
CONTACT = ("Contact", "mailto:johnhugh1998@gmail.com")

NAV_START, NAV_END = "<!-- site-nav:start -->", "<!-- site-nav:end -->"
CRUMB_START, CRUMB_END = "<!-- breadcrumb:start -->", "<!-- breadcrumb:end -->"


def url_path(page: pathlib.Path) -> str:
    rel = page.parent.relative_to(SITE).as_posix()
    return "/" if rel == "." else f"/{rel}/"


def current(href: str, path: str) -> str:
    """aria-current for a nav link: "page" on the page itself, "true" inside its section."""
    if href == path:
        return ' aria-current="page"'
    if href != "/" and href.endswith("/") and path.startswith(href):
        return ' aria-current="true"'
    return ""


def render_nav(path: str, indent: str) -> list[str]:
    i = indent
    lines = [
        f'{i}<a class="skip-link" href="#main">Skip to content</a>',
        f'{i}<header class="site">',
        f'{i}\t<nav class="site-nav" aria-label="Main">',
        f'{i}\t\t<a class="site-name" href="/"{current("/", path)}>{NAME}</a>',
        f'{i}\t\t<ul>',
    ]
    for label, href in NAV:
        lines.append(f'{i}\t\t\t<li><a href="{href}"{current(href, path)}>{label}</a></li>')
    label, href = CONTACT
    lines += [
        f'{i}\t\t\t<li><a class="site-contact" href="{href}">{label}</a></li>',
        f'{i}\t\t</ul>',
        f'{i}\t</nav>',
        f'{i}</header>',
    ]
    return lines


def breadcrumb_items(text: str, page: pathlib.Path) -> list[tuple[str, str]]:
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', text, re.S):
        data = json.loads(block)
        for node in data.get("@graph", [data]):
            if node.get("@type") == "BreadcrumbList":
                items = sorted(node["itemListElement"], key=lambda x: x["position"])
                return [(x["name"], x["item"].removeprefix("https://johnhugh.com")) for x in items[1:]]
    raise SystemExit(f"gen_nav: {page} has breadcrumb markers but no BreadcrumbList JSON-LD")


def render_crumbs(items: list[tuple[str, str]], indent: str) -> list[str]:
    i = indent
    lines = [f'{i}<nav class="breadcrumb" aria-label="Breadcrumb">', f'{i}\t<ol>']
    for n, (name, href) in enumerate(items):
        if n == len(items) - 1:
            lines.append(f'{i}\t\t<li><span aria-current="page">{name}</span></li>')
        else:
            lines.append(f'{i}\t\t<li><a href="{href}">{name}</a></li>')
    lines += [f'{i}\t</ol>', f'{i}</nav>']
    return lines


def fill(text: str, start: str, end: str, render) -> tuple[str, bool]:
    m = re.search(rf"^([ \t]*){re.escape(start)}\n.*?^[ \t]*{re.escape(end)}", text, re.S | re.M)
    if not m:
        return text, False
    indent = m.group(1)
    block = "\n".join([f"{indent}{start}", *render(indent), f"{indent}{end}"])
    return text[: m.start()] + block + text[m.end():], True


def main() -> None:
    done = []
    for page in sorted(SITE.rglob("index.html")):
        raw = page.read_bytes().decode("utf-8")
        if 'http-equiv="refresh"' in raw:
            continue  # redirect stub
        nl = "\r\n" if "\r\n" in raw else "\n"
        text = raw.replace("\r\n", "\n")
        path = url_path(page)

        text, ok = fill(text, NAV_START, NAV_END, lambda ind: render_nav(path, ind))
        if not ok:
            raise SystemExit(f"gen_nav: {page.relative_to(ROOT)} is missing the {NAV_START} markers")
        if CRUMB_START in text:
            items = breadcrumb_items(text, page)
            text, _ = fill(text, CRUMB_START, CRUMB_END, lambda ind: render_crumbs(items, ind))

        page.write_bytes(text.replace("\n", nl).encode("utf-8"))
        done.append(path)
    print(f"Navigation filled on {len(done)} pages: " + ", ".join(done))


if __name__ == "__main__":
    main()
