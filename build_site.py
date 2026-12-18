# -*- coding: utf-8 -*-
"""Build the static website of the author's books (GitHub Pages): index.html with every book, and one page per
book with its description and full table of contents, read from each book's covers_src/outline.json.
No PDF is published (the author's choice, 18 Dec 2026): covers, descriptions and contents only.
usage: python3 build_site.py   (then the folder itself is the site; assets/ holds the covers and the photo)"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
esc = lambda s: html.escape(s, quote=True)

AUTHOR = {
    'name': 'إبراهيم حمزة إبراهيم المدني',
    'bio': ['متخصص في تقنية المعلومات، ومهتم بالذكاء الاصطناعي وهندسة البرمجيات وتحليل الأنظمة وتطوير الحلول التقنية.',
            'حاصل على درجة البكالوريوس في نظم المعلومات، ودرجة الماجستير في تقنية المعلومات، وطالب دكتوراه في مجال الذكاء الاصطناعي.',
            'يعمل في المجال الأكاديمي والتدريس الجامعي، ويسهم في تقديم المعرفة التقنية وتدريب الطلاب على تطوير البرمجيات باستخدام التقنيات والأدوات الحديثة.'],
    'email': 'Ebrahim5529@gmail.com',
    'github': 'https://github.com/ebrahim5529',
    'whatsapp': '+249 11 853 4207',
    'noor': 'https://www.noor-book.com/u/Ebrahim-Hamza/books',
}

BASE = 'https://ebrahim5529.github.io/books/'   # public address: canonical links, share pictures, sitemap
PERSON = {'@type': 'Person', 'name': AUTHOR['name'], 'url': BASE, 'image': BASE + 'assets/author.jpg',
          'sameAs': [AUTHOR['github'], AUTHOR['noor']]}

def clip(t, n=160):
    """Shorten to n characters at a word boundary (descriptions for search results and share cards)."""
    t = re.sub(r'\s+', ' ', t).strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip('،,؛:. ') + '…'

def book_ld(b, O):
    d = {'@type': 'Book', '@id': BASE + b['slug'] + '.html#book', 'name': O['book']['title'] + ' — ' + O['book']['subtitle'],
         'alternateName': O['book']['en'], 'author': PERSON, 'inLanguage': 'ar', 'url': BASE + b['slug'] + '.html',
         'image': BASE + 'assets/' + b['cover'], 'description': b['desc'][0]}
    if b['pages']: d['numberOfPages'] = b['pages']
    return d

def crumbs_ld(*items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(items)]}

SERIES = 'سلسلة تطوير تطبيقات الويب باستخدام Laravel وVue.js'
BOOKS = [
    dict(slug='laravel-basics', folder='laravel', cover='cover-laravel.jpg', level='الكتاب الأول في السلسلة', series=True,
         status='مكتمل', pages=836,
         desc=['هذا الكتاب هو الخطوة الأولى في سلسلة عربية متكاملة لتعلم تطوير تطبيقات الويب الحديثة. يبدأ مع القارئ من الصفر: كيف تعمل تطبيقات الويب، وكيف يتواصل العميل مع الخادم عبر HTTP، ثم يبني أساساً برمجياً متيناً بلغة PHP والبرمجة كائنية التوجه، ويعرّفه بقواعد البيانات ولغة SQL، وبأساسيات الواجهات الأمامية HTML وCSS وJavaScript.',
               'بعد هذا التأسيس ينتقل إلى إطار العمل Laravel 13: تثبيته وتجهيز بيئة العمل، والتوجيه والمتحكمات، وبنية MVC، وبناء الصفحات بقوالب Blade.'],
         audience='المبتدئون في البرمجة، وطلاب الحاسوب وتقنية المعلومات، وكل من يريد دخول مجال تطوير الويب على أساس صحيح.'),
    dict(slug='laravel-intermediate', folder='laravel-intermediate', cover='cover-laravel-intermediate.jpg', level='الكتاب الثاني في السلسلة', series=True,
         status='مكتمل', pages=712,
         desc=['يكمل هذا الكتاب ما بدأه كتاب «الأساسيات»، وينقل القارئ من كتابة الصفحات البسيطة إلى بناء تطبيقات متكاملة. في جزئه الأول يتعمق في Laravel: التعامل مع قواعد البيانات عبر Eloquent ORM والترحيلات والعلاقات، والتحقق من البيانات ومعالجة الأخطاء، والخدمات المتقدمة مثل الطوابير والأحداث والتخزين المؤقت.',
               'وفي جزئه الثاني يتعلم القارئ Vue.js لبناء واجهات تفاعلية حديثة: أساسيات Vue، والبرمجة التفاعلية بـ Composition API، والمكونات المتقدمة وإدارة الحالة باستخدام Pinia وVue Router.'],
         audience='من أنهى كتاب «الأساسيات» أو يعرف أساسيات PHP وLaravel، ويريد بناء تطبيقات ويب كاملة تجمع بين الخادم والواجهة.'),
    dict(slug='laravel-advanced', folder='laravel-advanced', cover='cover-laravel-advanced.jpg', level='الكتاب الثالث في السلسلة', series=True,
         status='قيد الكتابة', pages=None,
         desc=['الكتاب الثالث في السلسلة، ويأخذ القارئ إلى بناء الأنظمة الاحترافية: Inertia.js لربط Laravel بـ Vue في تطبيق واحد، وTypeScript وTailwind CSS ومكتبة shadcn-vue للواجهات الاحترافية، وLaravel Vue Starter Kit مع المصادقة وإدارة الحسابات والصلاحيات.',
               'ويختم بالاختبار وضمان الجودة، والأمان وتحسين الأداء، ونشر التطبيقات، ثم مشروع تطبيقي متكامل يجمع ما تعلّمه القارئ في الكتب الثلاثة.'],
         audience='من أنهى المستوى المتوسط ويريد بناء أنظمة إدارية وتطبيقات احترافية جاهزة للنشر.'),
    dict(slug='api', folder='api', cover='cover-api.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=543,
         desc=['كتاب عملي لتعلم بناء واجهات برمجة التطبيقات (API) من الصفر باستخدام Laravel 13 وقاعدة بيانات MySQL. يشرح مفهوم API ومعمارية REST وبروتوكول HTTP وتنسيق JSON، ثم يجهّز بيئة Laravel ويبني عليها قاعدة البيانات والمسارات والمتحكمات وعمليات CRUD.',
               'ويتناول التحقق من البيانات، والمصادقة باستخدام Laravel Sanctum، واختبار الواجهات باستخدام Postman، ثم يختم بمشروع تطبيقي متكامل لبناء RESTful API.'],
         audience='من يعرف أساسيات PHP ويريد تعلم بناء واجهات API حديثة لتطبيقات الويب والجوال.'),
    # the two paragraphs and the audience are sentences of the book's own introduction
    dict(slug='pytorch', folder='pytorch', cover='cover-pytorch.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=None,
         desc=['ينطلق هذا الكتاب من فكرة أساسية تتمثل في أن تعلم مكتبة PyTorch لا ينبغي أن يقتصر على معرفة الأوامر والدوال البرمجية، بل يجب أن يرتبط بفهم المفاهيم التي تقوم عليها عمليات بناء النماذج وتدريبها. ولذلك يجمع الكتاب بين الشرح النظري والتطبيق العملي، مع تقديم أمثلة برمجية متدرجة تساعد القارئ على فهم كل مفهوم وتطبيقه باستخدام Python وPyTorch.',
               'وقد جرى تنظيم محتوى الكتاب في أربعة أجزاء رئيسية، تبدأ بالتعريف بمكتبة PyTorch وإعداد بيئة العمل والتعرف على البيانات متعددة الأبعاد (Tensors)، ثم تنتقل إلى الأسس البرمجية اللازمة للتعامل مع البيانات والاشتقاق التلقائي وبناء الشبكات العصبية. بعد ذلك تتناول تدريب النماذج وتحسينها وتقييم أدائها، وصولاً إلى بناء شبكات عصبية متقدمة وتنفيذ تطبيقات ومشروعات عملية.'],
         audience='المتعلمون الذين يرغبون في دخول مجال التعلم العميق باستخدام PyTorch، وطلاب الجامعات والباحثون والمطورون الذين يحتاجون إلى أساس برمجي منظم.',
         note='هذا الكتاب عمل مستقل، وهو غير تابع لمؤسسة PyTorch ولا ترعاه. This book is not affiliated with or otherwise sponsored by PyTorch Foundation.'),
]

def sections(t):
    """Split chapter text at its «## » headings, ignoring lines inside code blocks (a README example has some)."""
    parts, inc = [[]], False
    for l in t.split('\n'):
        if l.startswith('```'): inc = not inc
        if l.startswith('## ') and not inc: parts.append([l[3:]])
        else: parts[-1].append(l)
    return ['\n'.join(x) for x in parts]

