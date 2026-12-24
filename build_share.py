# -*- coding: utf-8 -*-
"""Draw the 1200x630 pictures shown when a link is shared (WhatsApp, Facebook, X…): assets/share-<slug>.jpg for
each book and share-home.jpg for the home page, rendered by headless Chrome.   usage: python3 build_share.py [slug … home]   (all without names)"""
import os, subprocess, sys, tempfile
import build_site as S

CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
A = os.path.join(S.HERE, 'assets')
CSS = """*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;direction:rtl;color:#fff;
font-family:'IBM Plex Sans Arabic',sans-serif;background:radial-gradient(ellipse at 85% 0,#4a1d19 0,#0f1115 60%);border-top:10px solid #ff2d20}
.r{display:flex;height:620px;align-items:center;gap:56px;padding:0 64px}.t{flex:1}
.t h1{font-size:50px;line-height:1.45}.t h2{font-size:29px;line-height:1.6;color:#ff6b5e;margin-top:16px;font-weight:600}
.t p{font-size:27px;color:#c9ccd4;margin-top:30px}.c{height:520px;border-radius:12px;box-shadow:0 20px 50px #000a}
.home{flex-direction:column;justify-content:center;gap:26px;text-align:center}.home h1{font-size:50px}.home .t{flex:none}.home .t p{margin-top:4px}
.home .g{display:flex;gap:18px 26px;flex-wrap:wrap;justify-content:center;width:1000px}.home .c{height:215px}"""

def shot(name, inner):
    doc = ('<!doctype html><html lang="ar"><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?'
           'family=IBM+Plex+Sans+Arabic:wght@400;600;700" rel="stylesheet"><style>%s</style><body>%s</body></html>' % (CSS, inner))
    with tempfile.TemporaryDirectory() as d:
        h, png = os.path.join(d, 'p.html'), os.path.join(d, 'p.png')
        open(h, 'w', encoding='utf-8').write(doc)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--user-data-dir=' + os.path.join(d, 'u'),
                        '--allow-file-access-from-files', '--window-size=1200,630', '--virtual-time-budget=8000',
                        '--screenshot=' + png, 'file://' + h], check=True, capture_output=True, timeout=90)
        out = os.path.join(A, 'share-%s.jpg' % name)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '82', png, '--out', out], check=True, capture_output=True)
        print(out, os.path.getsize(out) // 1024, 'KB')

img = lambda b: '<img class="c" src="file://%s">' % os.path.join(A, b['cover'])
if __name__ == '__main__':
    only = sys.argv[1:]
    for b in S.BOOKS:
        if only and b['slug'] not in only: continue
        O = S.outline(b)['book']
        shot(b['slug'], '<div class="r"><div class="t"><h1>%s</h1><h2>%s</h2><p>%s</p></div>%s</div>'
             % (S.esc(O['title']), S.esc(O['subtitle']), S.esc(S.AUTHOR['name']), img(b)))
    if not only or 'home' in only: shot('home', '<div class="r home"><div class="t"><h1>كتب إبراهيم المدني في تطوير الويب والذكاء الاصطناعي</h1></div><div class="g">%s</div></div>'
         % ''.join(img(b) for b in S.BOOKS))
