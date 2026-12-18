# -*- coding: utf-8 -*-
"""Put a book's lessons on the website: one page per lesson (each «## n.m» section of the book's chapter files),
one page per chapter (its opening text and lesson list) and the book's introduction, with the redrawn figures,
coloured code (pandoc, tango) and previous/next links. The text is the book's own (written by ChatGPT, formatted
for the book); nothing is rewritten here.
usage: python3 build_lessons.py api [laravel-basics …]   (slugs as in build_site.py; run build_site.py after)"""
import html, json, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
PANDOC = '/opt/anaconda3/bin/pandoc'
esc = lambda s: html.escape(s, quote=True)
sys.path.insert(0, HERE)
import build_site as S   # BOOKS, page(), outline()

PLACEHOLDER = re.compile(r'لم يكتمل هذا الدرس|لم يُكتب هذا الدرس')

def highlight_css():
    """pandoc's tango colours for code, taken from a standalone render."""
    out = subprocess.run([PANDOC, '-s', '--syntax-highlighting=tango', '--metadata', 'title=x'],
                         input='```php\n$a = 1;\n```\n', capture_output=True, text=True).stdout
    css = re.search(r'<style>(.*?)</style>', out, re.S).group(1)
    keep = [l for l in css.split('\n') if 'code' in l.lower() or 'sourceCode' in l]
    return '\n'.join(re.findall(r'(?:pre > code\.sourceCode|code span\.\w+|div\.sourceCode|pre\.sourceCode)[^{]*\{[^}]*\}', css))

CACHE = {}
def md2html(md):
    if md not in CACHE:
        CACHE[md] = subprocess.run([PANDOC, '-f', 'markdown', '-t', 'html5', '--mathml', '--syntax-highlighting=tango', '--wrap=none'],
                                   input=md, capture_output=True, text=True, check=True).stdout
    return re.sub(r'<p><em>(?=الشكل \()', '<p class="cap"><em>', CACHE[md])

def split(t):
    """chapter text -> (title, intro markdown, [(number, title, markdown)])"""
    first, rest = t.split('\n', 1)
    parts = S.sections(rest)
    intro, lessons = parts[0], []
    for p in parts[1:]:
        head, body = (p.split('\n', 1) + [''])[:2]
        m = re.match(r'(\d+\.\d+)\s+(.*)', head.strip())
        if not m: intro += '\n## ' + p; continue   # e.g. «مراجع الفصل»
        lessons.append((m.group(1), m.group(2), body))
    return first.lstrip('# ').strip(), intro, lessons

def fix_images(md, slug):
    """Absolute figure paths -> files copied into the site (<slug>/img/)."""
    imgdir = os.path.join(HERE, slug, 'img'); os.makedirs(imgdir, exist_ok=True)
    def rep(m):
        src = m.group(2)
        if not os.path.isabs(src) or not os.path.exists(src): return m.group(0)
        name = os.path.basename(src)
        dst = os.path.join(imgdir, name)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            # figures are drawn at 3x; 1600 px wide is plenty on screen
            subprocess.run(['sips', '-Z', '1600', src, '--out', dst], capture_output=True)
        return '![%s](img/%s)' % (m.group(1), name)
    md = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)(\{[^}]*\})?', rep, md)
    return md

def describe(content):
    """Description of a page: the book's own opening sentences, as plain text."""
    ps = [html.unescape(re.sub(r'<[^>]+>', '', p)).strip() for p in re.findall(r'<p>(.*?)</p>', content, re.S)]
    return S.clip(' '.join(p for p in ps if len(p) > 25))

def name_images(content, title):
    """Give each figure without alt text the heading it stands under."""
    head = [title]
    def rep(m):
        if m.group(1): head[0] = html.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip(); return m.group(0)
        tag = m.group(0)
        return tag if re.search(r'alt="[^"]', tag) else tag.replace(' alt=""', '').replace('<img ', '<img alt="%s" loading="lazy" ' % esc(head[0]), 1)
    return re.sub(r'<h[1-6][^>]*>(.*?)</h[1-6]>|<img [^>]*>', rep, content, flags=re.S)

