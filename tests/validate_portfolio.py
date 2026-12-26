"""Offline static catalog/brand regression checks; no endpoint requests."""
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from struct import unpack
from urllib.parse import urlsplit
import unittest

ROOT = Path(__file__).resolve().parents[1]
LOCALES = {
    'cs': ('projekty', 'obchod'),
    'en': ('projects', 'shop'),
    'de': ('projekte', 'shop'),
    'es': ('proyectos', 'tienda'),
    'fr': ('projets', 'boutique'),
    'pl': ('projekty', 'sklep'),
    'pt': ('projetos', 'loja'),
    'ja': ('projects', 'shop'),
}
LOGO = {
    'keyone-blue-wordmark-240.png': (240, 100, '97f41dc504dee32ee2d0f1662097ccf958c0399d55414a3c606fb0297e7c447b'),
    'keyone-blue-wordmark-480.png': (480, 200, '26f3a8202d14e5b0a1681fe6a47521cd46ccc4dcea531696f450ab1c20d6456e'),
    'keyone-blue-wordmark-960.png': (960, 400, 'e9c41274538dcc302e0dc582d9eaf410a0a4dff519e1f23f69fd21a65e9cbb56'),
    'keyone-approved-favicon-64.png': (64, 64, '581538ce4e9e23f8b659ebdb4e546d13053c8841b62fd34bc1ddc53002799e77'),
}
DOCK_URL = 'https://cxfqx5hm74-coder.github.io/dox-dock-web/'

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.raw = path.read_text(encoding='utf-8')
        self.tags = []
        self.products = {}
        self.product = None
        self.ids = Counter()
        self.feed(self.raw)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if 'id' in attrs:
            self.ids[attrs['id']] += 1
        if tag == 'article' and 'data-product' in attrs:
            self.product = attrs['data-product']
            if self.product in self.products:
                raise ValueError(f'duplicate product {self.product}: {self.path}')
            self.products[self.product] = {'text': [], 'links': []}
        if self.product and tag == 'a' and 'href' in attrs:
            self.products[self.product]['links'].append(attrs['href'])

    def handle_data(self, data):
        if self.product:
            self.products[self.product]['text'].append(data.strip())

    def handle_endtag(self, tag):
        if tag == 'article':
            self.product = None

    def links(self, name):
        return [a['href'] for t, a in self.tags
                if t == 'link' and a.get('rel') == name]

    def resolves(self, value):
        url = urlsplit(value)
        if url.scheme or url.netloc:
            return
        target = ROOT / url.path.lstrip('/') if url.path.startswith('/') else self.path.parent / url.path
        if not url.path:
            target = self.path
        elif target.is_dir():
            target /= 'index.html'
        assert target.is_file(), f'{self.path}: broken local URL {value}'
        if url.fragment and target.suffix == '.html':
            page = self if target == self.path else Page(target)
            assert page.ids[url.fragment] == 1, f'{self.path}: broken local anchor {value}'

class PortfolioTests(unittest.TestCase):
    def test_exact_brand_assets(self):
        for name, (width, height, digest) in LOGO.items():
            raw = (ROOT / name).read_bytes()
            self.assertEqual(raw[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(unpack('>II', raw[16:24]), (width, height))
            self.assertEqual(sha256(raw).hexdigest(), digest)
            offset = 8
            while offset < len(raw):
                size = unpack('>I', raw[offset:offset+4])[0]
                self.assertNotIn(raw[offset+4:offset+8], {b'eXIf', b'iTXt', b'tEXt', b'zTXt'})
                offset += size + 12
            self.assertEqual(offset, len(raw))

    def test_pages_brand_links_and_language_navigation(self):
        paths = sorted(ROOT.glob('**/index.html'))
        self.assertEqual(len(paths), 42)
        for path in paths:
            with self.subTest(path=path.relative_to(ROOT)):
                page = Page(path)
                self.assertEqual(len(page.links('canonical')), 1)
                self.assertEqual(page.links('icon'), ['/keyone-approved-favicon-64.png'])
                self.assertEqual(page.links('stylesheet'), ['/styles.css?v=24'])
                images = [a for t,a in page.tags if t == 'img' and a.get('src') == '/keyone-blue-wordmark-480.png']
                self.assertEqual(len(images), 2)
                self.assertNotIn('/keyone-wordmark-blue.svg', page.raw)
                self.assertNotIn('/keyone-studio-icon.png', page.raw)
                for tag, attrs in page.tags:
                    for key in ('href','src','poster'):
                        if key in attrs:
                            page.resolves(attrs[key])
                    for item in attrs.get('srcset','').split(','):
                        if item.strip(): page.resolves(item.strip().split()[0])
                # The Czech concept page intentionally routes to translated projects.
                if path.name == 'index.html' and path.parent.name != 'aplikace-keyone':
                    languages = {a.get('hreflang') for t,a in page.tags if t=='link' and a.get('rel')=='alternate'}
                    self.assertEqual(languages, set(LOCALES)|{'x-default'})

    def test_catalog_pending_products_and_direct_channel(self):
        for locale, (projects, shop) in LOCALES.items():
            for route in (projects, shop):
                with self.subTest(locale=locale, route=route):
                    p = Page(ROOT / locale / route / 'index.html')
                    dock = p.products['dox-dock']
                    text = ' '.join(dock['text'])
                    self.assertIn('2.5.0', text)
                    self.assertIn('299', text)
                    self.assertIn('399', text)
                    self.assertEqual(dock['links'], [DOCK_URL])
                    self.assertEqual(p.ids['dox-dock'], 1)
                    self.assertIn('class="release-note"', p.raw)
                    self.assertIn('id="finder-manager"', p.raw)
                    self.assertEqual(len([a for t,a in p.tags if t=='a' and a.get('class')=='pf-cta' and a.get('href','').startswith('https://shop.photosfinder.eu/')]), 1)
                    self.assertNotIn('100%', p.raw)
                    pending = set(p.products) - {'dox-dock'}
                    self.assertEqual(pending, {'history-future','dox-uklid','airport-ai'} if route == projects else set())
                    for id in pending:
                        self.assertEqual(p.products[id]['links'], [])
            home = Page(ROOT / locale / 'index.html')
            self.assertIn('class="shell release-update"', home.raw)
            self.assertIn(f'href="/{locale}/{projects}/#dox-dock"', home.raw)

if __name__ == '__main__':
    unittest.main(verbosity=2)
