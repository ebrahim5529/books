# -*- coding: utf-8 -*-
"""Build the static website of the author's books (GitHub Pages): index.html with every book, and one page per
book with its description and full table of contents, read from each book's covers_src/outline.json.
No PDF file is published (the author's choice, 18 Dec 2026): covers, descriptions and contents; a book with 'read'
can be read on the site as pictures of its PDF pages (<slug>/p/NNN.webp, drawn by build_pages.sh), 24 Dec 2026.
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

def full(O):
    """«title — subtitle», or the title alone for a book without a subtitle"""
    return ' — '.join(x for x in (O['book']['title'], O['book']['subtitle']) if x)

def count(n, few, many):
    """Arabic plural after a number: 3-10 take the plural (6 فصول), the rest the singular (12 فصلاً)"""
    return few if 3 <= n % 100 <= 10 else many

def book_ld(b, O):
    d = {'@type': 'Book', '@id': BASE + b['slug'] + '.html#book', 'name': full(O),
         'alternateName': O['book']['en'], 'author': PERSON, 'inLanguage': 'ar', 'url': BASE + b['slug'] + '.html',
         'image': BASE + 'assets/' + b['cover'], 'description': b['desc'][0]}
    if b['pages']: d['numberOfPages'] = b['pages']
    return d

def crumbs_ld(*items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': BASE + u} for i, (n, u) in enumerate(items)]}

BOOKS = [
    dict(slug='laravel-basics', folder='laravel', cover='cover-laravel.jpg', level='الكتاب الأول في السلسلة', series=True,
         status='مكتمل', pages=836, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 16), ('نبذة عن المؤلف', 26), ('الفصل الأول', 27), ('الفصل الثاني', 73), ('الفصل الثالث', 267), ('الفصل الرابع', 369), ('الفصل الخامس', 518), ('الفصل السادس', 589), ('الفصل السابع', 653), ('الفصل الثامن', 751)],
         desc=['هذا الكتاب هو الخطوة الأولى في سلسلة عربية متكاملة لتعلم تطوير تطبيقات الويب الحديثة. يبدأ مع القارئ من الصفر: كيف تعمل تطبيقات الويب، وكيف يتواصل العميل مع الخادم عبر HTTP، ثم يبني أساساً برمجياً متيناً بلغة PHP والبرمجة كائنية التوجه، ويعرّفه بقواعد البيانات ولغة SQL، وبأساسيات الواجهات الأمامية HTML وCSS وJavaScript.',
               'بعد هذا التأسيس ينتقل إلى إطار العمل Laravel 13: تثبيته وتجهيز بيئة العمل، والتوجيه والمتحكمات، وبنية MVC، وبناء الصفحات بقوالب Blade.'],
         audience='المبتدئون في البرمجة، وطلاب الحاسوب وتقنية المعلومات، وكل من يريد دخول مجال تطوير الويب على أساس صحيح.'),
    dict(slug='laravel-intermediate', folder='laravel-intermediate', cover='cover-laravel-intermediate.jpg', level='الكتاب الثاني في السلسلة', series=True,
         status='مكتمل', pages=712, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('نبذة عن المؤلف', 13), ('الفصل الأول', 14), ('الفصل الثاني', 146), ('الفصل الثالث', 215), ('الفصل الرابع', 327), ('الفصل الخامس', 449), ('الفصل السادس', 603)],
         desc=['يكمل هذا الكتاب ما بدأه كتاب «الأساسيات»، وينقل القارئ من كتابة الصفحات البسيطة إلى بناء تطبيقات متكاملة. في جزئه الأول يتعمق في Laravel: التعامل مع قواعد البيانات عبر Eloquent ORM والترحيلات والعلاقات، والتحقق من البيانات ومعالجة الأخطاء، والخدمات المتقدمة مثل الطوابير والأحداث والتخزين المؤقت.',
               'وفي جزئه الثاني يتعلم القارئ Vue.js لبناء واجهات تفاعلية حديثة: أساسيات Vue، والبرمجة التفاعلية بـ Composition API، والمكونات المتقدمة وإدارة الحالة باستخدام Pinia وVue Router.'],
         audience='من أنهى كتاب «الأساسيات» أو يعرف أساسيات PHP وLaravel، ويريد بناء تطبيقات ويب كاملة تجمع بين الخادم والواجهة.'),
    dict(slug='laravel-advanced', folder='laravel-advanced', cover='cover-laravel-advanced.jpg', level='الكتاب الثالث في السلسلة', series=True,
         status='قيد الكتابة', pages=None,
         desc=['الكتاب الثالث في السلسلة، ويأخذ القارئ إلى بناء الأنظمة الاحترافية: Inertia.js لربط Laravel بـ Vue في تطبيق واحد، وTypeScript وTailwind CSS ومكتبة shadcn-vue للواجهات الاحترافية، وLaravel Vue Starter Kit مع المصادقة وإدارة الحسابات والصلاحيات.',
               'ويختم بالاختبار وضمان الجودة، والأمان وتحسين الأداء، ونشر التطبيقات، ثم مشروع تطبيقي متكامل يجمع ما تعلّمه القارئ في الكتب الثلاثة.'],
         audience='من أنهى المستوى المتوسط ويريد بناء أنظمة إدارية وتطبيقات احترافية جاهزة للنشر.'),
    dict(slug='api', folder='api', cover='cover-api.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=542, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 12), ('نبذة عن المؤلف', 20), ('الفصل الأول', 21), ('الفصل الثاني', 51), ('الفصل الثالث', 96), ('الفصل الرابع', 140), ('الفصل الخامس', 199), ('الفصل السادس', 237), ('الفصل السابع', 270), ('الفصل الثامن', 310), ('الفصل التاسع', 345), ('الفصل العاشر', 380), ('الفصل الحادي عشر', 412), ('الفصل الثاني عشر', 450), ('الفصل الثالث عشر', 491)],
         desc=['كتاب عملي لتعلم بناء واجهات برمجة التطبيقات (API) من الصفر باستخدام Laravel 13 وقاعدة بيانات MySQL. يشرح مفهوم API ومعمارية REST وبروتوكول HTTP وتنسيق JSON، ثم يجهّز بيئة Laravel ويبني عليها قاعدة البيانات والمسارات والمتحكمات وعمليات CRUD.',
               'ويتناول التحقق من البيانات، والمصادقة باستخدام Laravel Sanctum، واختبار الواجهات باستخدام Postman، ثم يختم بمشروع تطبيقي متكامل لبناء RESTful API.'],
         audience='من يعرف أساسيات PHP ويريد تعلم بناء واجهات API حديثة لتطبيقات الويب والجوال.'),
    # docker: the paragraphs are the book's own introduction; read = (name, PDF page) list of the reader's menu
    dict(slug='docker', folder='docker', cover='cover-docker.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=439, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 9), ('نبذة عن المؤلف', 17), ('الفصل الأول', 18), ('الفصل الثاني', 93), ('الفصل الثالث', 160),
               ('الفصل الرابع', 194), ('الفصل الخامس', 245), ('الفصل السادس', 309), ('الخاتمة', 391), ('الملحق 1: أوامر Docker CLI', 396), ('الملحق 2: تعليمات Dockerfile', 403),
               ('الملحق 3: Docker Compose', 408), ('الملحق 4: أشهر صور Docker', 419), ('الملحق 5: قاموس المصطلحات', 424), ('الملحق 6: المراجع', 434)],
         desc=['يقدم هذا الكتاب دليلاً عملياً متدرجاً بعنوان «Docker: من الأساسيات إلى الاحتراف العملي»، يبدأ بالتعرف على المفاهيم الأساسية للحاويات والصور، ثم ينتقل إلى بناء الصور وإدارتها، والتعامل مع التخزين والشبكات، وتشغيل التطبيقات متعددة الخدمات باستخدام Docker Compose. وبعد ذلك ينتقل إلى تطبيق المفاهيم على مشروع Laravel وVue.js، وينتهي بنشر المشروع على خادم VPS يعمل بنظام Ubuntu، مع تناول الإدارة والمراقبة والحماية والنسخ الاحتياطي والتحديث والتراجع.',
               'يعتمد الكتاب على الجمع بين الشرح المفاهيمي والتطبيق العملي، بحيث لا يتعلم القارئ الأوامر بصورة منفصلة، بل يفهم علاقتها ببنية التطبيق ودورة حياته. كما يستخدم مشروع Laravel وVue.js مثالاً تطبيقياً ممتداً يوضح كيف تتكامل الحاويات والخدمات المختلفة في بيئة تطوير وإنتاج حقيقية.'],
         audience='مطورو الويب، والمطورون المبتدئون، ومسؤولو الخوادم، ومهندسو DevOps، ومهندسو البرمجيات، والطلاب والمهتمون بتقنيات الحوسبة.',
         note='هذا الكتاب عمل مستقل، وهو غير تابع لشركة Docker, Inc. ولا ترعاه. This book is not affiliated with, endorsed by, or sponsored by Docker, Inc.'),
    # clean-architecture: the paragraphs are the book's own introduction
    dict(slug='clean-architecture', folder='clean-architecture', cover='cover-clean-architecture.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=388, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 8), ('نبذة عن المؤلف', 11), ('الفصل الأول', 12), ('الفصل الثاني', 31), ('الفصل الثالث', 48), ('الفصل الرابع', 86),
               ('الفصل الخامس', 117), ('الفصل السادس', 170), ('الفصل السابع', 275), ('الخاتمة', 334), ('الملحق 1: TypeScript وNode.js', 342), ('الملحق 2: Express.js', 350),
               ('الملحق 3: Prisma وPostgreSQL', 358), ('الملحق 4: أنماط التصميم', 369), ('الملحق 5: قاموس المصطلحات', 376), ('الملحق 6: المراجع', 382)],
         desc=['العمارة النظيفة (Clean Architecture) منهجية لتنظيم البرمجيات تهدف إلى فصل قواعد العمل الأساسية عن التفاصيل التقنية الخارجية، مثل قواعد البيانات وأطر العمل وواجهات الاتصال. ويعتمد هذا الكتاب على TypeScript وExpress.js لبناء تطبيق Back-End عملي، ويستخدم PostgreSQL لتخزين البيانات، وPrisma للتعامل مع قاعدة البيانات، وZod للتحقق من المدخلات.',
               'يستخدم الكتاب مشروعاً واحداً يتطور تدريجياً، وهو نظام لإدارة المتاجر والطلبات؛ يبدأ بتصميم المجال وقواعد العمل، ثم ينتقل إلى حالات الاستخدام، وبعدها تنفيذ التخزين وواجهات HTTP، وأخيراً الاختبارات والأمان وتحسين الأداء.'],
         audience='من يعرف أساسيات البرمجة وبناء واجهات API، ويريد تصميم تطبيقات Back-End منظمة وقابلة للاختبار والصيانة.'),
    # redis: the paragraphs, the audience and the note are the book's own introduction, description and notice
    dict(slug='redis', folder='redis', cover='cover-redis.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=156, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 3), ('نبذة عن المؤلف', 5), ('الفصل الأول', 6), ('الفصل الثاني', 25), ('الفصل الثالث', 49), ('الفصل الرابع', 80),
               ('الفصل الخامس', 98), ('الفصل السادس', 117), ('الفصل السابع', 129), ('الفصل الثامن', 141), ('الخاتمة', 156)],
         desc=['يهدف الكتاب إلى بناء فهم متدرج لـ Redis، بدءاً من المفاهيم الأساسية وطريقة عمله، وصولاً إلى استخدام هياكل البيانات المختلفة، وتطبيق أنماط التخزين المؤقت، وإدارة الذاكرة والاستمرارية، وإعداد النسخ المتماثل والتوافر العالي، ومراقبة الأداء وتشغيل الخادم في بيئة الإنتاج.',
               'يعتمد الكتاب على شرح تدريجي وأمثلة عملية قابلة للتجربة، ويهدف إلى مساعدة المطورين ومسؤولي الأنظمة على بناء فهم متكامل لـ Redis، واختيار آليات التخزين المناسبة، وإدارة الموارد، والاستعداد لتشغيل الأنظمة بصورة أكثر كفاءة واستقراراً.'],
         audience='المطورون ومهندسو البرمجيات ومسؤولو الأنظمة، ومن يمتلك معرفة أساسية بالبرمجة وقواعد البيانات ويرغب في فهم Redis واستخدامه.',
         note='هذا الكتاب عمل تعليمي مستقل متاح مجاناً، وليس منشوراً رسمياً أو معتمداً أو تابعاً لشركة Redis أو لأي جهة تمثلها.'),
    # hostinger: the paragraphs and the audience are the book's own introduction
    dict(slug='hostinger', folder='hostinger', cover='cover-hostinger.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=50, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 3), ('نبذة عن المؤلف', 5), ('الفصل الأول', 6), ('الفصل الثاني', 12), ('الفصل الثالث', 18), ('الفصل الرابع', 28),
               ('الفصل الخامس', 38), ('الفصل السادس', 44), ('الخاتمة', 50)],
         desc=['يهدف هذا الكتاب إلى تقديم دليل عملي ومختصر لفهم خدمات Hostinger، والتعرف على وظائفها، وكيفية الاستفادة منها في إنشاء المواقع وتشغيل التطبيقات وإدارة البنية التحتية التقنية.',
               'يشرح الكتاب خدمات الاستضافة المشتركة والسحابية وخوادم VPS، وإدارة النطاقات والبريد الإلكتروني، وإعداد الخوادم ومتابعة أدائها وحمايتها، مع أمثلة عملية مرتبطة بإدارة المواقع والخدمات الإلكترونية.'],
         audience='أصحاب المواقع المبتدئون، وأصحاب المشاريع، والمطورون، ومديرو الخوادم.',
         # the nine links of the book, with the book's own link texts
         links=('خدمات Hostinger الواردة في الكتاب', [
             ('الموقع الرسمي', 'https://www.hostinger.com?REFERRALCODE=FCPEBRAHIF3Q'),
             ('خطة Unlimited', 'https://www.hostinger.com/cart?product=hosting%3Aunlimited&period=24&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4ef-e650-7f33-9a06-cc8267115b9e'),
             ('خطة Agency Professional', 'https://www.hostinger.com/cart?product=hosting%3Aagency_professional&period=24&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4ef-9835-73a5-8bda-8efa15b9b72e'),
             ('خطة Unlimited مع البريد المهني', 'https://www.hostinger.com/cart?product=hosting%3Aunlimited%3A24&product=hostinger_mail%3Apremium%3A24&period=24&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4ef-c296-7e7a-bc00-4606623e8984'),
             ('Hostinger Agent Plus', 'https://www.hostinger.com/cart?product=hagents%3Astarter&period=12&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4f0-5893-7ba9-a15f-37217385e54e'),
             ('باقة الاستضافة السحابية والبريد وReach', 'https://www.hostinger.com/cart?product=hosting%3Acloud_professional%3A12&product=hostinger_mail%3Apremium%3A12&product=reach%3A1000%3A12&period=12&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4f0-8446-7160-a896-d5ba69cc25a9'),
             ('خطة Cloud Professional مع البريد المهني', 'https://www.hostinger.com/cart?product=hosting%3Acloud_professional%3A24&product=hostinger_mail%3Apremium%3A24&period=24&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4ef-2cde-72f1-9aaa-83b293bc9e6a'),
             ('خطة KVM 2', 'https://www.hostinger.com/cart?product=vps%3Avps_kvm_2&period=24&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4ef-5930-7fa1-8f72-6f6b1f588211'),
             ('استضافة Docker', 'https://www.hostinger.com/cart?product=dockerhosting%3Astarter&period=24&referral_type=cart_link&REFERRALCODE=FCPEBRAHIF3Q&referral_id=01a2c4f0-1085-7d6c-a980-0455a48ef805&vps_application_id=245')])),
    # react: the paragraphs and the audience are the book's own description
    dict(slug='react', folder='react', cover='cover-react.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=402, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 4), ('نبذة عن المؤلف', 6), ('الفصل الأول', 7), ('الفصل الثاني', 33), ('الفصل الثالث', 56), ('الفصل الرابع', 92),
               ('الفصل الخامس', 124), ('الفصل السادس', 162), ('الفصل السابع', 198), ('الفصل الثامن', 226), ('الفصل التاسع', 242), ('الفصل العاشر', 266),
               ('الفصل الحادي عشر', 299), ('الفصل الثاني عشر', 341), ('الخاتمة', 402)],
         desc=['يقدم هذا الكتاب دليلاً عملياً متكاملاً لتعلم تطوير واجهات تطبيقات الويب باستخدام React وTypeScript، بدءاً من إعداد بيئة التطوير وفهم بنية المشروع، وصولاً إلى بناء التطبيقات متعددة الصفحات والتعامل مع البيانات والمصادقة.',
               'يتكون الكتاب من ستة أجزاء تغطي JSX والمكونات وخصائصها، وبناء الواجهات وإدارة الحالة، والتوجيه باستخدام React Router، وHooks والتعامل مع البيانات، ثم المصادقة والتطبيق العملي.'],
         audience='مطورو JavaScript الراغبون في تعلم React، ومطورو React الذين يريدون الانتقال إلى TypeScript وبناء تطبيقات ويب أكثر تنظيماً وقابلية للصيانة والتطوير.'),
    # ai-intro, python, pytorch: the paragraphs and the audience are taken from each book's own introduction
    dict(slug='ai-intro', group='ai', folder='.', cover='cover-ai-intro.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=421,
         desc=['يقدم كتاب «مدخل إلى الذكاء الاصطناعي ونماذج اللغة الكبيرة» مساراً تعليمياً وعلمياً متدرجاً يهدف إلى بناء فهم متكامل للمفاهيم والتقنيات التي تقوم عليها أنظمة الذكاء الاصطناعي الحديثة.',
               'ويركز على الجمع بين التأصيل النظري والتفسير الرياضي والشرح البرمجي، مع الاهتمام بلغة Python وإطار العمل PyTorch، وينتقل من المفاهيم الأساسية إلى الموضوعات المتقدمة، مع توضيح المصطلحات العلمية باللغتين العربية والإنجليزية.'],
         audience='طلاب الجامعات وطلبة الدراسات العليا والباحثون والمطورون والمهتمون بمجال الذكاء الاصطناعي.'),
    dict(slug='python', group='ai', folder='python', cover='cover-python.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=617, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('فهرس الأشكال', 15), ('المقدمة', 16), ('الفصل الأول', 19), ('الفصل الثاني', 41), ('الفصل الثالث', 96), ('الفصل الرابع', 147), ('الفصل الخامس', 177), ('الفصل السادس', 204), ('الفصل السابع', 272), ('الفصل الثامن', 397), ('الفصل التاسع', 443), ('الفصل العاشر', 486), ('الفصل الحادي عشر', 536), ('الفصل الثاني عشر', 584), ('الخاتمة', 616)],
         desc=['يقدم هذا الكتاب مساراً واضحاً ومتدرجاً، يبدأ من أساسيات لغة Python، وينتقل إلى معالجة البيانات وفهم المفاهيم الأساسية للتعلم الآلي والتعلم العميق، وصولاً إلى التعامل مع النماذج اللغوية الحديثة واستخدام مكتباتها وأدواتها العملية.',
               'ويبيّن للمبتدئ من أين يبدأ، وكيف ترتبط المكتبات بعضها ببعض: NumPy وPandas وMatplotlib وScikit-learn وPyTorch وTransformers. ولا يفترض الكتاب خبرة سابقة بالبرمجة؛ فالفصل الأول يبدأ من تثبيت Python وكتابة البرنامج الأول.'],
         audience='القارئ العربي المبتدئ، وطلاب الجامعات، والباحثون الذين يحتاجون إلى تحليل البيانات وبناء النماذج، والمبرمجون الذين يريدون الانتقال إلى Python وتطبيقاتها في الذكاء الاصطناعي.'),
    dict(slug='pytorch', group='ai', folder='pytorch', cover='cover-pytorch.jpg', level='كتاب مستقل', series=False,
         status='مكتمل', pages=650, size=(1300, 1838),
         read=[('الغلاف', 1), ('المحتويات', 2), ('المقدمة', 13), ('نبذة عن المؤلف', 28), ('الفصل الأول', 29), ('الفصل الثاني', 75), ('الفصل الثالث', 125), ('الفصل الرابع', 171), ('الفصل الخامس', 226), ('الفصل السادس', 263), ('الفصل السابع', 319), ('الفصل الثامن', 365), ('الفصل التاسع', 419), ('الفصل العاشر', 482), ('الفصل الحادي عشر', 528), ('الفصل الثاني عشر', 587), ('فهرس المصطلحات', 645)],
         desc=['ينطلق هذا الكتاب من فكرة أساسية تتمثل في أن تعلم مكتبة PyTorch لا ينبغي أن يقتصر على معرفة الأوامر والدوال البرمجية، بل يجب أن يرتبط بفهم المفاهيم التي تقوم عليها عمليات بناء النماذج وتدريبها. ولذلك يجمع الكتاب بين الشرح النظري والتطبيق العملي، مع تقديم أمثلة برمجية متدرجة تساعد القارئ على فهم كل مفهوم وتطبيقه باستخدام Python وPyTorch.',
               'وقد جرى تنظيم محتوى الكتاب في أربعة أجزاء رئيسية، تبدأ بالتعريف بمكتبة PyTorch وإعداد بيئة العمل والتعرف على البيانات متعددة الأبعاد (Tensors)، ثم تنتقل إلى الأسس البرمجية اللازمة للتعامل مع البيانات والاشتقاق التلقائي وبناء الشبكات العصبية. بعد ذلك تتناول تدريب النماذج وتحسينها وتقييم أدائها، وصولاً إلى بناء شبكات عصبية متقدمة وتنفيذ تطبيقات ومشروعات عملية.'],
         audience='المتعلمون الذين يرغبون في دخول مجال التعلم العميق باستخدام PyTorch، وطلاب الجامعات والباحثون والمطورون الذين يحتاجون إلى أساس برمجي منظم.',
         note='هذا الكتاب عمل مستقل، وهو غير تابع لمؤسسة PyTorch ولا ترعاه. This book is not affiliated with or otherwise sponsored by PyTorch Foundation.'),
    dict(slug='transformers', group='ai', folder='trasformer', cover='cover-transformers.jpg', level='كتاب مستقل', series=False,
         status='قيد الكتابة', pages=None,
         desc=['كتاب عن معمارية المحولات (Transformers) التي تقوم عليها نماذج اللغة الحديثة. يبدأ بالأسس النظرية والبنية العامة للمعمارية، ثم ينتقل إلى تقطيع النصوص والتضمين والترميز الموضعي، وإلى آليات الانتباه: الانتباه الذاتي والانتباه متعدد الرؤوس وإخفاء الانتباه.',
               'وبعد ذلك يتناول المكونات الداخلية لطبقات المحولات، وبناء المشفر ومفكك الترميز والنموذج الكامل باستخدام PyTorch، ويختم بتحليل المعمارية وتطبيقاتها.'],
         audience='من يعرف أساسيات Python والتعلم العميق ويريد فهم معمارية المحولات من الداخل وبناءها عملياً.'),
]

def sections(t):
    """Split chapter text at its «## » headings, ignoring lines inside code blocks (a README example has some)."""
    parts, inc = [[]], False
    for l in t.split('\n'):
        if l.startswith('```'): inc = not inc
        if l.startswith('## ') and not inc: parts.append([l[3:]])
        else: parts[-1].append(l)
    return ['\n'.join(x) for x in parts]