def outline(b):
    O = json.load(open(os.path.join(ROOT, b['folder'], 'covers_src', 'outline.json'), encoding='utf-8'))
    return O

def lessons_done(b, n):
    """Lessons of chapter n that are written (no «لم يكتمل/لم يُكتب» placeholder)."""
    f = os.path.join(ROOT, b['folder'], 'src', 'ch%02d_part1.md' % n)
    if not os.path.exists(f): return 0
    secs = sections(open(f, encoding='utf-8').read())[1:]
    return sum(1 for s in secs if not s.startswith('مراجع') and not re.search(r'لم يكتمل هذا الدرس|لم يُكتب هذا الدرس', s))

CSS = """
:root{--bg:#0f1115;--bg2:#16181d;--card:#1b1e24;--line:#2a2d35;--tx:#e9eaee;--mu:#9ca0ab;--red:#ff2d20;--red2:#ff6b5e}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--tx);font-family:'IBM Plex Sans Arabic',system-ui,sans-serif;line-height:1.9;font-size:17px}
a{color:var(--red2);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1140px;margin:0 auto;padding:0 22px}
header.top{border-top:4px solid var(--red);background:linear-gradient(180deg,#1c1f26,#0f1115);padding:18px 0}
header.top .wrap{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
.brand{font-weight:700;font-size:20px;color:#fff}.brand span{color:var(--red)}
nav a{color:var(--mu);margin-inline-start:20px;font-size:15px}nav a:hover{color:#fff;text-decoration:none}
.hero{padding:70px 0 50px;text-align:center;background:radial-gradient(ellipse at top,#2a1715 0,transparent 60%)}
.hero h1{font-size:clamp(30px,5vw,48px);margin:0 0 10px;line-height:1.35}.hero h1 b{color:var(--red)}
.hero p{color:var(--mu);max-width:760px;margin:0 auto;font-size:18px}
.sec{padding:40px 0}.sec h2{font-size:28px;margin:0 0 8px}.sec h2:before{content:'';display:inline-block;width:34px;height:3px;background:var(--red);vertical-align:middle;margin-inline-end:12px}
.sec .lead{color:var(--mu);margin:0 0 28px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:26px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column;transition:transform .2s,border-color .2s}
.card:hover{transform:translateY(-4px);border-color:#5a2a27}
.card img{width:100%;aspect-ratio:1/1.414;object-fit:cover;display:block;background:#111}
.card .body{padding:16px 18px 20px;display:flex;flex-direction:column;gap:6px;flex:1}
.card h3{margin:0;font-size:18px;line-height:1.5}.card .sub{color:var(--mu);font-size:14.5px;line-height:1.7}
.tag{display:inline-block;font-size:12.5px;padding:2px 10px;border-radius:99px;border:1px solid var(--line);color:var(--mu);margin-inline-end:6px}
.tag.ok{border-color:#1f5f3f;color:#6fd39b}.tag.wip{border-color:#6b4a14;color:#f0b44c}.tag.lv{border-color:#5a2a27;color:var(--red2)}
.btn{display:inline-block;background:var(--red);color:#fff;padding:9px 20px;border-radius:10px;font-weight:700}.btn:hover{text-decoration:none;background:#e0241a}
.chlink{margin:0;padding:2px 22px 0}
details li a{color:#e9eaee}
.card .more{margin-top:auto;padding-top:10px;font-weight:600}
.book{display:grid;grid-template-columns:330px 1fr;gap:40px;padding:50px 0;align-items:start}
.book img{width:100%;border-radius:14px;border:1px solid var(--line);box-shadow:0 20px 50px #0008;position:sticky;top:20px}
.book h1{font-size:clamp(26px,3.6vw,38px);margin:6px 0;line-height:1.4}.book .sub{color:var(--red2);font-size:19px;margin:0 0 6px}
.book .en{color:var(--mu);direction:ltr;text-align:right;font-size:14.5px;margin:0 0 18px}
.facts{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}.fact{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px 16px;min-width:110px}
.fact b{display:block;font-size:22px;color:#fff}.fact span{color:var(--mu);font-size:13.5px}
.box{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 22px;margin:18px 0}
.box h3{margin:0 0 6px;color:var(--red2);font-size:17px}
.toc h2{margin-top:34px}.part{color:var(--red2);font-weight:700;margin:26px 0 10px;font-size:18px}
details{background:var(--card);border:1px solid var(--line);border-radius:12px;margin:10px 0;overflow:hidden}
summary{cursor:pointer;padding:13px 18px;font-weight:600;list-style:none;display:flex;justify-content:space-between;gap:10px}
summary::-webkit-details-marker{display:none}summary:after{content:'+';color:var(--red);font-size:20px;line-height:1}details[open] summary:after{content:'−'}
summary small{color:var(--mu);font-weight:400}
details ol{margin:0;padding:4px 22px 16px 22px;list-style:none;columns:2;column-gap:30px}
details li{padding:3px 0;break-inside:avoid;font-size:15.5px}details li span{color:var(--red2);font-family:ui-monospace,Menlo,monospace;font-size:13.5px;margin-inline-end:8px}
details li.todo{color:#7d818c}
.author{display:grid;grid-template-columns:200px 1fr;gap:30px;align-items:center;background:var(--card);border:1px solid #5a2a27;border-radius:18px;padding:28px}
.author img{width:200px;height:200px;object-fit:cover;border-radius:12px;border:2px solid var(--red)}
.author h3{margin:0 0 6px;font-size:24px}.author p{margin:6px 0;color:#d5d7dd}
.contact{display:flex;gap:12px;flex-wrap:wrap;margin-top:12px}.contact a{background:#22252c;border:1px solid var(--line);padding:6px 14px;border-radius:99px;color:#fff;direction:ltr;font-size:14.5px}
footer{border-top:1px solid var(--line);margin-top:40px;padding:24px 0;color:var(--mu);font-size:14px;text-align:center}
/* light mode (button in the header; the choice is kept in localStorage) */
html[data-theme=light]{--bg:#f6f7f9;--bg2:#fff;--card:#fff;--line:#e2e4e9;--tx:#1d2027;--mu:#5b616e;--red:#e0241a;--red2:#c8281e}
html[data-theme=light] header.top{background:linear-gradient(180deg,#fff,#f6f7f9);border-bottom:1px solid var(--line)}
html[data-theme=light] .brand,html[data-theme=light] .fact b,html[data-theme=light] .pn a,html[data-theme=light] .sch a{color:#1d2027}
html[data-theme=light] nav a:hover{color:#1d2027}
html[data-theme=light] .hero{background:radial-gradient(ellipse at top,#fde7e5 0,transparent 60%)}
html[data-theme=light] .card:hover{border-color:#f0b4ae}
html[data-theme=light] .author{border-color:#f0b4ae}html[data-theme=light] .author p{color:#353a44}
html[data-theme=light] .contact a{background:#f1f2f5;color:#1d2027}
html[data-theme=light] details li a,html[data-theme=light] .lessons li a{color:#1d2027}
html[data-theme=light] .lesson p,html[data-theme=light] .lesson li{color:#2a2e37}html[data-theme=light] .lesson h2{color:#1d2027}
html[data-theme=light] .side li a{color:#353a44}html[data-theme=light] .side li a:hover{background:#f1f2f5}
html[data-theme=light] .side li.cur a{background:#fde7e5;color:#1d2027}
html[data-theme=light] .lesson code{background:#eef0f3}html[data-theme=light] .lesson pre code{background:none}
html[data-theme=light] .lesson img{border:1px solid var(--line)}
html[data-theme=light] .lesson blockquote{background:#fdf1f0}
html[data-theme=light] .book img{box-shadow:0 14px 36px #0002}
.theme{background:none;border:1px solid var(--line);color:var(--mu);border-radius:99px;padding:3px 12px;margin-inline-start:20px;cursor:pointer;font:inherit;font-size:14px}
.theme:hover{color:var(--red2);border-color:var(--red2)}
@media(max-width:820px){.book{grid-template-columns:1fr}.book img{position:static;max-width:340px;margin:0 auto}details ol{columns:1}.author{grid-template-columns:1fr;text-align:center}.author img{margin:0 auto}.contact{justify-content:center}}
"""

