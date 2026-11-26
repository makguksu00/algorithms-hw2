import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, quote, urlsplit

from .hash_table import HashTable, horner
from .shortener import Shortener

STYLE = """
* { box-sizing: border-box; }
body { background: #eff4f3; color: #152d2b; font: 17px/1.6 system-ui, sans-serif; margin: 0; }
main { width: min(1060px, calc(100% - 48px)); margin: 32px auto; }
nav { display: flex; align-items: center; gap: 24px; border-bottom: 1px solid #b9cfca;
      padding-bottom: 16px; margin-bottom: 24px; }
nav strong { margin-right: auto; }
a { color: #075d51; }
h1 { font-size: 36px; line-height: 1.15; margin: 16px 0; letter-spacing: -0.035em; }
form, .card { padding: 22px; background: white; border: 1px solid #c7dad5; border-radius: 14px; }
label { display: block; font-weight: 700; margin-bottom: 8px; }
.form-row { display: flex; align-items: stretch; gap: 10px; flex-wrap: wrap; }
input { flex: 1 1 250px; min-width: 0; padding: 12px 14px; border: 1px solid #83a49b;
        border-radius: 8px; font: inherit; }
button { background: #086a5d; color: white; border: 0; border-radius: 8px; padding: 12px 22px;
         font: inherit; font-weight: 700; cursor: pointer; }
output a { font: 700 22px ui-monospace, monospace; overflow-wrap: anywhere; }
.metrics { display: flex; gap: 18px; flex-wrap: wrap; margin: 18px 0; }
.pill { background: #dcece7; padding: 5px 12px; border-radius: 8px; }
.collision { background: #fff3d9; }
.table-wrap { overflow-x: auto; background: white; border: 1px solid #c7dad5; border-radius: 12px; }
table { width: 100%; border-collapse: collapse; }
td, th { padding: 10px 14px; border-bottom: 1px solid #e0ebe8; text-align: left; }
th { background: #dbe9e5; white-space: nowrap; }
td { overflow-wrap: anywhere; }
summary { cursor: pointer; color: #075d51; white-space: nowrap; }
pre { max-height: 215px; overflow: auto; font-size: 13px; }
code { font-family: ui-monospace, monospace; }
"""

FORM = """
<form method="post" action="/shorten">
  <label for="url">원본 URL</label>
  <div class="form-row">
    <input id="url" name="url" type="url" placeholder="https://example.org/" required>
    <button>단축 링크 만들기</button>
  </div>
</form>
"""


def render_page(title, body):
    return f"""<!doctype html>
<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | URL 단축기</title><style>{STYLE}</style>
<main><nav><strong>고급알고리즘 · 과제 2</strong><a href="/">URL 단축</a>
<a href="/table">해시 테이블</a></nav><h1>{title}</h1>{body}</main></html>"""


def hash_trace(key, capacity):
    result = 0
    steps = []
    for character in key:
        next_result = (31 * result + ord(character)) % capacity
        steps.append(f"({31} × {result} + {ord(character)}) mod {capacity} = {next_result}  {character!r}")
        result = next_result
    return "\n".join(steps)


