import sys, os
from playwright.sync_api import sync_playwright
ITEMS = [
 ("og-story.png", "حكاية حقيقية", "أول شركة أمسك حساباتها", "الدُرج اللي كشف كل حاجة"),
 ("og-vat.png", "شرح مبسط", "ضريبة القيمة المضافة", "التسجيل والإقرار الشهري"),
 ("og-audit.png", "خطوة بخطوة", "وصلك إخطار فحص؟", "أول 5 خطوات لازم تعملها"),
 ("og-close.png", "خلي بالك", "قفلت المحل؟", "إزاي تقفل ملفك الضريبي صح"),
 ("og-glossary.png", "مرجع", "قاموس المصطلحات الضريبية", "كل كلمة بتسمعها في المأمورية"),
 ("og-calendar.png", "مواعيد", "التقويم الضريبي", "شهري وربع سنوي وسنوي"),
 ("og-company.png", "مقارنة بالأرقام", "شركة ولا منشأة فردية؟", "مين بيدفع ضرايب أقل"),
 ("og-salary.png", "شرح مبسط", "ضريبة المرتبات 2026", "احسب صافي مرتبك صح"),
 ("og-whitelist.png", "قرارات وقوانين", "القائمة البيضاء", "وكارت التميز الضريبي"),
 ("og-taxfile.png", "خطوة بخطوة", "إزاي تفتح ملف ضريبي", "المستندات والخطوات 2026"),
 ("og-tools.png", "مجاني", "حاسبات ضريبية", "المرتبات · المبسط · التصرفات العقارية"),
 ("og-disputes.png", "قرارات وقوانين", "إنهاء المنازعات الضريبية", "آخر موعد 31 ديسمبر 2026"),
 ("og-simplified.png", "شرح مبسط", "النظام الضريبي المبسط 2026", "ضريبة من 0.4% إلى 1.5% من الإيراد"),
 ("og-realestate.png", "ضرائب عقارية", "بعت شقة أو أرض؟", "ضريبة التصرفات 2.5% وتتسدد خلال 60 يوم"),
]
root = os.path.abspath(".")
tpl = '''<html dir="rtl"><head><style>
@font-face{font-family:L;src:url(file://%(r)s/fonts/Lalezar-Regular.woff2)}
@font-face{font-family:P;src:url(file://%(r)s/fonts/IBMPlexSansArabic-Bold.woff2);font-weight:700}
body{margin:0;width:1200px;height:630px;overflow:hidden;font-family:P;background:#000;position:relative}
svg{position:absolute;top:40px;left:0;width:1200px}
.t{position:absolute;right:70px;top:150px;left:70px;color:#fff}
.tag{display:inline-block;background:#c8102e;font-weight:700;font-size:26px;padding:6px 22px;border-radius:8px}
h1{font-family:L;font-weight:400;font-size:80px;line-height:1.15;margin:22px 0 10px}
h2{font-size:42px;margin:0;color:#ffd9de;font-weight:700}
.b{position:absolute;bottom:0;left:0;right:0;height:120px;background:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 70px;border-top:8px solid #c8102e}
.ph{position:absolute;left:70px;top:70px;width:240px;height:360px;object-fit:cover;border:6px solid #fff;border-radius:6px;box-shadow:0 10px 30px rgba(0,0,0,.5)}
.t{left:360px!important}
.b img{height:84px}.b span{font-size:30px;font-weight:700;color:#000}
</style></head><body>
<svg viewBox="0 0 1000 200"><path d="M24 192 L500 22 L976 192" fill="none" stroke="#c8102e" stroke-width="10" opacity=".55"/></svg>
<img class="ph" src="file://%(r)s/ahmed-4x6.jpg"><div class="t"><span class="tag">%(tag)s</span><h1>%(h)s</h1><h2>%(s)s</h2></div>
<div class="b"><img src="file://%(r)s/logo.png"><span>د. أحمد هنداوي · واتساب 01000750078</span></div>
</body></html>'''
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width':1200,'height':630})
    for f, tag, h, s in ITEMS:
        open('/tmp/og.html','w').write(tpl % dict(r=root, tag=tag, h=h, s=s))
        pg.goto('file:///tmp/og.html'); pg.wait_for_timeout(500); pg.screenshot(path=f); __import__('PIL.Image').Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=84,optimize=True,progressive=True)
    b.close()
