#!/usr/bin/env python3
"""
Sổ tay KTV — build.py
Đọc  : _src/*.json  +  engine.html
Ghi  : index.html   (nhúng toàn bộ JSON vào engine)

Chạy trong chính thư mục repo:
    python build.py

KHÔNG đụng vào img/, icons/, .git/ hay bất cứ thứ gì khác.
Sau khi build, nếu đổi nội dung mà KTV cần thấy ngay: đổi VERSION trong sw.js.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC  = ROOT / '_src'
ENG  = ROOT / 'engine.html'
OUT  = ROOT / 'index.html'

def die(msg):
    print(f"LỖI: {msg}", file=sys.stderr)
    sys.exit(1)

def main():
    if not SRC.is_dir():  die(f"không thấy thư mục {SRC}")
    if not ENG.is_file(): die(f"không thấy {ENG}")

    idx = json.loads((SRC/'index.json').read_text(encoding='utf-8'))

    data, thieu_file = {}, []
    for s in idx['sops']:
        f = SRC/f"{s['id']}.json"
        if not f.is_file(): thieu_file.append(f.name); continue
        data[s['id']] = json.loads(f.read_text(encoding='utf-8'))
    if thieu_file: die("index.json nhắc tới file không tồn tại: " + ", ".join(thieu_file))

    khai_bao = {s['id'] for s in idx['sops']}
    for f in SRC.glob('*.json'):
        if f.stem != 'index' and f.stem not in khai_bao:
            print(f"  cảnh báo: _src/{f.name} chưa có trong index.json, sẽ không hiện trong app")

    bundle = json.dumps({'sops': idx['sops'], 'data': data},
                        ensure_ascii=False, separators=(',',':'))

    dung = set(re.findall(r'"(img/[^"]+)"', bundle))
    thieu = sorted(u for u in dung if not (ROOT/u).exists())
    if thieu:
        print(f"  cảnh báo: {len(thieu)} ảnh không tồn tại, KTV sẽ thấy ô trống:")
        for u in thieu[:10]: print(f"     {u}")

    thua = [str(p.relative_to(ROOT)).replace('\\','/')
            for p in (ROOT/'img').rglob('*') if p.is_file()]
    thua = [u for u in thua if u not in dung]

    html = ENG.read_text(encoding='utf-8')
    if '__DATA__' not in html: die("engine.html thiếu placeholder __DATA__")
    OUT.write_text(html.replace('__DATA__', bundle), encoding='utf-8')

    n_step = sum(len(d.get('steps',[])) for d in data.values())
    print(f"✓ index.html  {OUT.stat().st_size//1024} KB")
    print(f"  {len(data)} SOP, {n_step} bước, {len(dung)} ảnh được dùng")
    if thua: print(f"  {len(thua)} ảnh trong img/ không SOP nào dùng tới")
    cd = [s['id'] for s in idx['sops'] if s.get('needs_review')]
    if cd: print(f"  {len(cd)} SOP chưa ai duyệt")

    sw = ROOT/'sw.js'
    if sw.is_file():
        m = re.search(r"VERSION\s*=\s*'([^']+)'", sw.read_text(encoding='utf-8'))
        if m: print(f"  sw.js VERSION = {m.group(1)}  (nhớ đổi trước khi push)")

if __name__ == '__main__':
    main()