def page(title, body, desc='', path='', image='home', kind='website', ld=()):
    """path: address of the page under BASE; image: assets/share-<image>.jpg (build_share.py); ld: schema.org items."""
    url, pic = BASE + path, BASE + 'assets/share-%s.jpg' % image
    meta = ('<link rel="canonical" href="%s"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="author" content="%s">'
            % (url, esc(AUTHOR['name'])))
    for k, v in [('og:type', kind), ('og:site_name', 'كتب إبراهيم المدني'), ('og:locale', 'ar_AR'), ('og:title', title), ('og:description', desc),
                 ('og:url', url), ('og:image', pic), ('og:image:secure_url', pic), ('og:image:type', 'image/jpeg'),
                 ('og:image:width', '1200'), ('og:image:height', '630'), ('og:image:alt', title)]:
        meta += '<meta property="%s" content="%s">' % (k, esc(v))
    for k, v in [('card', 'summary_large_image'), ('title', title), ('description', desc), ('image', pic)]:
        meta += '<meta name="twitter:%s" content="%s">' % (k, esc(v))
    if ld:
        meta += '<script type="application/ld+json">%s</script>' % json.dumps(
            {'@context': 'https://schema.org', '@graph': list(ld)}, ensure_ascii=False).replace('</', '<\\/')
    return ('<!doctype html>\n<html lang="ar" dir="rtl"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s">%s'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">'
            '<script>(function(){try{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}catch(e){}})();'
            'function toggleTheme(){var d=document.documentElement,t=d.dataset.theme==="light"?"dark":"light";d.dataset.theme=t;try{localStorage.setItem("theme",t)}catch(e){}}</script>'
            '<link rel="stylesheet" href="assets/style.css"><link rel="stylesheet" href="assets/lessons.css"><link rel="icon" href="assets/cover-laravel.jpg"></head><body>'
            '<header class="top"><div class="wrap"><a class="brand" href="index.html">كتب <span>إبراهيم المدني</span></a>'
            '<nav><a href="index.html#series">السلسلة</a><a href="index.html#api">كتاب API</a><a href="index.html#pytorch">كتاب PyTorch</a><a href="index.html#author">المؤلف</a><a href="%s" target="_blank" rel="noopener">مكتبة نور</a><button class="theme" onclick="toggleTheme()" title="الوضع الفاتح / الداكن">◐ الوضع</button></nav></div></header>'
            '%s<footer><div class="wrap">© 2026 %s · <a href="mailto:%s">%s</a></div></footer></body></html>\n'
            % (esc(title), esc(desc), meta, AUTHOR['noor'], body, esc(AUTHOR['name']), AUTHOR['email'], AUTHOR['email']))