def lesson_page(b, O, title, crumbs, side, content, prev, nxt, fn, name, trail):
    nav = '<div class="pn">%s%s</div>' % (
        '<a class="prev" href="%s">→ %s</a>' % prev if prev else '<span></span>',
        '<a class="next" href="%s">%s ←</a>' % nxt if nxt else '<span></span>')
    body = ('<div class="wrap lesson-wrap"><aside class="side">%s</aside><article class="lesson">'
            '<div class="crumbs">%s</div>%s%s</article></div>' % (side, crumbs, content, nav))
    path, desc = b['slug'] + '/' + fn, describe(content)
    if len(desc) < 50: desc = S.clip('%s — كتاب %s: %s' % (name, O['book']['title'], O['book']['subtitle']))   # e.g. the glossary
    html_ = S.page(title, body, desc, path=path, image=b['slug'], kind='article', ld=[
        {'@type': 'TechArticle', 'headline': name, 'description': desc, 'inLanguage': 'ar', 'url': S.BASE + path,
         'image': S.BASE + 'assets/share-%s.jpg' % b['slug'], 'author': S.PERSON,
         'isPartOf': {'@type': 'Book', '@id': S.BASE + b['slug'] + '.html#book', 'name': O['book']['title']}},
        S.crumbs_ld(*trail)])
    # lesson pages live one folder down: fix the shared links
    html_ = html_.replace('href="assets/', 'href="../assets/').replace('href="index.html', 'href="../index.html')
    return html_

