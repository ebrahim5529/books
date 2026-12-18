# -*- coding: utf-8 -*-
"""Tell the IndexNow search engines (Bing, Yandex, Seznam, Naver…) about every page in sitemap.xml. Run after a push.
The key is public by design: <key>.txt on the site proves the pages are ours.   usage: python3 submit_indexnow.py"""
import json, re, urllib.error, urllib.request
BASE, KEY = 'https://ebrahim5529.github.io/books/', '2c7c051514d68e9c371bdc3c37e41f72'
urls = re.findall(r'<loc>(.*?)</loc>', open('sitemap.xml', encoding='utf-8').read())
r = urllib.request.Request('https://api.indexnow.org/indexnow', method='POST', headers={'Content-Type': 'application/json; charset=utf-8'},
    data=json.dumps({'host': 'ebrahim5529.github.io', 'key': KEY, 'keyLocation': BASE + KEY + '.txt', 'urlList': urls}).encode())
try: print(urllib.request.urlopen(r, timeout=30).status, len(urls), 'pages')
except urllib.error.HTTPError as e: print(e.code, e.read().decode()[:300])
