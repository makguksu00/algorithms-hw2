from urllib.parse import urlsplit

from .base62 import ALPHABET, encode
from .hash_table import HashTable


class Shortener:
    def __init__(self, table_factory=HashTable):
        self.urls = table_factory()
        self.codes = table_factory()
        self.next_id = 1

    def shorten(self, url):
        url = url.strip()
        if len(url) > 2048 or '\\' in url or any(
            c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url
        ):
            raise ValueError("주소의 길이, 공백, 역슬래시를 확인하세요.")
        if not url.startswith(("https://", "http://")) or not urlsplit(url).hostname:
            raise ValueError("호스트가 있는 http:// 또는 https:// 주소를 입력하세요.")
        existing = self.urls.get(url)
        if existing is not None:
            return existing
        code = encode(self.next_id)
        self.urls.put(url, code)
        self.codes.put(code, url)
        self.next_id += 1
        return code

    def expand(self, code):
        if not code or any(character not in ALPHABET for character in code):
            return None
        return self.codes.get(code)