def card(b, O):
    st = 'ok' if b['status'] == 'مكتمل' else 'wip'
    return ('<a class="card" href="%s.html"><img src="assets/%s" alt="غلاف %s" loading="lazy"><div class="body">'
            '<div><span class="tag lv">%s</span><span class="tag %s">%s</span></div>'
            '<h3>%s</h3><div class="sub">%s</div><span class="more">التفاصيل والفهرس ←</span></div></a>'
            % (b['slug'], b['cover'], esc(O['book']['title']), b['level'], st, b['status'], esc(O['book']['title']), esc(O['book']['subtitle'])))

def author_block():
    return ('<section class="sec" id="author"><div class="wrap"><h2>عن المؤلف</h2><p class="lead">&nbsp;</p><div class="author">'
            '<img src="assets/author.jpg" alt="%s"><div><h3>%s</h3>%s<div class="contact"><a href="mailto:%s">✉ %s</a>'
            '<a href="https://wa.me/%s" target="_blank" rel="noopener">واتساب %s</a>'
            '<a href="%s" target="_blank" rel="noopener">GitHub</a><a href="%s" target="_blank" rel="noopener">📚 كتبي في مكتبة نور</a></div></div></div></div></section>'
            % (esc(AUTHOR['name']), esc(AUTHOR['name']), ''.join('<p>%s</p>' % esc(p) for p in AUTHOR['bio']),
               AUTHOR['email'], AUTHOR['email'], re.sub(r'\D', '', AUTHOR['whatsapp']), AUTHOR['whatsapp'], AUTHOR['github'], AUTHOR['noor']))

