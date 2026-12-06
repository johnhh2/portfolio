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

## SEO checklist for every page

Each page's `<head>` must have, in this order (copy from an existing page):

1. `<title>`: `<Page topic> — John-Hugh Hedrick` (the home page is
   `John-Hugh Hedrick — Principal Solutions Architect`). Aim for at most ~60
   characters before the name, since Google cuts titles off around 60.
2. `<meta name="description">`: 140–155 characters, specific (company names,
   technologies, outcomes), and it must mention "John-Hugh Hedrick" or be clearly about John-Hugh.
3. `<link rel="canonical" href="https://johnhugh.com/<path>/">`: absolute URL, trailing slash.
4. Open Graph and Twitter tags: `og:type` (`profile` for home, `article` for a
   project write-up, otherwise `website`), `og:site_name`, `og:title` and
   `og:description` (same text as title/description), `og:url` (same as canonical),
   `og:image` + width/height/alt, `twitter:card` = `summary_large_image`.
5. The shared image is `site/media/og-image.jpg` (1200×630, under ~100 KB). A page
   may use its own 1200×630 image instead (e.g. a project screenshot). If the job
   title changes, regenerate this image too.

## Images: size limits

The content column is at most 48rem (768px) wide; images are sized for 2× displays.
Before committing any image, resize and recompress it to fit these limits:

| Kind | Max dimensions | Format | Max file size |
|---|---|---|---|
| Content photo (project pages) | 1600px on the long edge | JPEG, quality ~80, progressive | 300 KB |
| Screenshot, mostly photos/video | 1600px wide | JPEG, quality ~82 | 300 KB |
| Screenshot, mostly text/UI | 1600px wide | PNG (optimized) | 300 KB |
| Headshot (`media/me.jpg`) | 640×640 | JPEG | 80 KB |
| Company/brand logo | 100×100 | JPEG or PNG (SVG preferred) | 10 KB |
| Share image (`og:image`) | exactly 1200×630 | JPEG | 100 KB |

Rules:
- **Never commit original phone photos** (e.g. 4032×3024, 3–4 MB). Downscale first.
- **Strip EXIF metadata** (camera model, and above all GPS location: these are photos
  of a home). Re-saving through Pillow without passing `exif=` strips it.
- Apply EXIF orientation before stripping (`ImageOps.exif_transpose`) so photos aren't rotated.
- Every `<img>` needs `alt`, plus `width`/`height` attributes set to the file's real pixel
  size (prevents layout shift; CSS `img { height: auto }` keeps it responsive).
- Add `loading="lazy" decoding="async"` to images below the fold. Don't lazy-load the
  home page avatar or anything in the first screen.
- If a file's format changes (e.g. .png to .jpg), update every `src` that points to it.

Resize snippet (Pillow is installed; run `pyenv global 3.10.11` first if `python` is missing):

```python
from PIL import Image, ImageOps
im = ImageOps.exif_transpose(Image.open("in.jpg")).convert("RGB")
im.thumbnail((1600, 1600), Image.LANCZOS)
im.save("out.jpg", "JPEG", quality=80, optimize=True, progressive=True)
print(im.size)  # use for the width/height attributes
```

## Structured data (JSON-LD)

- `site/index.html` holds the canonical `Person` (`@id: https://johnhugh.com/#person`)
  and `ProfilePage`. Keep `jobTitle`, `worksFor`, `image`, `sameAs` and `knowsAbout`
  in step with the visible page and resume when they change.
- Every subpage has a `BreadcrumbList` matching its URL path.
- Project write-ups also get a `TechArticle` whose `author` references
  `{"@id": "https://johnhugh.com/#person"}`, and a new entry in the `ItemList`
  on `site/projects/index.html` (bump `numberOfItems`).
- After editing, check the JSON parses, and spot-check with
  https://search.google.com/test/rich-results once it's deployed.

## Resume PDF

`site/resume.pdf` is exported from Google Docs, which sets the PDF Title to the
doc's filename (e.g. "Solutions Architect Resume 2026 4.docx"). That title shows
in Google results and browser tabs. **Every time the resume is replaced**, reset
its metadata (content is untouched):

```bash
uv run -q --with pypdf python -I - site/resume.pdf <<'PY'
import sys
from pypdf import PdfReader, PdfWriter
p = sys.argv[1]; w = PdfWriter(clone_from=PdfReader(p))
w.add_metadata({"/Title": "John-Hugh Hedrick — Resume", "/Author": "John-Hugh Hedrick",
    "/Subject": "Resume of John-Hugh Hedrick, Principal Solutions Architect"})
w.viewer_preferences.display_doctitle = True
w.write(p)
PY
```
