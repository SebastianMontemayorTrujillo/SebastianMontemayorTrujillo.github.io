"""Build a small static portfolio; only copy public assets into dist."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import html
import json
import os
import shutil

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("index.html", "now.html", "entrenamientos.html", "other.html", "privacidad.html")
GENERATED = (*PAGES, "robots.txt", "sitemap.xml")
DEFAULT_HOST = "sebastianmontemayortrujillo.github.io"


def https_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Public URLs must use HTTPS without credentials")
    return value.rstrip("/")


def build(*, sync_pages=False):
    output = ROOT / "dist"
    if output.exists():
        shutil.rmtree(output)
    output.mkdir()
    render(output, for_pages=sync_pages)
    if sync_pages:
        for name in GENERATED:
            shutil.copyfile(output / name, ROOT / name)


def render(output, *, for_pages=False):
    config = json.loads((ROOT / "site.json").read_text())
    if for_pages:
        # Never publish a preview domain or preview robots policy in the source branch.
        origin = https_url(config["site_url"] or "https://" + DEFAULT_HOST)
        production = True
    else:
        origin = https_url(os.getenv("SITE_URL") or config["site_url"] or
                           "https://" + os.getenv("VERCEL_PROJECT_PRODUCTION_URL", DEFAULT_HOST))
        production = os.getenv("VERCEL_ENV") == "production"
    blog_url = config["blog_url"]
    blog_link = f'<a href="{html.escape(https_url(blog_url), quote=True)}/">blog</a>' if blog_url else ""
    form_url = config["entrenamientos_form_url"]
    form_link = f'<p><a href="{html.escape(https_url(form_url), quote=True)}">Formulario</a></p>' if form_url else ""
    for page in PAGES:
        source = (ROOT / "scripts" / "templates" / page).read_text()
        source = source.replace("https://sebastianmontemayortrujillo.github.io", html.escape(origin, quote=True))
        # The source repository never contained og.png. Avoid broken share images.
        source = "\n".join(line for line in source.splitlines()
                           if 'og:image' not in line and 'twitter:image' not in line)
        source = source.replace('content="summary_large_image"', 'content="summary"')
        source = source.replace("</head>", '<link rel="icon" href="data:,">\n</head>')
        if not production:
            source = source.replace("</head>", '<meta name="robots" content="noindex, nofollow">\n</head>')
        for key, name in (("google_site_verification", "google-site-verification"),
                          ("bing_site_verification", "msvalidate.01")):
            value = config.get(key, "")
            if value:
                source = source.replace("</head>", f'<meta name="{name}" content="{html.escape(value, quote=True)}">\n</head>')
        source = source.replace("</head>", '<meta name="referrer" content="strict-origin-when-cross-origin">\n</head>')
        if page == "index.html":
            graph = {"@context": "https://schema.org", "@graph": [
                {"@type": "Person", "@id": origin + "/#sebastian", "name": "Sebastian Montemayor Trujillo",
                 "url": origin + "/", "sameAs": ["https://github.com/SebastianMontemayorTrujillo"]},
                {"@type": "WebSite", "url": origin + "/", "name": "Sebastian Montemayor Trujillo",
                 "inLanguage": "es", "publisher": {"@id": origin + "/#sebastian"}},
            ]}
            data = json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")
            source = source.replace("</head>", f'<script type="application/ld+json">{data}</script>\n</head>')
        source = source.replace("<!-- blog-link -->", blog_link)
        source = source.replace("<!-- entrenamientos-link -->", form_link)
        if page != "privacidad.html":
            privacy = '<p><a href="privacidad.html">Privacidad</a></p>'
            if "</footer>" in source:
                source = source.replace("</footer>", privacy + "</footer>")
            else:
                source = source.replace("</body>", "<footer>" + privacy + "</footer>\n</body>")
        (output / page).write_text(source + "\n")
    shutil.copyfile(ROOT / "style.css", output / "style.css")
    urls = [origin + ("/" if page == "index.html" else "/" + page) for page in PAGES]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{html.escape(url)}</loc></url>" for url in urls) + "</urlset>\n"
    (output / "sitemap.xml").write_text(sitemap)
    (output / "robots.txt").write_text("User-agent: *\n" + (f"Allow: /\nSitemap: {origin}/sitemap.xml\n" if production else "Disallow: /\n"))
    print(f"Built {len(PAGES)} pages for {origin}; indexing {'enabled' if production else 'disabled'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync-pages", action="store_true",
                        help="Refresh the production HTML, robots.txt and sitemap.xml in the repository root")
    build(sync_pages=parser.parse_args().sync_pages)