def table_view(table, probing):
    capacity = table.capacity
    rows = list(table.rows())
    home_counts = [0] * capacity
    occupied = [False] * capacity
    for index, key, _ in rows:
        home_counts[horner(key, capacity)] += 1
        occupied[index] = True
    collisions = sum(count - 1 for count in home_counts if count > 1)
    mode = "선형 탐지" if probing else "개별 체이닝"
    entries = []
    for index, key, code in rows:
        home = horner(key, capacity)
        _, cost = table.find(key)
        row_class = ' class="collision"' if home_counts[home] > 1 else ""
        path = " → ".join(str((home + step) % capacity) for step in range(cost)) if probing else str(cost)
        entries.append(f"""<tr{row_class}><td>{home}</td><td>{index}</td><td>{path}</td>
<td><code>{escape(key)}</code></td><td><a href="/{code}">{code}</a></td>
<td><details><summary>호너 계산</summary><pre>{escape(hash_trace(key, capacity))}</pre></details></td></tr>""")
    if not entries:
        entries.append('<tr><td colspan="6">등록된 URL이 없습니다.</td></tr>')
    chains = ""
    if not probing:
        labels = [[] for _ in range(capacity)]
        for index, _, code in rows:
            labels[index].append(code)
        chain_text = "<br>".join(
            f"{index} · {' → '.join(codes + ['NULL'])}" for index, codes in enumerate(labels) if codes
        )
        chains = f'<p><strong>버킷 연결 리스트</strong><br><code>{chain_text or "NULL"}</code></p>'
    detail_header = "방문 경로" if probing else "비교한 노드 수"
    return f"""<div class="metrics"><span class="pill">{mode}</span>
<span class="pill">적재율 {len(table)}/{capacity} = {table.load_factor:.3f}</span>
<span class="pill collision">홈 버킷 충돌 {collisions}건</span></div>
<p><code>h ← (31 × h + ord(c)) mod {capacity}</code> · 노란 행은 홈 버킷이 같습니다.</p>
<div class="table-wrap"><table><thead><tr><th>홈 버킷</th><th>저장 위치</th><th>{detail_header}</th>
<th>원본 URL</th><th>코드</th><th>계산 근거</th></tr></thead>
<tbody>{''.join(entries)}</tbody></table></div>{chains}
<details class="card"><summary>빈 칸 보기</summary>
<p>{', '.join(str(i) for i, used in enumerate(occupied) if not used) or '없음'}</p></details>"""


class RequestHandler(BaseHTTPRequestHandler):
    def page(self, status, title, body):
        data = render_page(title, body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            self.page(200, "URL 단축기", FORM)
            return
        if path == "/table":
            self.page(200, "해시 테이블", table_view(self.server.shortener.urls, self.server.probing))
            return
        target = self.server.shortener.expand(path.removeprefix("/"))
        if target is None:
            self.page(404, "등록되지 않은 링크", '<p><a href="/">URL 단축기로 돌아가기</a></p>')
            return
        self.send_response(302)
        self.send_header("Location", quote(target, safe=":/?#[]@!$&'()*+,;=%"))
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        if self.path != "/shorten":
            self.page(404, "페이지를 찾을 수 없습니다", FORM)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 32768:
                raise ValueError("폼 요청의 크기를 확인하세요.")
            original = parse_qs(self.rfile.read(length).decode("utf-8"), max_num_fields=10).get("url", [""])[0]
            code = self.server.shortener.shorten(original)
        except ValueError as error:
            self.page(400, "주소를 확인하세요", f"<p>{escape(str(error))}</p>{FORM}")
            return
        host = self.headers.get("X-Forwarded-Host") or self.headers.get("Host") or "localhost"
        proto = self.headers.get("X-Forwarded-Proto", "http")
        link = escape(f"{proto}://{host}/{code}", quote=True)
        body = f'<div class="card"><output><a href="/{code}">{link}</a></output><p>{escape(original.strip())}</p></div>'
        self.page(200, "단축 링크", f"{body}<p><a href=\"/\">다른 URL 단축하기</a></p>")


def create_server(host, port, table_type=HashTable, capacity=16):
    server = HTTPServer((host, port), RequestHandler)
    server.shortener = Shortener(lambda: table_type(capacity=capacity))
    server.probing = table_type is not HashTable
    return server


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--capacity", type=int, default=16)
    parser.add_argument("--table", choices=("chain", "probe"), default="chain")
    args = parser.parse_args()
    table_type = HashTable
    if args.table == "probe":
        from .probing_table import ProbingTable

        table_type = ProbingTable
    with create_server(args.host, args.port, table_type, args.capacity) as server:
        print(f"URL shortener serving on port {args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