def book_page(b, O):
    nl = sum(len(c['items']) for c in O['chapters'].values())
    done = sum(lessons_done(b, int(n)) for n in O['chapters'])
    facts = [('%d' % len(O['parts']), 'أجزاء'), ('%d' % len(O['chapters']), 'فصلاً'), ('%d' % nl, 'درساً')]
    if b['pages']: facts.append(('%d' % b['pages'], 'صفحة'))
    if b['status'] != 'مكتمل': facts.append(('%d / %d' % (done, nl), 'دروس مكتوبة'))
    toc, last_part = [], None
    for n, c in O['chapters'].items():
        if c['part'][0] != last_part:
            last_part = c['part'][0]; toc.append('<div class="part">%s</div>' % esc(last_part))
        dn = lessons_done(b, int(n)) if b['status'] != 'مكتمل' else len(c['items'])
        online = os.path.exists(os.path.join(HERE, b['slug'], 'ch-%s.html' % n))
        link = (lambda k, t: '<a href="%s/l-%s.html">%s</a>' % (b['slug'], k.replace('.', '-'), esc(t))) if online else (lambda k, t: esc(t))
        lis = ''.join('<li%s><span>%s</span>%s</li>' % ('' if b['status'] == 'مكتمل' or i < dn else ' class="todo"', k, link(k, t))
                      for i, (k, t, _) in enumerate(c['items']))
        toc.append('<details><summary>%s: %s <small>%d درساً</small></summary>%s<ol>%s</ol></details>'
                   % (esc(c['word']), esc(c['title']), len(c['items']),
                      '<p class="chlink"><a href="%s/ch-%s.html">افتح الفصل ←</a></p>' % (b['slug'], n) if online else '', lis))
    body = ('<div class="wrap"><div class="book"><img src="assets/%s" alt="غلاف كتاب %s"><div>'
            '<span class="tag lv">%s</span><span class="tag %s">%s</span>'
            '<h1>%s</h1><p class="sub">%s</p><p class="en">%s — %s</p>%s'
            '%s<div class="facts">%s</div>'
            '<div class="box"><h3>لمن هذا الكتاب؟</h3>%s</div>%s'
            '<div class="toc"><h2>محتويات الكتاب</h2>%s</div></div></div></div>%s'
            % (b['cover'], esc(O['book']['title'] + ' — ' + O['book']['subtitle']), b['level'], 'ok' if b['status'] == 'مكتمل' else 'wip', b['status'],
               esc(O['book']['title']), esc(O['book']['subtitle']), esc(O['book']['en']), esc(O['book']['en_sub']),
               ''.join('<p>%s</p>' % esc(p) for p in b['desc']),
               ('<p><a class="btn" href="%s/%s">اقرأ الكتاب على الموقع ←</a></p>' % (b['slug'], 'intro.html' if os.path.exists(os.path.join(HERE, b['slug'], 'intro.html')) else 'ch-1.html'))
               if os.path.exists(os.path.join(HERE, b['slug'], 'ch-1.html')) else '',
               ''.join('<div class="fact"><b>%s</b><span>%s</span></div>' % f for f in facts),
               esc(b['audience']), '<div class="box"><h3>تنويه</h3>%s</div>' % esc(b['note']) if b.get('note') else '', ''.join(toc), author_block()))
    return page('%s — %s' % (O['book']['title'], O['book']['subtitle']), body, clip(b['desc'][0]),
                path=b['slug'] + '.html', image=b['slug'], kind='book',
                ld=[book_ld(b, O), crumbs_ld(('كتب إبراهيم المدني', ''), (O['book']['title'], b['slug'] + '.html'))])