# the home page has two parts only (the author's choice); a book without group belongs to «web»
GROUPS = [('web', 'كتب تطوير الويب', 'سلسلة Laravel وVue.js من الأساسيات إلى المستوى المتقدم، وكتاب بناء واجهات API، وكتاب Docker، وكتاب العمارة النظيفة، وكتاب Redis، ودليل Hostinger، وكتاب React.'),
          ('ai', 'كتب الذكاء الاصطناعي', 'مدخل إلى الذكاء الاصطناعي، ومكتبات Python، والتعلم العميق باستخدام PyTorch، ومعمارية المحولات.')]

def outline(b):
    own = os.path.join(HERE, 'outlines', b['slug'] + '.json')     # written by make_outlines.py
    O = json.load(open(own if os.path.exists(own) else os.path.join(ROOT, b['folder'], 'covers_src', 'outline.json'), encoding='utf-8'))
    O.setdefault('parts', [])     # a book without parts
    for c in O['chapters'].values(): c.setdefault('part', ['', ''])
    return O

def lessons_done(b, n):
    """Lessons of chapter n that are written (no «لم يكتمل/لم يُكتب» placeholder)."""
    f = os.path.join(ROOT, b['folder'], 'src', 'ch%02d_part1.md' % n)
    if not os.path.exists(f): return 0
    secs = sections(open(f, encoding='utf-8').read())[1:]
    return sum(1 for s in secs if not s.startswith(('مراجع', 'تمهيد')) and not re.search(r'لم يكتمل هذا الدرس|لم يُكتب هذا الدرس', s))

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
.hero{padding:40px 0 26px;text-align:center;background:radial-gradient(ellipse at top,#2a1715 0,transparent 60%)}
.hero h1{font-size:clamp(25px,3.6vw,36px);margin:0 0 10px;line-height:1.35}.hero h1 b{color:var(--red)}
.hero p{color:var(--mu);max-width:760px;margin:0 auto;font-size:16.5px}
.sec{padding:24px 0}.sec h2{font-size:23px;margin:0 0 8px}.sec h2:before{content:'';display:inline-block;width:34px;height:3px;background:var(--red);vertical-align:middle;margin-inline-end:12px}
.sec .lead{color:var(--mu);margin:0 0 16px;font-size:15.5px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;gap:18px;padding:14px;align-items:stretch;transition:transform .2s,border-color .2s}
.card:hover{text-decoration:none;transform:translateY(-2px);border-color:#5a2a27}
.card img{width:112px;flex:none;align-self:flex-start;aspect-ratio:1/1.414;object-fit:cover;display:block;background:#111;border-radius:8px}
.card .body{min-width:0;display:flex;flex-direction:column;gap:4px;flex:1}
.card h3{margin:2px 0 0;font-size:17px;line-height:1.5;color:var(--tx)}.card .sub{color:var(--mu);font-size:14px;line-height:1.65}
.tag{display:inline-block;font-size:12.5px;padding:2px 10px;border-radius:99px;border:1px solid var(--line);color:var(--mu);margin-inline-end:6px}
.tag.ok{border-color:#1f5f3f;color:#6fd39b}.tag.wip{border-color:#6b4a14;color:#f0b44c}.tag.lv{border-color:#5a2a27;color:var(--red2)}
.btn{display:inline-block;background:var(--red);color:#fff;padding:9px 20px;border-radius:10px;font-weight:700}.btn:hover{text-decoration:none;background:#e0241a}
.ext{margin:0;padding-inline-start:20px;line-height:2.1}
.btns{display:flex;gap:10px;flex-wrap:wrap}.btn.alt{background:none;border:1px solid var(--red);color:var(--red2)}.btn.alt:hover{background:var(--card)}
.chlink{margin:0;padding:2px 22px 0}
details li a{color:#e9eaee}
.card .more{margin-top:auto;padding-top:6px;font-weight:600;font-size:14.5px}
.book{display:grid;grid-template-columns:210px minmax(0,1fr);gap:32px;padding:34px 0;align-items:start}
.book img{width:100%;border-radius:14px;border:1px solid var(--line);box-shadow:0 20px 50px #0008;position:sticky;top:20px}
.book h1{font-size:clamp(23px,3vw,31px);margin:6px 0;line-height:1.4}.book .sub{color:var(--red2);font-size:19px;margin:0 0 6px}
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
.author{display:grid;grid-template-columns:140px 1fr;gap:24px;align-items:center;background:var(--card);border:1px solid #5a2a27;border-radius:18px;padding:28px}
.author img{width:140px;height:140px;object-fit:cover;border-radius:12px;border:2px solid var(--red)}
.author h3{margin:0 0 6px;font-size:20px}.author p{margin:6px 0;color:#d5d7dd}
.contact{display:flex;gap:12px;flex-wrap:wrap;margin-top:12px}.contact a{background:#22252c;border:1px solid var(--line);padding:6px 14px;border-radius:99px;color:#fff;direction:ltr;font-size:14.5px}
footer{border-top:1px solid var(--line);margin-top:40px;padding:24px 0;color:var(--mu);font-size:14px;text-align:center}
/* reader (<slug>-read.html) */
.rbar{position:sticky;top:0;z-index:5;display:flex;gap:10px 16px;align-items:center;justify-content:center;flex-wrap:wrap;padding:8px 12px;background:var(--card);border-bottom:1px solid var(--line);font-size:15px}
.rbar select,.rbar input,.rbar button{font:inherit;font-size:15px;background:var(--bg);color:var(--tx);border:1px solid var(--line);border-radius:8px;padding:3px 9px}.rbar button{cursor:pointer}
.rbar select{max-width:210px}.rbar input{width:68px;text-align:center}.rnum{display:inline-flex;gap:6px;align-items:center}
.rt{font-size:20px;text-align:center;margin:18px 12px 12px}.rscroll{overflow-x:auto;padding:0 8px}.reader{max-width:860px;margin:0 auto}
.reader img{display:block;width:100%;height:auto;margin:0 0 12px;background:#fff;border-radius:4px;box-shadow:0 4px 18px #0005}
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
@media(max-width:820px){.grid{grid-template-columns:1fr}.card img{width:92px}.book{grid-template-columns:1fr}.book img{position:static;max-width:170px;margin:0 auto}details ol{columns:1}.author{grid-template-columns:1fr;text-align:center}.author img{margin:0 auto}.contact{justify-content:center}}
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
            '<nav><a href="index.html#web">كتب تطوير الويب</a><a href="index.html#ai">كتب الذكاء الاصطناعي</a><a href="index.html#author">المؤلف</a><a href="%s" target="_blank" rel="noopener">مكتبة نور</a><button class="theme" onclick="toggleTheme()" title="الوضع الفاتح / الداكن">◐ الوضع</button></nav></div></header>'
            '%s<footer><div class="wrap">© 2026 %s · <a href="mailto:%s">%s</a></div></footer></body></html>\n'
            % (esc(title), esc(desc), meta, AUTHOR['noor'], body, esc(AUTHOR['name']), AUTHOR['email'], AUTHOR['email']))

def card(b, O):
    st = 'ok' if b['status'] == 'مكتمل' else 'wip'
    return ('<a class="card" href="%s.html"><img src="assets/%s" alt="غلاف %s" loading="lazy"><div class="body">'
            '<div><span class="tag lv">%s</span><span class="tag %s">%s</span></div>'
            '<h3>%s</h3>%s<span class="more">التفاصيل والفهرس ←</span></div></a>'
            % (b['slug'], b['cover'], esc(O['book']['title']), b['level'], st, b['status'], esc(O['book']['title']), '<div class="sub">%s</div>' % esc(O['book']['subtitle']) if O['book']['subtitle'] else ''))

def author_block():
    return ('<section class="sec" id="author"><div class="wrap"><h2>عن المؤلف</h2><p class="lead">&nbsp;</p><div class="author">'
            '<img src="assets/author.jpg" alt="%s"><div><h3>%s</h3>%s<div class="contact"><a href="mailto:%s">✉ %s</a>'
            '<a href="https://wa.me/%s" target="_blank" rel="noopener">واتساب %s</a>'
            '<a href="%s" target="_blank" rel="noopener">GitHub</a><a href="%s" target="_blank" rel="noopener">📚 كتبي في مكتبة نور</a></div></div></div></div></section>'
            % (esc(AUTHOR['name']), esc(AUTHOR['name']), ''.join('<p>%s</p>' % esc(p) for p in AUTHOR['bio']),
               AUTHOR['email'], AUTHOR['email'], re.sub(r'\D', '', AUTHOR['whatsapp']), AUTHOR['whatsapp'], AUTHOR['github'], AUTHOR['noor']))

def read_links(b):
    """Buttons of the book page: the reader (pictures of the PDF pages) and the lesson pages, where the book has them."""
    L = [('', b['slug'] + '-read.html', 'اقرأ الكتاب على الموقع')] if b.get('read') else []
    if os.path.exists(os.path.join(HERE, b['slug'], 'ch-1.html')):
        L.append((' alt' if L else '', b['slug'] + ('/intro.html' if os.path.exists(os.path.join(HERE, b['slug'], 'intro.html')) else '/ch-1.html'), 'اقرأه درساً درساً'))
    return L

def links_box(b):
    if not b.get('links'): return ''
    return '<div class="box"><h3>%s</h3><ul class="ext">%s</ul></div>' % (esc(b['links'][0]), ''.join(
        '<li><a href="%s" target="_blank" rel="sponsored noopener">%s</a></li>' % (u.replace('&', '&amp;'), esc(k)) for k, u in b['links'][1]))

def book_page(b, O):
    nl = sum(len(c['items']) for c in O['chapters'].values())
    done = sum(lessons_done(b, int(n)) for n in O['chapters'])
    facts = [('%d' % len(O['parts']), 'أجزاء')] if O['parts'] else []
    facts += [('%d' % len(O['chapters']), count(len(O['chapters']), 'فصول', 'فصلاً')), ('%d' % nl, count(nl, 'دروس', 'درساً'))]
    if b['pages']: facts.append(('%d' % b['pages'], 'صفحة'))
    if b['status'] != 'مكتمل': facts.append(('%d / %d' % (done, nl), 'دروس مكتوبة'))
    toc, last_part = [], None
    for n, c in O['chapters'].items():
        if c['part'][0] and c['part'][0] != last_part:
            last_part = c['part'][0]; toc.append('<div class="part">%s</div>' % esc(last_part))
        dn = lessons_done(b, int(n)) if b['status'] != 'مكتمل' else len(c['items'])
        online = os.path.exists(os.path.join(HERE, b['slug'], 'ch-%s.html' % n))
        link = (lambda k, t: '<a href="%s/l-%s.html">%s</a>' % (b['slug'], k.replace('.', '-'), esc(t))) if online else (lambda k, t: esc(t))
        lis = ''.join('<li%s><span>%s</span>%s</li>' % ('' if b['status'] == 'مكتمل' or i < dn else ' class="todo"', k, link(k, t))
                      for i, (k, t, _) in enumerate(c['items']))
        toc.append('<details><summary>%s: %s <small>%d %s</small></summary>%s<ol>%s</ol></details>'
                   % (esc(c['word']), esc(c['title']), len(c['items']), count(len(c['items']), 'دروس', 'درساً'),
                      '<p class="chlink"><a href="%s/ch-%s.html">افتح الفصل ←</a></p>' % (b['slug'], n) if online else '', lis))
    body = ('<div class="wrap"><div class="book"><img src="assets/%s" alt="غلاف كتاب %s"><div>'
            '<span class="tag lv">%s</span><span class="tag %s">%s</span>'
            '<h1>%s</h1>%s<p class="en">%s</p>%s'
            '%s<div class="facts">%s</div>'
            '<div class="box"><h3>لمن هذا الكتاب؟</h3>%s</div>%s'
            '%s<div class="toc"><h2>محتويات الكتاب</h2>%s</div></div></div></div>%s'
            % (b['cover'], esc(full(O)), b['level'], 'ok' if b['status'] == 'مكتمل' else 'wip', b['status'],
               esc(O['book']['title']), '<p class="sub">%s</p>' % esc(O['book']['subtitle']) if O['book']['subtitle'] else '',
               esc(' — '.join(x for x in (O['book']['en'], O['book']['en_sub']) if x)),
               ''.join('<p>%s</p>' % esc(p) for p in b['desc']),
               '<p class="btns">%s</p>' % ''.join('<a class="btn%s" href="%s">%s ←</a>' % x for x in read_links(b)) if read_links(b) else '',
               ''.join('<div class="fact"><b>%s</b><span>%s</span></div>' % f for f in facts),
               esc(b['audience']), '<div class="box"><h3>تنويه</h3>%s</div>' % esc(b['note']) if b.get('note') else '', links_box(b), ''.join(toc), author_block()))
    return page(full(O), body, clip(b['desc'][0]),
                path=b['slug'] + '.html', image=b['slug'], kind='book',
                ld=[book_ld(b, O), crumbs_ld(('كتب إبراهيم المدني', ''), (O['book']['title'], b['slug'] + '.html'))])

def read_page(b, O):
    """The reader: every page of the book's PDF as a picture, loaded while scrolling; menu of chapters, page box, zoom."""
    w, h = b['size']; n = b['pages']; t = 'قراءة كتاب ' + full(O)
    body = ('<div class="rbar"><a href="%s.html">→ صفحة الكتاب</a><select id="rgo" aria-label="انتقل إلى">%s</select>'
            '<span class="rnum"><button id="rprev" aria-label="الصفحة السابقة">▲</button><input id="rn" type="number" min="1" max="%d" value="1" aria-label="رقم الصفحة"><span>/ %d</span>'
            '<button id="rnext" aria-label="الصفحة التالية">▼</button></span><span class="rnum"><button id="rout" aria-label="تصغير">−</button><button id="rin" aria-label="تكبير">+</button></span></div>'
            '<h1 class="rt">%s</h1><div class="rscroll"><div class="reader" id="reader">%s</div></div><script>%s</script>'
            % (b['slug'], ''.join('<option value="%d">%s</option>' % (p, esc(k)) for k, p in b['read']), n, n, esc(t),
               ''.join('<img id="p%d" src="%s/p/%03d.webp" width="%d" height="%d" alt="صفحة %d من كتاب %s"%s>'
                       % (i, b['slug'], i, w, h, i, esc(O['book']['title']), '' if i < 3 else ' loading="lazy"') for i in range(1, n + 1)), READER_JS))
    return page(t, body, clip('اقرأ كتاب %s كاملاً على الموقع: %d صفحة، مع قائمة للفصول والملاحق.' % (full(O), n)), path=b['slug'] + '-read.html', image=b['slug'],
                ld=[book_ld(b, O), crumbs_ld(('كتب إبراهيم المدني', ''), (O['book']['title'], b['slug'] + '.html'), ('قراءة الكتاب', b['slug'] + '-read.html'))])

READER_JS = """(function(){var $=function(i){return document.getElementById(i)},P=[].slice.call(document.querySelectorAll('#reader img')),bar=document.querySelector('.rbar'),
go=$('rgo'),num=$('rn'),R=$('reader'),K='read:'+location.pathname,cur=1,z=1,W=innerWidth,S=[].map.call(go.options,function(o){return +o.value});
function to(n){n=Math.max(1,Math.min(P.length,n||1));window.scrollTo({top:P[n-1].getBoundingClientRect().top+window.pageYOffset-bar.offsetHeight-6,behavior:'instant'});at()}
function at(){if(innerWidth!==W)return;var a=0,b=P.length-1,y=innerHeight*.4;while(a<b){var m=a+b+1>>1;if(P[m].getBoundingClientRect().top<=y)a=m;else b=m-1}
cur=a+1;if(document.activeElement!==num)num.value=cur;var k=S[0];S.forEach(function(s){if(s<=cur)k=s});go.value=k;try{localStorage.setItem(K,cur)}catch(e){}}
addEventListener('resize',function(){if(innerWidth!==W){W=innerWidth;to(cur)}});var w=0;addEventListener('scroll',function(){if(!w){w=1;requestAnimationFrame(function(){w=0;at()})}},{passive:true});
function zoom(f){var c=cur;z=Math.max(.6,Math.min(2.5,z*f));R.style.width=z*100+'%';R.style.maxWidth=z*860+'px';to(c)}
go.onchange=function(){to(+go.value)};num.onchange=function(){num.blur();to(+num.value)};$('rprev').onclick=function(){to(cur-1)};$('rnext').onclick=function(){to(cur+1)};
$('rin').onclick=function(){zoom(1.25)};$('rout').onclick=function(){zoom(.8)};
var h=/^#p(\\d+)$/.exec(location.hash),s=0;try{s=+localStorage.getItem(K)}catch(e){}if('scrollRestoration' in history)history.scrollRestoration='manual';
if(h||s>1)to(h?+h[1]:s);at()})()"""

def sitemap():
    """sitemap.xml with every page that is on the site, by its canonical address."""
    urls = [''] + [b['slug'] + '.html' for b in BOOKS] + [b['slug'] + '-read.html' for b in BOOKS if b.get('read')]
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
        if b.get('read'): open(os.path.join(HERE, b['slug'] + '-read.html'), 'w', encoding='utf-8').write(read_page(b, outs[b['slug']]))
    home = ('<section class="hero"><div class="wrap"><h1>كتب عربية في <b>تطوير الويب والذكاء الاصطناعي</b></h1>'
            '<p>سلسلة متدرجة من الأساسيات إلى الأنظمة الاحترافية باستخدام Laravel وVue.js، وكتاب لبناء واجهات API، وكتاب Docker، وكتاب العمارة النظيفة، وكتاب Redis، ودليل Hostinger، وكتاب React، وكتب في الذكاء الاصطناعي ومكتبات Python والتعلم العميق والمحولات — بلغة عربية واضحة وأمثلة عملية ورسوم توضيحية.</p></div></section>'
            '%s%s' % (''.join('<section class="sec" id="%s"><div class="wrap"><h2>%s</h2><p class="lead">%s</p><div class="grid">%s</div></div></section>'
                              % (k, t, lead, ''.join(card(b, outs[b['slug']]) for b in BOOKS if b.get('group', 'web') == k)) for k, t, lead in GROUPS), author_block()))
    open(os.path.join(HERE, 'index.html'), 'w', encoding='utf-8').write(page('كتب إبراهيم المدني في تطوير الويب والذكاء الاصطناعي', home,
         'سلسلة كتب عربية لتطوير تطبيقات الويب باستخدام Laravel وVue.js، وكتاب أساسيات تطوير واجهات API، وكتاب Docker، وكتاب العمارة النظيفة، وكتاب Redis، ودليل Hostinger، وكتاب React، وكتب في الذكاء الاصطناعي ومكتبات Python وPyTorch والمحولات.',
         ld=[{'@type': 'WebSite', 'name': 'كتب إبراهيم المدني', 'url': BASE, 'inLanguage': 'ar', 'author': PERSON}]
            + [book_ld(b, outs[b['slug']]) for b in BOOKS]))
    sitemap()
    open(os.path.join(HERE, '.nojekyll'), 'w').write('')
    print('site written:', ', '.join(['index.html'] + [b['slug'] + '.html' for b in BOOKS]))

if __name__ == '__main__':
    main()
