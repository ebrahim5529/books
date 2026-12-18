# -*- coding: utf-8 -*-
"""Check every page in sitemap.xml: title, description, canonical, share picture, JSON-LD, one h1, alt texts, links.
usage: python3 check_seo.py"""
import collections, json, os, re, html
import build_site as S
urls = re.findall(r'<loc>(.*?)</loc>', open('sitemap.xml', encoding='utf-8').read())
bad, T, D = [], collections.Counter(), collections.Counter()
for u in urls:
    f = u[len(S.BASE):] or 'index.html'; s = open(f, encoding='utf-8').read()
    g = lambda r: (re.findall(r, s) or [''])[0]
    t, d = g(r'<title>(.*?)</title>'), g(r'<meta name="description" content="(.*?)"')
    T[t] += 1; D[d] += 1
    if not t: bad.append((f, 'no title'))
    if len(html.unescape(d)) < 50: bad.append((f, 'short description', d))
    if g(r'rel="canonical" href="(.*?)"') != u: bad.append((f, 'canonical'))
    p = g(r'property="og:image" content="(.*?)"')
    if not p or not os.path.exists(p[len(S.BASE):]): bad.append((f, 'share picture'))
    try: assert json.loads(g(r'<script type="application/ld\+json">(.*?)</script>'))['@graph']
    except Exception as e: bad.append((f, 'json-ld', str(e)))
    if len(re.findall(r'<h1[ >]', s)) != 1: bad.append((f, 'h1 count', len(re.findall(r'<h1[ >]', s))))
    for i in re.findall(r'<img [^>]*>', s):
        if not re.search(r'alt="[^"]', i): bad.append((f, 'no alt', i))
    for a in re.findall(r'(?:href|src)="([^"#]+)', s):
        if not re.match(r'\w+:|//', a) and not os.path.exists(os.path.join(os.path.dirname(f), a)): bad.append((f, 'broken', a))
for c, n in ((T, 'title'), (D, 'description')):
    bad += [('duplicate ' + n, k, v) for k, v in c.items() if v > 1]
print(len(urls), 'pages,', len(bad), 'problems'); [print(*b) for b in bad[:40]]
