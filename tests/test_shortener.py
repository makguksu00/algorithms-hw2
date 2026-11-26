import unittest
from contextlib import contextmanager
from http.client import HTTPConnection
from threading import Thread
from urllib.parse import urlencode

from src.hash_table import HashTable
from src.probing_table import ProbingTable
from src.server import create_server
from src.shortener import Shortener


@contextmanager
def run_server(table_type):
    with create_server("127.0.0.1", 0, table_type, capacity=16) as server:
        runner = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        runner.start()
        try:
            yield server.server_port
        finally:
            server.shutdown()
            runner.join()


class ShortenerTests(unittest.TestCase):
    def test_creation_deduplication_and_invalid_url(self):
        for table_type in (HashTable, ProbingTable):
            with self.subTest(table=table_type):
                app = Shortener(table_type)
                self.assertEqual(app.shorten("https://example.com/a"), "1")
                self.assertEqual(app.shorten("  https://example.com/a "), "1")
                self.assertEqual(app.shorten("https://example.com/b"), "2")
                self.assertEqual(app.expand("1"), "https://example.com/a")
                self.assertIsNone(app.expand("3"))
                self.assertIsNone(app.expand("!"))
                for url in ("ftp://example.com", "https://", "http://a b", "https://a/" + "b" * 2048,
                            r"https://example.org\oops"):
                    with self.assertRaises(ValueError):
                        app.shorten(url)

    def test_http_redirect_collision_and_errors(self):
        urls = ("https://example.com/a", "https://example.com/q")
        for table_type in (HashTable, ProbingTable):
            with self.subTest(table=table_type), run_server(table_type) as port:
                conn = HTTPConnection("127.0.0.1", port)
                try:
                    conn.request("GET", "/")
                    self.assertEqual(conn.getresponse().status, 200)
                    for url in urls:
                        conn.request("POST", "/shorten", urlencode({"url": url}),
                                     {"X-Forwarded-Host": "example.test", "X-Forwarded-Proto": "https"})
                        response = conn.getresponse()
                        self.assertEqual(response.status, 200)
                        self.assertIn("https://example.test/", response.read().decode())
                    for number, url in enumerate(urls, 1):
                        conn.request("GET", f"/{number}")
                        response = conn.getresponse()
                        self.assertEqual(response.status, 302)
                        self.assertEqual(response.getheader("Location"), url)
                        response.read()
                    conn.request("GET", "/table")
                    response = conn.getresponse()
                    self.assertIn("충돌 1건", response.read().decode())
                    conn.request("GET", "/never")
                    self.assertEqual(conn.getresponse().status, 404)
                    conn.request("POST", "/shorten", "url=invalid")
                    self.assertEqual(conn.getresponse().status, 400)
                finally:
                    conn.close()
