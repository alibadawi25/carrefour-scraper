"""Tests for the bugs we fixed, using a small fake shop on this computer (no internet).

Run with:  .venv\\Scripts\\python -m pytest tests -v
"""

import asyncio
import os
import tempfile
import threading
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

# Keep test data out of the project's own storage folder.
os.environ['CRAWLEE_STORAGE_DIR'] = tempfile.mkdtemp()

from apify import Actor

from src import main as scraper

# Crawlee ties itself to one event loop, so all tests share this one.
run = asyncio.new_event_loop().run_until_complete

PRODUCT_PAGE = r"""<html><head><title>Fake milk</title>
<link rel="stylesheet" href="/style.css">
<script src="/app.js"></script>
<script type="application/ld+json">{"name": "Fake milk 1L", "sku": "123"}</script></head>
<body><img src="/photo.jpg?im=Resize=400">
<script>self.data = "pdpResponse {\"title\":\"Fake milk 1L\",\"sku\":\"123\",
\"description\":\"A fake product for the test\"}"</script>
</body></html>"""

# On the real site "&" is stored as \\u0026amp; and the next title is "Pack Size".
AND_SIGN_PAGE = r"""<html><head><title>Cream</title>
<script type="application/ld+json">{"name": "Cream & Cooking 1L", "sku": "456"}</script>
</head><body>
<script>self.data = "pdpResponse {\"title\":\"Cream \u0026amp; Cooking 1L\"},
{\"title\":\"Pack Size\"}"</script>
</body></html>"""

SITEMAP = """<?xml version="1.0"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>http://shop/en/p/123</loc></url></urlset>"""


@pytest.fixture
def shop():
    """Start the fake shop and remember every path that is requested."""
    requested = []

    class FakeShop(BaseHTTPRequestHandler):
        def do_GET(self):
            requested.append(self.path.split('?')[0])
            body = SITEMAP if self.path.endswith('.xml') else PRODUCT_PAGE
            if self.path.endswith('/456'):
                body = AND_SIGN_PAGE
            kind = 'text/html'
            if self.path == '/app.js':
                body, kind = '', 'text/javascript'
            self.send_response(200)
            self.send_header('Content-Type', kind)
            self.end_headers()
            self.wfile.write(body.encode())

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(('127.0.0.1', 0), FakeShop)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{server.server_port}', requested
    server.shutdown()


# --- Bug 4: images and styles were blocked too late ---

@pytest.mark.parametrize('block_files', [False, True])
def test_images_and_styles_are_blocked_before_the_page_loads(shop, block_files):
    address, requested = shop
    Actor.products_by_sku = {}

    async def crawl():
        crawler = scraper._create_crawler(1, block_files=block_files)
        await crawler.run([f'{address}/en/p/123'])

    run(crawl())

    assert '/app.js' in requested                       # scripts still load
    assert '123' in Actor.products_by_sku               # the product is still read
    assert ('/photo.jpg' in requested) is not block_files
    assert ('/style.css' in requested) is not block_files


# --- Bug 5: lru_cache does not work on async functions ---

def test_lru_cache_breaks_when_a_result_is_reused():
    @lru_cache
    async def load(name):
        return name

    async def use_twice():
        await load('milk')
        await load('milk')

    with pytest.raises(RuntimeError, match='cannot reuse already awaited coroutine'):
        run(use_twice())


def test_sitemap_result_can_be_reused_and_is_downloaded_once(shop):
    address, requested = shop

    async def use_twice():
        first = await scraper.fetch_sitemap_product_urls(f'{address}/s.xml', 'en')
        second = await scraper.fetch_sitemap_product_urls(f'{address}/s.xml', 'en')
        return first, second

    first, second = run(use_twice())

    assert first == second == ['http://shop/en/p/123']
    assert requested == ['/s.xml']                      # one download, not two


# --- Wrong values found on the real site ---

class FakePage:
    """A page that only knows its HTML."""

    def __init__(self, html):
        self.html = html

    async def content(self):
        return self.html


def test_barcode_must_belong_to_our_sku():
    other = r'additionalAttributes {\"productId\":\"999\",\"barcode\":\"1111111111111\"}'
    ours = r'additionalAttributes {\"productId\":\"123\",\"barcode\":\"2222222222222\"}'
    space = ' ' * 6000

    found = {'sku': '123'}
    run(scraper.extract_barcode(FakePage(other + space + ours), found))
    assert found['barcode'] == '2222222222222'

    missing = {'sku': '123'}
    run(scraper.extract_barcode(FakePage(other), missing))
    assert not missing.get('barcode')                   # empty is better than wrong


def test_name_with_and_sign_is_read_correctly(shop):
    address, _ = shop
    Actor.products_by_sku = {}
    run(scraper._create_crawler(1).run([f'{address}/en/p/456']))
    assert Actor.products_by_sku['456']['en']['product_name'] == 'Cream & Cooking 1L'
