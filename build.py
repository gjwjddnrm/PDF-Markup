#!/usr/bin/env python3
"""index.html 의 <script integrity="..."> 지문(SHA-384)을 다시 계산합니다.
editor.js 나 lib/*.js 를 고친 뒤에는 꼭 실행하세요:  python build.py
지문이 맞지 않는 스크립트는 브라우저가 실행하지 않습니다(바꿔치기 방지)."""
import base64, hashlib, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent
html = root / 'index.html'

def sri(m):
    src = m.group(1).split('?')[0]
    f = (root / src).resolve()
    if root not in f.parents: sys.exit(f'잘못된 경로: {src}')
    data = f.read_bytes()
    d = base64.b64encode(hashlib.sha384(data).digest()).decode()
    v = hashlib.sha256(data).hexdigest()[:10]  # 내용이 바뀌면 주소도 바뀜 → 예전 캐시와 섞이지 않음
    print(f'{src}: sha384-{d[:16]}…')
    return f'<script src="{src}?v={v}" integrity="sha384-{d}" crossorigin="anonymous"></script>'

s = html.read_text(encoding='utf-8')
s2, n = re.subn(r'<script src="([^"]+)" integrity="[^"]*" crossorigin="anonymous"></script>', sri, s)
if re.search(r'<script(?![^>]*\bsrc=)', s2): sys.exit('index.html: 인라인 스크립트가 있습니다 (CSP 위반)')
if re.search(r'\son[a-z]+\s*=\s*["\']', s2): sys.exit('index.html: 인라인 이벤트 속성이 있습니다 (CSP 위반)')
html.write_text(s2, encoding='utf-8')
print(f'index.html: {n}개 스크립트 지문 갱신')
