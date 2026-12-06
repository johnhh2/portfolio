# CLAUDE.md

Personal portfolio for John-Hugh Hedrick, served at https://johnhugh.com.
Plain static HTML/CSS in `site/`, no build step. Deployed to GitHub Pages by
`.github/workflows/pages.yml` on every push to `main`. Local preview:
`caddy run` (serves `site/` on http://localhost:8080).

## Pages and URLs

- Every page is `site/<path>/index.html` and is served at `https://johnhugh.com/<path>/`
  (always with the trailing slash; that's the canonical form).
- When adding a page, give it the same `<head>` block as existing pages,
  including its own `<title>`, `<meta name="description">`, `<link rel="canonical">`
  and Open Graph/Twitter tags (see "SEO checklist" below).

## Sitemap and robots

- `site/sitemap.xml` is **generated at deploy time** by `scripts/gen_sitemap.py`
  and is gitignored. Do not hand-edit or commit it.
- The generator includes every `index.html` under `site/`, and uses each page's
  last git commit date as `<lastmod>`. New pages are picked up automatically.
- To keep a page out of the sitemap and search results, add
  `<meta name="robots" content="noindex">` to its `<head>`.
- If a page's URL changes (folder renamed or moved), the sitemap updates on its
  own, but old links will 404. GitHub Pages can't do server redirects, so leave
  a stub `index.html` at the old path with
  `<meta http-equiv="refresh" content="0; url=/new/path/">` plus
  `<link rel="canonical" href="https://johnhugh.com/new/path/">` and `noindex`.
  Update any internal links and JSON-LD URLs pointing at the old path.
- `site/robots.txt` allows everything and points to the sitemap; it rarely needs changes.