def build(slug):
    b = next(x for x in S.BOOKS if x['slug'] == slug)
    O = S.outline(b)
    src = os.path.join(ROOT, b['folder'], 'src')
    out = os.path.join(HERE, slug); os.makedirs(out, exist_ok=True)
    pages = []   # (file, title, chapter n or 0, html content, lesson number or '')
    # the book's introduction (up to the notice and the author's page, which the site shows elsewhere)
    f0 = os.path.join(src, 'ch00_part1.md')
    if os.path.exists(f0):
        t = open(f0, encoding='utf-8').read()
        t = re.split(r'^# (?:تنويه|نبذة عن المؤلف)', t, flags=re.M)[0]
        title = t.split('\n', 1)[0].lstrip('# ').strip()
        pages.append(('intro.html', title, 0, '<h1>%s</h1>' % esc(title) + md2html(fix_images(t.split('\n', 1)[1], slug)), ''))
    # convert the lessons four at a time (pandoc is the slow part); the loop below then reads them from CACHE
    texts = [open(f, encoding='utf-8').read() for f in (os.path.join(src, 'ch%02d_part1.md' % int(n)) for n in O['chapters']) if os.path.exists(f)]
    with ThreadPoolExecutor(4) as ex: list(ex.map(md2html, [fix_images(md, slug) for t in texts for _, _, md in split(t)[2]]))
    chapters = {}
    for n, c in O['chapters'].items():
        n = int(n)
        f = os.path.join(src, 'ch%02d_part1.md' % n)
        if not os.path.exists(f): continue
        ctitle, intro, lessons = split(open(f, encoding='utf-8').read())
        chapters[n] = (c, lessons)
        lis = ''.join('<li%s><a href="l-%s.html"><span>%s</span>%s</a></li>' % (
            ' class="todo"' if PLACEHOLDER.search(md) else '', k.replace('.', '-'), k, esc(lt)) for k, lt, md in lessons)
        opening, _, refs = intro.partition('\n## مراجع الفصل'); refs = refs and '## مراجع الفصل' + refs   # references go last
        pages.append(('ch-%d.html' % n, '%s: %s' % (c['word'], c['title']), n,
                      '<h1>%s: %s</h1><p class="en">%s</p>%s<h2>دروس الفصل</h2><ol class="lessons">%s</ol>%s'
                      % (esc(c['word']), esc(c['title']), esc(c['en']), md2html(fix_images(opening, slug)), lis, md2html(refs) if refs else ''), ''))
        for k, lt, md in lessons:
            if PLACEHOLDER.search(md):
                body = '<h1><span class="num">%s</span> %s</h1><div class="box"><h3>قيد الكتابة</h3>لم يكتمل هذا الدرس بعد.</div>' % (k, esc(lt))
            else:
                body = '<h1><span class="num">%s</span> %s</h1>%s' % (k, esc(lt), md2html(fix_images(md, slug)))
            pages.append(('l-%s.html' % k.replace('.', '-'), '%s %s' % (k, lt), n, body, k))
    f9 = os.path.join(src, 'ch99_part1.md')      # the glossary
    if os.path.exists(f9):
        title, t = open(f9, encoding='utf-8').read().strip().split('\n', 1)
        pages.append(('glossary.html', title.lstrip('# '), 0, '<h1>%s</h1>' % esc(title.lstrip('# ')) + md2html(t), ''))
    # sidebar per chapter
    def side(n):
        if n == 0 or n not in chapters:
            return '<div class="sbook"><a href="../%s.html">%s</a></div><ol>%s</ol>' % (
                slug, esc(O['book']['subtitle']), ''.join('<li><a href="ch-%d.html">%s</a></li>' % (m, esc(chapters[m][0]['title'])) for m in chapters))
        c, lessons = chapters[n]
        return ('<div class="sbook"><a href="../%s.html">%s</a></div><div class="sch"><a href="ch-%d.html">%s: %s</a></div><ol>%s</ol>'
                % (slug, esc(O['book']['title'] if slug != 'api' else O['book']['title']), n, esc(c['word']), esc(c['title']),
                   ''.join('<li data-k="%s"><a href="l-%s.html"><span>%s</span>%s</a></li>' % (k, k.replace('.', '-'), k, esc(lt)) for k, lt, _ in lessons)))
    for i, (fn, title, n, content, k) in enumerate(pages):
        prev = (pages[i - 1][0], esc(pages[i - 1][1])) if i else None
        nxt = (pages[i + 1][0], esc(pages[i + 1][1])) if i + 1 < len(pages) else None
        crumbs = '<a href="../%s.html">%s</a>' % (slug, esc(O['book']['title']))
        if n: crumbs += ' / <a href="ch-%d.html">%s</a>' % (n, esc(chapters[n][0]['word']))
        trail = [('كتب إبراهيم المدني', ''), (O['book']['title'], slug + '.html')]
        if n: trail.append((chapters[n][0]['word'] + ': ' + chapters[n][0]['title'], '%s/ch-%d.html' % (slug, n)))
        if k or not n: trail.append((title, slug + '/' + fn))
        sd = side(n)
        if k: sd = sd.replace('<li data-k="%s">' % k, '<li class="cur">')
        open(os.path.join(out, fn), 'w', encoding='utf-8').write(
            lesson_page(b, O, '%s — %s' % (title, O['book']['title']), crumbs, sd, name_images(content, title), prev, nxt, fn, title, trail))
    print(slug, len(pages), 'pages,', sum(1 for p in pages if p[4]), 'lessons,', len(os.listdir(os.path.join(out, 'img'))), 'images')

