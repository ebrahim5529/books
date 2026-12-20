# -*- coding: utf-8 -*-
"""Write outlines/<slug>.json for the books whose covers_src has no outline in the website's format. The contents are
read from the books themselves (Word headings), so the site shows what is really in them; the Transformers book,
still being written, uses its planned outline.   usage: python3 make_outlines.py"""
import json, os, re, zipfile, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
WEST = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def headings(path):
    d = zipfile.ZipFile(os.path.join(ROOT, path)).read('word/document.xml').decode('utf-8')
    for p in re.findall(r'<w:p[ >].*?</w:p>', d, re.S):
        m = re.search(r'<w:pStyle w:val="Heading([12])"', p)
        if m: yield int(m.group(1)), html.unescape(''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)', p))).strip()

def from_docx(path, book, parts):
    """parts: [(title, first chapter, last chapter)], or [] for a book without parts"""
    ch, n = {}, 0
    for lv, t in headings(path):
        if lv == 1:
            m = re.match(r'(الفصل [^:]+): (.+)', t); cur = None
            if m:
                n += 1
                part = next((p for p, a, b in parts if a <= n <= b), '')
                cur = ch[str(n)] = dict(word=m.group(1), title=m.group(2), part=[part, ''], items=[])
        elif cur is not None:
            m = re.match(r'([\d٠-٩]+\.[\d٠-٩]+)\s+(.+)', t)
            if m: cur['items'].append([m.group(1).translate(WEST), m.group(2), ''])
    return dict(book=book, parts=[[p, ''] for p, _, _ in parts], chapters=ch)

def save(slug, O):
    os.makedirs(os.path.join(HERE, 'outlines'), exist_ok=True)
    json.dump(O, open(os.path.join(HERE, 'outlines', slug + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(slug, len(O['chapters']), 'chapters', sum(len(c['items']) for c in O['chapters'].values()), 'lessons')

save('ai-intro', from_docx('الكتاب الأول - معدل.docx',
     dict(title='مدخل إلى الذكاء الاصطناعي ونماذج اللغة الكبيرة', subtitle='',
          en='Introduction to Artificial Intelligence and Large Language Models', en_sub=''), []))
save('python', from_docx('python/دليل المبتدئين إلى مكتبات Python.docx',
     dict(title='دليل المبتدئين إلى مكتبات Python', subtitle='في الذكاء الاصطناعي والتعلم الآلي',
          en='Beginner’s Guide to Python Libraries for Artificial Intelligence and Machine Learning', en_sub=''),
     [('الجزء الأول: أساسيات Python والبيئة البرمجية', 1, 3), ('الجزء الثاني: معالجة البيانات والمفاهيم الأساسية للتعلم الآلي', 4, 6),
      ('الجزء الثالث: مكتبات التعلم الآلي والتعلم العميق', 7, 9), ('الجزء الرابع: معالجة اللغة الطبيعية ومكتباتها', 10, 12)]))
T = json.load(open(os.path.join(ROOT, 'trasformer', 'covers_src', 'outline.json'), encoding='utf-8'))
T['book'] = dict(title='المحولات في الذكاء الاصطناعي', subtitle='الأسس النظرية والمعمارية والتطبيقات العملية',
                 en='Transformers in Artificial Intelligence', en_sub='Theoretical Foundations, Architecture, and Practical Applications')
for c in T['chapters'].values(): c['items'] = [[k, t, ''] for k, t in (i[:2] for i in c['items'])]
save('transformers', T)