def sitemap():
    """sitemap.xml with every page that is on the site, by its canonical address."""
    urls = [''] + [b['slug'] + '.html' for b in BOOKS]
    for b in BOOKS:
        d = os.path.join(HERE, b['slug'])
        if os.path.isdir(d):
            key = lambda f: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', f)]
            urls += [b['slug'] + '/' + f for f in sorted((f for f in os.listdir(d) if f.endswith('.html')), key=key)]
    open(os.path.join(HERE, 'sitemap.xml'), 'w', encoding='utf-8').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n'
        % ''.join('<url><loc>%s</loc></url>\n' % (BASE + u) for u in urls))
    print('sitemap:', len(urls), 'pages')

def main():
    os.makedirs(os.path.join(HERE, 'assets'), exist_ok=True)
    open(os.path.join(HERE, 'assets', 'style.css'), 'w', encoding='utf-8').write(CSS.strip() + '\n')
    outs = {b['slug']: outline(b) for b in BOOKS}
    for b in BOOKS:
        open(os.path.join(HERE, b['slug'] + '.html'), 'w', encoding='utf-8').write(book_page(b, outs[b['slug']]))
    home = ('<section class="hero"><div class="wrap"><h1>كتب عربية في <b>تطوير الويب والتعلم العميق</b></h1>'
            '<p>سلسلة متدرجة من الأساسيات إلى الأنظمة الاحترافية باستخدام Laravel وVue.js، وكتاب لبناء واجهات API، وكتاب للتعلم العميق باستخدام PyTorch — بلغة عربية واضحة وأمثلة عملية ورسوم توضيحية.</p></div></section>'
            '<section class="sec" id="series"><div class="wrap"><h2>%s</h2><p class="lead">ثلاثة كتب متتابعة: ابدأ بالأساسيات، ثم المستوى المتوسط، ثم المتقدم.</p><div class="grid">%s</div></div></section>'
            '<section class="sec" id="api"><div class="wrap"><h2>كتاب مستقل: واجهات API</h2><p class="lead">لمن يريد التركيز على بناء RESTful API باستخدام Laravel وMySQL.</p><div class="grid">%s</div></div></section>'
            '<section class="sec" id="pytorch"><div class="wrap"><h2>كتاب مستقل: التعلم العميق</h2><p class="lead">لمن يريد بناء نماذج التعلم العميق وتدريبها باستخدام PyTorch.</p><div class="grid">%s</div></div></section>%s'
            % (SERIES, ''.join(card(b, outs[b['slug']]) for b in BOOKS if b['series']),
               *(''.join(card(b, outs[b['slug']]) for b in BOOKS if b['slug'] == x) for x in ('api', 'pytorch')), author_block()))
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(page('كتب إبراهيم المدني في تطوير الويب والتعلم العميق', home,
         'سلسلة كتب عربية لتطوير تطبيقات الويب باستخدام Laravel وVue.js، وكتاب أساسيات تطوير واجهات API، وكتاب PyTorch للتعلم العميق.',
         ld=[{'@type': 'WebSite', 'name': 'كتب إبراهيم المدني', 'url': BASE, 'inLanguage': 'ar', 'author': PERSON}]
            + [book_ld(b, outs[b['slug']]) for b in BOOKS]))
    sitemap()
    open(os.path.join(HERE, '.nojekyll'), 'w').write('')
    print('site written:', ', '.join(['index.html'] + [b['slug'] + '.html' for b in BOOKS]))

if __name__ == '__main__':
    main()