LESSON_CSS = """
/* lesson pages */
.lesson-wrap{display:grid;grid-template-columns:290px 1fr;gap:34px;padding-top:30px;align-items:start}
.side{position:sticky;top:14px;max-height:calc(100vh - 28px);overflow:auto;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 12px;font-size:14.5px}
.side ol{list-style:none;margin:6px 0 0;padding:0}.side li a{display:block;padding:5px 8px;border-radius:8px;color:#cfd2d9;line-height:1.6}
.side li a:hover{background:#23262d;text-decoration:none}.side li.cur a{background:#2a1715;color:#fff;border-inline-start:3px solid var(--red)}
.side li span{color:var(--red2);font-family:ui-monospace,Menlo,monospace;font-size:12.5px;margin-left:6px}
.sbook a{color:var(--mu);font-size:13px}.sch a{display:block;color:#fff;font-weight:700;margin:6px 0 4px;line-height:1.6}
.lesson{min-width:0}.crumbs{color:var(--mu);font-size:14px;margin-bottom:8px}.crumbs a{color:var(--mu)}
.lesson h1{font-size:clamp(24px,3vw,32px);line-height:1.5;margin:4px 0 18px}.lesson h1 .num{color:var(--red);font-family:ui-monospace,Menlo,monospace}
.lesson h2{font-size:23px;margin:34px 0 10px;color:#fff}.lesson h3{font-size:19px;margin:28px 0 8px;color:var(--red2)}.lesson h4{font-size:17px;margin:22px 0 6px}
.lesson p,.lesson li{color:#dcdee3}.lesson .en{color:var(--mu);direction:ltr;text-align:right}
.lesson img{max-width:100%;height:auto;background:#fff;border-radius:10px;padding:10px;display:block;margin:16px auto}
.lesson code{direction:ltr;unicode-bidi:isolate;background:#23262d;border-radius:5px;padding:1px 6px;font-size:.88em;font-family:ui-monospace,Menlo,Consolas,monospace}
.lesson div.sourceCode,.lesson pre{direction:ltr;text-align:left;background:#f6f8fa;border:1px solid #d0d7de;border-radius:10px;overflow:auto;margin:14px 0}
.lesson pre{padding:14px 16px;font-size:14px;line-height:1.6}.lesson pre code{background:none;padding:0;color:#1f2328;font-size:14px}
.lesson div.sourceCode pre{border:0;margin:0}
.lesson table{border-collapse:collapse;width:100%;margin:16px 0;font-size:15.5px;display:block;overflow:auto}
.lesson th{background:#2b2f36;color:#fff}.lesson th,.lesson td{border:1px solid var(--line);padding:8px 10px;text-align:right;vertical-align:top}
.lesson blockquote{border-inline-start:3px solid var(--red);margin:14px 0;padding:4px 16px;background:#1f1416;border-radius:6px}
.lesson math{font-size:1.12em}.lesson math[display=block]{direction:ltr;margin:14px 0;overflow-x:auto;overflow-y:hidden}
.lesson .cap{text-align:center;color:var(--mu);font-size:15px}.lesson .cap em{font-style:normal}
.lesson [data-custom-style="Reference Small"] p{direction:ltr;text-align:left;font-size:14.5px;line-height:1.7;margin:8px 0;overflow-wrap:anywhere}
.lessons{list-style:none;padding:0}.lessons li a{display:block;padding:8px 12px;border:1px solid var(--line);border-radius:10px;margin:6px 0;background:var(--card);color:#e9eaee}
.lessons li span,.side li span{direction:ltr;unicode-bidi:isolate}.lessons li span{color:var(--red2);font-family:ui-monospace,Menlo,monospace;margin-left:10px}
.lessons li.todo a,.side li.todo a{opacity:.55}
.pn{display:flex;justify-content:space-between;gap:14px;margin:40px 0 10px;border-top:1px solid var(--line);padding-top:18px}
.pn a{background:var(--card);border:1px solid var(--line);padding:10px 16px;border-radius:10px;max-width:48%;color:#fff}.pn a:hover{border-color:var(--red);text-decoration:none}
@media(max-width:900px){.lesson-wrap{grid-template-columns:1fr}.side{position:static;max-height:none}}
"""

if __name__ == '__main__':
    css_path = os.path.join(HERE, 'assets', 'lessons.css')
    open(css_path, 'w', encoding='utf-8').write(LESSON_CSS.strip() + '\n/* code colours: pandoc tango */\n' + highlight_css() + '\n')
    for slug in sys.argv[1:]:
        build(slug)
