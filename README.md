# Sebastian Montemayor Trujillo

Personal website with a separate WordPress blog.

## Build and deploy

Edit page content in `scripts/templates/` and the public links in `site.json`. Run `python3 scripts/build.py --sync-pages` and commit the generated HTML, robots.txt and sitemap.xml in the repository root alongside your changes. The sync command uses the configured production origin even if your shell has preview settings.

GitHub Pages can publish directly from the root of `main` or via the `dist/` artifact in `.github/workflows/pages.yml`. Both paths serve the same production pages. The tests check the root files against a fresh build. The Jekyll configuration excludes tooling, templates and WordPress files from branch-based builds.

Set the public blog address and the Google Forms responder URL in `site.json` using `blog_url` and `entrenamientos_form_url`. Empty values omit their links. Run `python3 scripts/build.py` to generate only public HTML/CSS, robots.txt and sitemap.xml in `dist/`.

Vercel uses `vercel.json`; import this repository with framework **Other**. The build uses the Vercel production domain automatically unless `site_url` or `SITE_URL` is set. `VERCEL_ENV=production` enables indexing; previews are noindex and disallowed by robots.txt. No paid services or runtime database are needed.

Validation: `python3 -m unittest discover -s scripts -p 'test_*.py'`.

`privacidad.html` lists the contact address and links to provider privacy policies. To add Google and Bing verification tags, use the values issued by the services in `google_site_verification` and `bing_site_verification` in `site.json`.

The `Revisar sitios públicos` workflow checks public HTML, canonicals, robots, sitemaps, privacy links and legacy redirects. It runs weekly through 12 December 2026, then monthly, and can be dispatched manually. Reports are kept for 30 days. Run `python3 scripts/audit_sites.py --output search-health.json` locally. Search Console and Bing account reports provide the separate indexing and search-performance evidence.

The previous Vercel portfolio uses `legacy-vercel/` for its permanent redirects. Deploy that directory to `sebastian-portfolio` to preserve the redirect configuration.

## Migration and search engines

After the new production URL is reachable, save it in `site.json`, rebuild, and run `python3 scripts/prepare_redirects.py`. Publish only the generated `github-pages/` directory to a separate GitHub Pages branch and change Pages' source to that branch. This preserves all three old page paths with immediate HTML redirects and canonical URLs. Keep those redirects indefinitely. Vercel deployments continue to use the source branch, not the redirects branch.

Verify both old and new URL-prefix properties in Google Search Console. Use an HTML verification meta tag/file supplied by Google; copy that exact value into the deployed site, never invent one. Submit the new `/sitemap.xml`, inspect the homepage, Ahora and Entrenamientos, and request indexing. Change of Address may require server redirects that GitHub Pages cannot provide; do not report that action as completed if its validation fails. Monitor old/new properties after migration.

Add the new portfolio and WordPress blog in Bing Webmaster Tools (or import verified Search Console properties), verify ownership, and submit each sitemap. WordPress with Yoast uses `/sitemap_index.xml`. Confirm both sitemaps are fetchable by the services, especially on free hosting. Submission does not guarantee indexing.

## WordPress

See [wordpress/README.md](wordpress/README.md) for Spanish content, a local WordPress environment, the hosting import, Stripe Payment Link setup, backups and maintenance. Credentials, generated backups and local evidence are excluded from git and from the Vercel output.

## Rollback

Vercel can promote the previous known-good deployment. Keep the current GitHub Pages source unchanged until the Vercel site is verified; to undo a later migration, restore Pages' source branch to the original main branch. Before updating WordPress, save SQL and wp-content outside the public web directory.
