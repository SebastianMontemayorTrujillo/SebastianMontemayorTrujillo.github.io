from email.message import Message
import unittest
from unittest.mock import patch

import audit_sites


class IndexingTests(unittest.TestCase):
    def check_homepage(self, meta="", headers=()):
        origin = "https://example.org"
        html = f"""<link rel="canonical" href="{origin}/">
            <meta name="description" content="Test site">{meta}
            <a href="privacidad.html">Privacy</a>"""
        response_headers = Message()
        for value in headers:
            response_headers["X-Robots-Tag"] = value
        xml = f"""<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
            <url><loc>{origin}/</loc></url></urlset>"""

        def fetch(url, opener=None):
            if url == origin + "/":
                return 200, response_headers, html
            if url == origin + "/robots.txt":
                return 200, {}, "User-agent: *\nAllow: /"
            if url == origin + "/sitemap.xml":
                return 200, {}, xml
            return 200, {}, ""

        with patch.object(audit_sites, "SITES", [(origin, "sitemap.xml")]), \
                patch.object(audit_sites, "fetch", fetch):
            return audit_sites.audit()["checks"][0]["errors"]

    def test_later_meta_cannot_undo_noindex(self):
        meta = '<meta name="robots" content="noindex"><meta name="robots" content="follow">'
        self.assertEqual(self.check_homepage(meta), ["Production HTML has noindex"])

    def test_reads_every_response_header(self):
        headers = ["follow", "googlebot: NOINDEX, nofollow"]
        self.assertEqual(self.check_homepage(headers=headers), ["Production HTML has noindex"])

    def test_none_is_short_for_noindex_nofollow(self):
        meta = '<meta name="ROBOTS" content="None">'
        self.assertEqual(self.check_homepage(meta), ["Production HTML has noindex"])

    def test_only_complete_directives_block_indexing(self):
        meta = '<meta name="robots" content="index, nofollow, max-image-preview: none">'
        self.assertEqual(self.check_homepage(meta, ["noindexpreview: follow"]), [])
        self.assertEqual(self.check_homepage(), [])
