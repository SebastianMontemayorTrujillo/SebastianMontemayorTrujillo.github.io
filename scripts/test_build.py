import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

spec = importlib.util.spec_from_file_location('build', Path(__file__).with_name('build.py'))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class BuildTests(unittest.TestCase):
    def test_branch_pages_match_production_even_in_a_preview_environment(self):
        preview = {'VERCEL_ENV': 'preview', 'SITE_URL': 'https://preview.example'}
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, preview):
            output = Path(directory)
            build.render(output, for_pages=True)
            for name in build.GENERATED:
                with self.subTest(name=name):
                    self.assertEqual((build.ROOT / name).read_bytes(), (output / name).read_bytes(),
                                     'Refresh the site with python3 scripts/build.py --sync-pages')

    def test_rejects_non_https_and_credentials(self):
        for value in ['javascript:alert(1)', 'http://example.com', 'https://user:secret@example.com']:
            with self.assertRaises(ValueError):
                build.https_url(value)

    def test_preview_and_production_metadata_and_public_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = {'site_url': 'https://seb.example', 'blog_url': 'https://blog.example',
                      'entrenamientos_form_url': 'https://forms.gle/test',
                      'google_site_verification': 'test-google', 'bing_site_verification': 'test-bing'}
            (root / 'site.json').write_text(json.dumps(config))
            templates = Path('scripts/templates')
            (root / templates).mkdir(parents=True)
            for page in build.PAGES:
                (root / templates / page).write_text((build.ROOT / templates / page).read_text())
            (root / 'style.css').write_text('body {}')
            (root / '.env').write_text('PRIVATE=do-not-copy')
            output = root / 'dist'
            output.mkdir()
            (output / 'projects.html').write_text('previous build')
            for env in ['preview', 'production']:
                with patch.object(build, 'ROOT', root), patch.dict(os.environ, {'VERCEL_ENV': env, 'SITE_URL': ''}):
                    build.build()
                text = (output / 'index.html').read_text()
                self.assertEqual('noindex' in text, env == 'preview')
                self.assertIn('name="google-site-verification" content="test-google"', text)
                self.assertIn('name="msvalidate.01" content="test-bing"', text)
                self.assertIn('href="privacidad.html"', text)
                for page in build.PAGES:
                    page_text = (output / page).read_text()
                    self.assertIn('<a href="https://blog.example/">blog</a>', page_text)
                    self.assertIn('href="entrenamientos.html"', page_text)
                    self.assertNotIn('projects.html', page_text)
                    self.assertEqual('https://forms.gle/test' in page_text, page == 'entrenamientos.html')
                training = (output / 'entrenamientos.html').read_text()
                self.assertIn('href="entrenamientos.html" aria-current="page"', training)
                self.assertIn('<p><a href="https://forms.gle/test">Formulario</a></p>', training)
                self.assertNotIn('<iframe', training)
                self.assertNotIn('github.io', text)
                self.assertNotIn('og.png', text)
                self.assertFalse((output / '.env').exists())
                self.assertFalse((output / 'projects.html').exists())
                xml = ET.parse(output / 'sitemap.xml')
                self.assertEqual(len(xml.findall('{*}url')), len(build.PAGES))
                self.assertNotIn('projects.html', (output / 'sitemap.xml').read_text())
                self.assertIn('https://seb.example/entrenamientos.html', (output / 'sitemap.xml').read_text())
                self.assertEqual('Disallow: /' in (output / 'robots.txt').read_text(), env == 'preview')


if __name__ == '__main__':
    unittest.main()
