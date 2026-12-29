# -*- coding: utf-8 -*-
"""AHTC site v2 – redesigned. Usage: python3 build.py https://ahtc-eg.com"""
import json, os, re, shutil, html
from urllib.parse import quote
from base import *  # data + schema helpers
from news import NEWS, CATS, DEADLINES
from portal_parts import *
from videos import VIDEOS, VCATS
from fbposts import POSTS, PCATS
from glossary import TERMS
from pwa import MANIFEST, SW, INSTALL_JS, INSTALL_UI
from promo import promo_html, PROMO_CSS, PROMO_JS
import cms
REPO = "ahmedhndawy92-cmd/ahtc-site"  # set when the GitHub repo exists
ARTICLES = sorted(cms.load() + ARTICLES, key=lambda a: a["date"], reverse=True)

ONE = {  # one-line outcome per service, for the index rows
 "tax-file": "ملف ضريبي سليم من أول يوم، وبطاقة ضريبية ببيانات صحيحة.",
 "e-invoice": "تسجيل وتشغيل المنظومة، وحل الفواتير المرفوضة قبل ما تأثر على إقرارك.",
 "vat": "إقرارات القيمة المضافة والدخل والمرتبات في ميعادها ومراجعة قبل التقديم.",
 "tax-disputes": "نقرا الإخطار، ونجهز الدفوع، ونحضر معاك المأمورية ولجان الطعن.",
 "company-formation": "تأسيس شركتك، أو تحويل منشأتك الفردية لشركة بنفس رقم السجل.",
 "audit": "تقرير مراقب حسابات، وقوائم مالية، ومحاسبة شهرية بدل محاسب داخلي.",
}
NEED = [  # task-based entry points
 ("وصلني إخطار من الضرائب", "/services/tax-disputes/"),
 ("عايز أفتح ملف ضريبي", "/services/tax-file/"),
 ("فاتورة إلكترونية اترفضت", "/services/e-invoice/"),
 ("عندي إقرار قيمة مضافة", "/services/vat/"),
 ("عايز أحوّل منشأتي لشركة", "/tahweel/"),
 ("محتاج مراقب حسابات", "/services/audit/"),
]
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.3-.4.8-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3Z"/></svg>'
ROOF = '<svg class="roof" viewBox="0 0 1000 200" aria-hidden="true"><path d="M24 192 L500 22 L976 192"/></svg>'
ROOF_SM = '<svg class="roof-sm" viewBox="0 0 100 40" aria-hidden="true"><path d="M5 36 L50 6 L95 36"/></svg>'

def wa(text=None):
    return WA + ("?text=" + quote(text) if text else "")

CSS = open("style.css", encoding="utf-8").read() + PROMO_CSS

NAV = [("/", "الرئيسية"), ("/news/", "الأخبار"), ("/services/", "الخدمات"), ("/tools/", "حاسبات"), ("/zakat/", "حاسبة الزكاة"),
       ("/articles/", "مقالات"), ("/feasibility/", "دراسات الجدوى"), ("/videos/", "فيديو"), ("/posts/", "منشورات"), ("/about/", "عن د. أحمد"), ("/contact/", "تواصل")]

def page(path, title, meta, body, active="", schemas=(), kw="", ogtype="website", og="og.png"):
    url = BASE + path
    sc = "".join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas)
    def _item(u, tt):
        cur = ' aria-current="page"' if u == active else ''
        if u == "/services/":
            sub = "".join(f'<a href="/services/{s["slug"]}/">{esc(s["short"])}</a>' for s in SERVICES)
            return f'<div class="dd"><a href="{u}"{cur}>{tt}</a><div class="dd-menu">{sub}<a href="/services/" class="all">كل الخدمات</a></div></div>'
        return f'<a href="{u}"{cur}>{tt}</a>'
    nav = "".join(_item(u, tt) for u, tt in NAV) + '<a class="m-only" href="/portal/#login">دخول العملاء</a>'
    svc_links = "".join(f'<li><a href="/services/{s["slug"]}/">{esc(s["short"])}</a></li>' for s in SERVICES)
    br = "".join(f'<li><a href="{maps(b[1])}" rel="noopener">{b[0]}</a></li>' for b in BRANCHES)
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta)}">
{f'<meta name="keywords" content="{esc(kw)}">' if kw else ''}
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="{ogtype}"><meta property="og:locale" content="ar_EG">
<meta property="og:site_name" content="AHTC – د. أحمد هنداوي">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(meta)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/img/{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#c8102e">
<link rel="icon" href="/img/icon32.png" sizes="32x32"><link rel="apple-touch-icon" href="/img/icon180.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="AHTC"><meta name="mobile-web-app-capable" content="yes">
<link rel="preload" href="/fonts/Lalezar-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/IBMPlexSansArabic-Regular.woff2" as="font" type="font/woff2" crossorigin>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());</script>
<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-NWHRVFMQ"></script>
<style>{CSS}</style>
{sc}
</head>
<body>
<a class="skip" href="#main">انتقل للمحتوى</a>
{UTIL}
<header class="top"><div class="wrap bar">
 <a class="brand" href="/" aria-label="AHTC، الصفحة الرئيسية"><img src="/img/logo.png" alt="AHTC أحمد هنداوي، محاسب قانوني وخبير ضرائب" width="120" height="75"></a>
 <input type="checkbox" id="mn" hidden><label for="mn" class="burger">القائمة</label>
 <nav class="menu" aria-label="القائمة الرئيسية">{nav}</nav>
 <a class="tel" href="tel:{PHONE1}">{PHONE1}</a>
 <a class="btn sm line login" href="/portal/#login">دخول العملاء</a>
 <a class="btn sm" href="{wa()}" rel="nofollow">واتساب</a>
</div></header>
{TICKER}
<main id="main">{body}</main>
{MARQUEE}
<footer class="foot"><div class="wrap">
 <div class="foot-grid">
  <div class="about"><img src="/img/logo.png" alt="AHTC" width="130" height="81"><p>مكتب د. أحمد هنداوي للمحاسبة والضرائب والاستشارات. محاسب قانوني وخبير ضرائب، ومراقب شركات مساهمة، ومعتمد لدى الهيئة العامة للرقابة المالية.</p></div>
  <div><h3>الخدمات</h3><ul>{svc_links}</ul></div>
  <div><h3>مراجع مجانية</h3><ul><li><a href="/tools/">حاسبات ضريبية</a></li><li><a href="/calendar/">التقويم الضريبي</a></li><li><a href="/glossary/">قاموس المصطلحات</a></li><li><a href="/news/">أخبار الضرائب</a></li><li><a href="/posts/">نصايح ومنشورات</a></li></ul></div>
  <div><h3>الفروع</h3><ul>{br}</ul></div>
  <div><h3>تواصل</h3><ul><li><a href="tel:{PHONE1}">{PHONE1}</a></li><li><a href="tel:{PHONE2}">{PHONE2}</a></li><li><a href="{wa()}" rel="nofollow">واتساب</a></li><li><a href="{FB}" rel="noopener">فيسبوك</a></li><li><a href="https://www.youtube.com/@ahtc-eg" rel="noopener">يوتيوب</a></li></ul></div>
 </div>
 <div class="legal"><span>© {date.today().year} AHTC، د. أحمد هنداوي</span><span>المحتوى للتوعية، ومش بديل عن استشارة على حالتك.</span><span>بنستخدم Google Analytics علشان نعرف عدد الزوار والصفحات اللي بتتقرا، من غير ما نعرف إنت مين.</span></div>
</div></footer>
<a class="wa-float" href="{wa()}" rel="nofollow" aria-label="تواصل على واتساب">{WA_ICON}<span>اسألنا على واتساب</span></a>
{INSTALL_UI}
{promo_html(wa())}
{CLOCK_JS}
{INSTALL_JS}
{PROMO_JS}
</body></html>'''

def write(path, content):
    fp = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(content)

def faq_html(faq):
    return '<div class="faq">' + "".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faq) + '</div>'

def svc_rows(items):
    return '<ul class="svc-list">' + "".join(
        f'<li><a href="/services/{s["slug"]}/"><h3>{esc(s["title"])}</h3><p>{esc(ONE[s["slug"]])}</p><span class="go">تفاصيل الخدمة</span></a></li>' for s in items) + '</ul>'

def closing(h="عندك سؤال عن موقفك الضريبي؟", p="ابعت سؤالك أو صورة الإخطار على واتساب، ونرد عليك بالخطوة الجاية."):
    return f'''<section class="closing"><div class="wrap"><h2>{h}</h2><p>{p}</p>
<div class="actions"><a class="btn" href="{wa()}" rel="nofollow">{WA_ICON}كلّمنا على واتساب</a><a class="btn line" href="tel:{PHONE1}">اتصل {PHONE1}</a></div></div></section>'''

def page_hero(title, lede, crumb):
    cr = '<nav class="crumbs" aria-label="مسار الصفحة">' + '<span aria-hidden="true">/</span>'.join(
        f'<a href="{u}">{esc(n)}</a>' if i < len(crumb) - 1 else f'<span aria-current="page">{esc(n)}</span>' for i, (n, u) in enumerate(crumb)) + '</nav>'
    return f'<section class="page-hero"><div class="wrap">{cr}{ROOF_SM}<h1>{esc(title)}</h1>{f"<p>{esc(lede)}</p>" if lede else ""}</div></section>'

def aside(topic=None, current=None):
    others = "".join(f'<a href="/services/{s["slug"]}/">{esc(s["short"])}</a>' for s in SERVICES if s["slug"] != current)
    msg = f"السلام عليكم، محتاج استشارة بخصوص: {topic}" if topic else None
    return f'''<aside class="aside"><h2>محتاج رأي في حالتك؟</h2><p>ابعت تفاصيلك على واتساب، وهنرد عليك ونحدد المطلوب.</p>
<a class="btn" href="{wa(msg)}" rel="nofollow">{WA_ICON}واتساب</a><a class="btn line" href="tel:{PHONE1}">اتصل بنا</a>
<div class="others"><h2>خدمات تانية</h2>{others}</div></aside>'''


VID_JS = """<script>document.addEventListener('click',function(e){var b=e.target.closest('.v-play');if(!b)return;var f=document.createElement('iframe');f.src='https://www.facebook.com/plugins/video.php?href='+encodeURIComponent('https://www.facebook.com/reel/'+b.dataset.id+'/')+'&show_text=false&autoplay=true';f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';f.allowFullscreen=true;f.title=b.dataset.t;b.replaceWith(f);});</script>"""
def vcard(v):
    i, c, t = v
    return (f'<figure class="v-card"><button class="v-play" type="button" data-id="{i}" data-t="{esc(t)}" aria-label="شغّل: {esc(t)}">'
            f'<span class="v-cat">{VCATS[c]}</span><span class="v-ico" aria-hidden="true"></span><b>{esc(t)}</b></button>'
            f'<figcaption><a href="https://www.facebook.com/reel/{i}/" rel="noopener" target="_blank">شوفه على فيسبوك</a></figcaption></figure>')


POST_JS = """<script>document.addEventListener('click',function(e){var b=e.target.closest('.p-load');if(!b)return;var c=b.closest('.p-card'),u=c.dataset.u,k=c.dataset.k,w=Math.min(c.clientWidth-2,500);var f=document.createElement('iframe');
f.src='https://www.facebook.com/plugins/'+(k=='reel'?'video':'post')+'.php?href='+encodeURIComponent(u)+'&show_text='+(k=='reel'?'false':'true')+'&width='+w;f.width=w;f.height=k=='reel'?Math.round(w*16/9):Math.round(w*1.25+260);
f.title=c.querySelector('h3').textContent;f.loading='lazy';f.allow='encrypted-media; picture-in-picture; fullscreen';f.className='p-frame';c.insertBefore(f,c.querySelector('.p-act'));b.remove();});</script>"""
def pcard(p, short=False):
    c, k, u, h, body = p
    txt = body if not short else body.split("\n")[0][:160]
    paras = "".join(f"<p>{esc(x)}</p>" for x in txt.split("\n") if x.strip())
    return (f'<article class="p-card" data-u="{esc(u)}" data-k="{k}"><span class="p-cat">{PCATS[c]}</span><h3>{esc(h)}</h3><div class="p-body">{paras}</div>'
            f'<div class="p-act"><button class="p-load" type="button">{"شغّل الفيديو" if k=="reel" else "شوف البوست بالتصميم"}</button>'
            f'<a href="{esc(u)}" target="_blank" rel="noopener">افتح على فيسبوك</a></div></article>')

# ------------------------------------------------------------------ build
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT + "/img")
for f in ["logo.png", "icon32.png", "icon180.png", "icon512.png", "app192.png", "app512.png", "app512-maskable.png", "og.png", "og-tools.jpg", "og-glossary.jpg", "og-calendar.jpg", "ahmed-office.jpg", "ahmed-tv.jpg", "ahmed-4x6.jpg"] + [a["og"] for a in ARTICLES if a["og"] != "og.png" and not a.get("cms")]:
    shutil.copy(f, OUT + "/img/" + f)
os.makedirs(OUT + "/fonts")
for f in os.listdir("fonts"):
    if f.endswith(".woff2"): shutil.copy("fonts/" + f, OUT + "/fonts/" + f)

A0 = next(a for a in ARTICLES if a["slug"].startswith("decree-457"))
homefaq = [SERVICES[i]['faq'][0] for i in (3, 0, 1, 4)]
LEAD = next(n for n in NEWS if n["slug"] == "disputes-deadline-dec-31")
REST = [n for n in NEWS if n is not LEAD]
LAWS = [n for n in NEWS if n["cat"] == "law" and n is not LEAD]
EINV = [n for n in NEWS if n["cat"] in ("einv", "realestate")]
PICKS = [(a["h1"], f"/articles/{a['slug']}/") for a in ARTICLES[:5]]
home = f"""
<h1 class="sr">AHTC: أخبار الضرائب المصرية وخدمات د. أحمد هنداوي، محاسب قانوني وخبير ضرائب</h1>
<div class="wrap">{ad_slot()}</div>
<section class="n-top"><div class="wrap n-top-in">
 <a class="n-lead" href="/articles/tax-disputes-settlement-deadline-2026/">
  {ROOF}
  <span class="n-cat c-{LEAD['cat']}">{CATS[LEAD['cat']]}</span>
  <h2>{esc(LEAD['title'])}</h2>
  <p>{esc(LEAD['sum'])}</p>
  <span class="n-meta"><time datetime="{LEAD['date']}">{ar_date(LEAD['date'])}</time> · {esc(LEAD['src'])}</span>
 </a>
 <div class="latest"><h2 class="rule">أحدث الأخبار</h2><ol>{"".join(f'<li><a href="{news_url(n)}"><time datetime="{n["date"]}">{ar_date(n["date"])}</time>{esc(n["title"])}</a></li>' for n in REST[:6])}</ol>
 <a class="textlink" href="/news/">كل الأخبار</a></div>
</div></section>

<section class="dates" aria-label="مواعيد مهمة"><div class="wrap dates-in">
 <h2>مواعيد ما تفوتهاش</h2>
 <ul>{"".join(f'<li><time datetime="{d}">{ar_date(d)}</time><a href="{u}"{" rel=\"noopener\"" if u.startswith("http") else ""}>{esc(t)}</a></li>' for d, t, u in DEADLINES)}</ul>
 <a class="btn sm" href="{wa('السلام عليكم، عايز أستفيد من مهلة إنهاء المنازعات قبل 31 ديسمبر')}" rel="nofollow">{WA_ICON}الحق المهلة معانا</a>
</div></section>

<section class="sec n-sec"><div class="wrap n-grid">
 <div>
  <div class="head"><h2 class="rule">أخبار ضريبية</h2><a class="textlink" href="/news/">المزيد</a></div>
  <div class="n-cards">{"".join(card(n, "md") for n in REST[:6])}</div>
  <div class="head" style="margin-top:56px"><h2 class="rule">شروحات د. أحمد هنداوي</h2><a class="textlink" href="/articles/">كل المقالات</a></div>
  <div class="n-cards">{"".join(f'<a class="n-card md" href="/articles/{a["slug"]}/"><span class="n-cat">{a["tag"]}</span><h3>{esc(a["h1"])}</h3><p>{esc(a["meta"])}</p><span class="n-meta"><time datetime="{a["date"]}">{ar_date(a["date"])}</time> · بقلم {esc(a.get("author") or "د. أحمد هنداوي")}</span></a>' for a in ARTICLES[:4])}</div>
  <div class="head" style="margin-top:56px"><h2 class="rule">قرارات وقوانين</h2><a class="textlink" href="/news/#law">المزيد</a></div>
  <div class="n-rows">{"".join(card(n) for n in LAWS[:4])}</div>
  <div class="head" style="margin-top:56px"><h2 class="rule">الفاتورة والإيصال والعقارات</h2><a class="textlink" href="/news/#einv">المزيد</a></div>
  <div class="n-rows">{"".join(card(n) for n in EINV[:4])}</div>
 </div>
 <div class="side">
  {ad_slot("box")}
  <div class="side-box"><h2 class="rule">اختيارات المحرر</h2><ul class="picks">{"".join(f'<li><a href="{u}">{esc(t)}</a></li>' for t, u in PICKS)}</ul></div>
  <a class="tv" href="{FB}" rel="noopener"><img src="/img/ahmed-tv.jpg" alt="د. أحمد هنداوي في كواليس قناة الحدث اليوم" width="800" height="1379" loading="lazy"><span><b>د. أحمد على الشاشة</b>شوف الحلقات والفيديوهات على صفحتنا</span></a>
 </div>
</div></section>

<section class="tools"><div class="wrap">
 <div class="head"><h2 class="rule light">برامج وأدوات مجانية</h2></div>
 <div class="tool-grid">
  <a class="tool" href="/tahweel/"><b>برنامج تحويل المنشأة الفردية لشركة</b><p>اعرف منشأتك تنفع تتحول بنفس رقم السجل ولا لأ، وجهّز المستندات واحسب المواعيد. وفق قرار 457 لسنة 2026.</p><span class="go">افتح البرنامج</span></a>
  <a class="tool" href="/zakat/"><b>حاسبة الزكاة</b><p>احسب زكاة مالك وذهبك وتجارتك وزروعك وأنعامك وزكاة الفطر، مع إقرار زكوي للشركات وشرح مصارف الزكاة.</p><span class="go">احسب زكاتك</span></a>
  <a class="tool" href="/portal/#login"><b>بوابة عملاء AHTC</b><p>ارفع مستنداتك، وتابع حالة ملفك خطوة بخطوة، واحجز ميعاد استشارة من غير ما تتصل.</p><span class="go">ادخل البوابة</span></a>
  <a class="tool" href="/tools/"><b>حاسبات ضريبية</b><p>احسب صافي مرتبك، وضريبة النظام المبسط، وضريبة بيع شقة أو أرض في ثواني.</p><span class="go">افتح الحاسبات</span></a>
 </div>
</div></section>

<section class="sec alt"><div class="wrap">
 <div class="head"><h2 class="rule">من صفحتنا على فيسبوك</h2><a class="textlink" href="/posts/">كل المنشورات</a></div>
 <div class="p-grid">{"".join(pcard(p, True) for p in [POSTS[1], POSTS[8], POSTS[15], POSTS[23], POSTS[4], POSTS[10]])}</div>
</div></section>
{POST_JS}
<section class="sec v-sec"><div class="wrap">
 <div class="head"><h2 class="rule">فيديوهات د. أحمد</h2><a class="textlink" href="/videos/">كل الفيديوهات</a></div>
 <div class="v-grid">{"".join(vcard(v) for v in [x for x in VIDEOS if x[1]=="tips"][:4])}</div>
</div></section>
{VID_JS}
<section class="sec"><div class="wrap">
 <div class="head"><div><h2 class="rule">خدمات المكتب</h2><p>كل اللي نشاطك محتاجه محاسبيًا وضريبيًا، في مكتب واحد.</p></div><a class="textlink" href="/services/">كل الخدمات</a></div>
 {svc_rows(SERVICES)}
</div></section>

<section class="sec alt meet"><div class="wrap meet-in">
 <figure class="meet-photo"><img src="/img/ahmed-office.jpg" alt="د. أحمد هنداوي في مكتب AHTC" width="454" height="430" loading="lazy"></figure>
 <div><h2 class="title">حامي حِمى المستثمرين</h2>
 <p>د. أحمد هنداوي، محاسب قانوني وخبير ضرائب، ومراقب شركات مساهمة، ومعتمد لدى الهيئة العامة للرقابة المالية. ماجستير في الضرائب، وعضو الجمعية المصرية للضرائب والجمعية المصرية للمحاسبين والمراجعين.</p>
 <p>من سنة 2013 وهو شغال مع أصحاب الشركات والمحلات والمهنيين، وبيظهر كخبير ضرائب على القنوات الفضائية يشرح القرارات الجديدة. وصفحته على فيسبوك بيتابعها أكتر من مليون متابع.</p>
 <div class="actions"><a class="btn" href="{wa()}" rel="nofollow">{WA_ICON}كلّمنا على واتساب</a><a class="btn line" href="/about/">اعرف أكتر</a></div></div>
</div></section>

<section class="sec"><div class="wrap">
 <div class="head"><h2 class="rule">أسئلة بتتكرر</h2></div>
 {faq_html(homefaq)}
</div></section>
<section class="sec alt"><div class="wrap">
 <div class="head"><h2 class="rule">فروعنا</h2><a class="textlink" href="/contact/">كل طرق التواصل</a></div>
 <div class="branches">{"".join(f'<div class="branch"><h3>{b[0]}</h3><p>{b[1]}</p><a class="textlink" href="{maps(b[1])}" rel="noopener">افتح على الخريطة</a></div>' for b in BRANCHES)}</div>
</div></section>
{closing()}"""
write("/", page("/", "AHTC | أخبار الضرائب المصرية وخدمات د. أحمد هنداوي، محاسب قانوني وخبير ضرائب",
    "آخر أخبار وقرارات الضرائب المصرية مشروحة ببساطة، ومواعيد مهمة، وبرامج مجانية. مكتب AHTC للدكتور أحمد هنداوي، محاسب قانوني وخبير ضرائب: فتح ملف ضريبي، الفاتورة الإلكترونية، إقرارات القيمة المضافة، الفحص والطعون، تأسيس الشركات ومراجعة الحسابات. فيصل، العياط، الشروق.",
    home, "/", [org_schema(), faq_schema(homefaq)], kw="أخبار الضرائب، قرارات ضريبية جديدة، محاسب قانوني، خبير ضرائب، أحمد هنداوي، مكتب محاسبة في فيصل، محاسب ضرائب الجيزة"))


# ---------------------------------------------------------------- news
cr = [("الرئيسية", "/"), ("الأخبار", "/news/")]
secs = "".join(f"""<section class="sec{' alt' if i%2 else ''}" id="{k}"><div class="wrap"><div class="head"><h2 class="rule">{v}</h2></div>
<div class="n-cards">{"".join(card(n, "md") for n in NEWS if n["cat"]==k)}</div></div></section>""" for i, (k, v) in enumerate(CATS.items()) if any(n["cat"]==k for n in NEWS))
tabs = '<nav class="cat-tabs wrap" aria-label="الأقسام">' + "".join(f'<a href="#{k}">{v}</a>' for k, v in CATS.items() if any(n["cat"]==k for n in NEWS)) + '</nav>'
write("/news/", page("/news/", "أخبار الضرائب المصرية اليوم | قرارات وتسهيلات ضريبية – AHTC",
"آخر أخبار مصلحة الضرائب المصرية ووزارة المالية: القرارات والتسهيلات الضريبية، إنهاء المنازعات، الفاتورة والإيصال الإلكتروني، الضرائب العقارية.",
page_hero("أخبار الضرائب", "آخر أخبار وقرارات مصلحة الضرائب المصرية ووزارة المالية.", cr) + tabs + secs + closing(),
    "/news/", [crumbs(cr)], kw="أخبار الضرائب، مصلحة الضرائب المصرية، التسهيلات الضريبية، إنهاء المنازعات الضريبية"))
for n in NEWS:
    cr = [("الرئيسية", "/"), ("الأخبار", "/news/"), (n["title"], news_url(n))]
    rel = [m for m in NEWS if m is not n and m["cat"] == n["cat"]][:3] or [m for m in NEWS if m is not n][:3]
    hero = page_hero(n["title"], None, cr).replace("</h1>", f'</h1><p class="by"><span class="n-cat c-{n["cat"]}">{CATS[n["cat"]]}</span> كتب: <a href="/about/">د. أحمد هنداوي</a> · <time datetime="{n["date"]}">{ar_date(n["date"])}</time></p>', 1)
    _u = quote(BASE + news_url(n), safe=""); _t = quote(n["title"]); paras = "".join("<p>" + esc(p) + "</p>" for p in n.get("body", [])); share = '<div class="share"><b>شارك الخبر</b><a class="sh fb" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener nofollow">فيسبوك</a><a class="sh wa" href="https://wa.me/?text={t}%20{u}" target="_blank" rel="noopener nofollow">واتساب</a><a class="sh x" href="https://twitter.com/intent/tweet?text={t}&amp;url={u}" target="_blank" rel="noopener nofollow">X</a><a class="sh tg" href="https://t.me/share/url?url={u}&amp;text={t}" target="_blank" rel="noopener nofollow">تليجرام</a><a class="sh li" href="https://www.linkedin.com/sharing/share-offsite/?url={u}" target="_blank" rel="noopener nofollow">لينكد إن</a><button class="sh cp" type="button" onclick="navigator.clipboard.writeText(location.href);this.textContent=&#39;تم نسخ الرابط&#39;">انسخ الرابط</button></div>'.format(u=_u, t=_t)
    body = hero + f"""<div class="wrap layout"><article class="prose">{share}
    <p class="lead">{esc(n["sum"])}</p>{paras}
    <p class="src">المصدر: <a href="{esc(n["url"])}" rel="noopener nofollow" target="_blank">{esc(n["src"])}</a></p>{share}
<h2>أخبار ذات صلة</h2><div class="n-rows">{"".join(card(m) for m in rel)}</div>
</article>{aside(n["title"])}</div>{closing()}"""
    art = {"@context": "https://schema.org", "@type": "NewsArticle", "headline": n["title"][:110], "description": n["sum"], "inLanguage": "ar-EG",
    "datePublished": n["date"], "dateModified": n["date"], "author": {"@type": "Person", "@id": BASE + "/#person", "name": "د. أحمد هنداوي", "url": BASE + "/about/"},
           "publisher": {"@id": BASE + "/#office"}, "mainEntityOfPage": BASE + news_url(n), "image": BASE + "/img/og.png", "isBasedOn": n["url"]}
    write(news_url(n), page(news_url(n), n["title"] + " | أخبار الضرائب – AHTC", n["sum"][:155], body, "/news/",
          [art, crumbs(cr)], ogtype="article"))



# posts
cr = [("الرئيسية", "/"), ("منشورات", "/posts/")]
psecs = "".join(f"""<section class="sec{' alt' if n%2 else ''}" id="{k}"><div class="wrap"><div class="head"><h2 class="rule">{t}</h2></div>
<div class="p-grid">{"".join(pcard(p) for p in POSTS if p[0]==k)}</div></div></section>""" for n, (k, t) in enumerate(PCATS.items()))
ptabs = '<nav class="cat-tabs wrap" aria-label="الأقسام">' + "".join(f'<a href="#{k}">{t}</a>' for k, t in PCATS.items()) + '</nav>'
write("/posts/", page("/posts/", "نصايح ضريبية ومحاسبية من د. أحمد هنداوي | منشورات AHTC",
    "منشورات ونصايح د. أحمد هنداوي من صفحة AHTC على فيسبوك: الفحص الضريبي والمستندات، التهرب والالتزام، الإقرارات والفاتورة الإلكترونية، تأسيس الشركات والشراكات.",
    page_hero("منشورات ونصايح", "كل نصيحة نزلت على صفحتنا على فيسبوك، متقسمة حسب الموضوع. دوس «شوف البوست بالتصميم» علشان تشوف الصورة الأصلية.", cr)
    + ptabs + psecs + f'<div class="wrap" style="padding-block:10px 60px"><a class="btn" href="{FB}" rel="noopener">تابع الصفحة على فيسبوك</a></div>' + POST_JS + closing(),
    "/posts/", [crumbs(cr)], kw="نصايح ضريبية، الفحص الضريبي، التهرب الضريبي، الفاتورة الإلكترونية، د. أحمد هنداوي"))

# videos
cr = [("الرئيسية", "/"), ("فيديو", "/videos/")]
vsecs = "".join(f"""<section class="sec{' alt' if n%2 else ''}" id="{k}"><div class="wrap"><div class="head"><h2 class="rule">{t}</h2></div>
<div class="v-grid">{"".join(vcard(v) for v in VIDEOS if v[1]==k)}</div></div></section>""" for n, (k, t) in enumerate(VCATS.items()))
vtabs = '<nav class="cat-tabs wrap" aria-label="الأقسام">' + "".join(f'<a href="#{k}">{t}</a>' for k, t in VCATS.items()) + '</nav>'
vschema = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "فيديوهات د. أحمد هنداوي", "url": BASE + "/videos/",
           "about": {"@id": BASE + "/#person"}}
write("/videos/", page("/videos/", "فيديوهات د. أحمد هنداوي | نصايح ضريبية ولقاءات تلفزيونية – AHTC",
    "فيديوهات د. أحمد هنداوي، محاسب قانوني وخبير ضرائب: نصايح ضريبية قصيرة، ولقاءات تلفزيونية مع أيمن هاشم وبرنامج البوصلة، ونصايح للمحاسبين.",
    page_hero("فيديوهات د. أحمد هنداوي", "نصايح ضريبية في دقيقة، ولقاءات تلفزيونية، من صفحتنا على فيسبوك اللي بيتابعها أكتر من مليون متابع.", cr)
    + vtabs + vsecs + f'<div class="wrap" style="padding-block:10px 60px"><a class="btn" href="{FB}" rel="noopener">تابع الصفحة على فيسبوك</a></div>' + VID_JS + closing(),
    "/videos/", [vschema, crumbs(cr)], kw="د. أحمد هنداوي فيديو، نصايح ضريبية، خبير ضرائب على التلفزيون، أيمن هاشم، البوصلة"))


# tools (calculators)
cr = [("الرئيسية", "/"), ("حاسبات وبرامج", "/tools/")]
TOOLS_JS = """<script>(function(){
var f=function(n){return Math.round(n).toLocaleString('en-US')};
var v=function(id){var x=parseFloat(String(document.getElementById(id).value).replace(/[,٬\\s]/g,'').replace(/[٠-٩]/g,function(d){return '٠١٢٣٤٥٦٧٨٩'.indexOf(d)}));return isNaN(x)?0:x};
function prog(x){var B=[[40000,0],[55000,.10],[70000,.15],[200000,.20],[400000,.225],[1200000,.25],[1/0,.275]];
 if(x>1200000)return 1200000*.25+(x-1200000)*.275;
 var skip=x>900000?4:x>800000?3:x>700000?2:x>600000?1:0,t=0,p=0;
 for(var i=0;i<B.length;i++){var r=i<skip?B[skip][1]:B[i][1],s=Math.min(x,B[i][0])-p;if(s>0)t+=s*r;p=B[i][0];if(x<=B[i][0])break}return t}
function sal(){var g=v('s-gross');var iw=Math.min(Math.max(g,2700),16700);var ins=g>0?iw*.11:0;var base=Math.max((g-ins)*12-20000,0);var tax=prog(base)/12;var mf=g*.0005;
 document.getElementById('s-out').innerHTML=g?'<dl><dt>التأمينات (11%)</dt><dd>'+f(ins)+' ج</dd><dt>ضريبة المرتب الشهرية</dt><dd>'+f(tax)+' ج</dd><dt>صندوق الشهداء</dt><dd>'+f(mf)+' ج</dd><dt class=big>صافي المرتب</dt><dd class=big>'+f(g-ins-tax-mf)+' ج</dd></dl>':''}
function simp(){var t=v('m-turn');var r=t<500000?.004:t<2000000?.005:t<3000000?.0075:t<10000000?.01:t<=20000000?.015:-1;
 document.getElementById('m-out').innerHTML=!t?'':r<0?'<p class=warn>حجم أعمالك أكبر من 20 مليون جنيه، فمش داخل النظام المبسط. كلّمنا نحسب لك بالنظام العادي.</p>':'<dl><dt>نسبة الضريبة</dt><dd>'+(r*100)+'%</dd><dt class=big>الضريبة السنوية</dt><dd class=big>'+f(t*r)+' ج</dd><dt>يعني في الشهر حوالي</dt><dd>'+f(t*r/12)+' ج</dd></dl>'}
function re(){var p=v('r-price');document.getElementById('r-out').innerHTML=p?'<dl><dt class=big>ضريبة التصرفات (2.5%)</dt><dd class=big>'+f(p*.025)+' ج</dd><dt>آخر ميعاد للسداد</dt><dd>60 يوم من تاريخ البيع</dd></dl>':''}
[['s-gross',sal],['m-turn',simp],['r-price',re]].forEach(function(a){var e=document.getElementById(a[0]);if(e)e.addEventListener('input',a[1])});
})();</script>"""
def calc(id_, title, lede, field, label, ph, note, link):
    return f"""<section class="calc" id="{id_}"><div class="calc-in"><div><h2>{title}</h2><p>{lede}</p>
<label for="{field}">{label}</label><div class="inp"><input id="{field}" inputmode="decimal" placeholder="{ph}" autocomplete="off"><span>جنيه</span></div>
<p class="fine">{note} <a href="{link}">اقرأ الشرح</a></p></div><output id="{field[0]}-out" for="{field}" aria-live="polite"></output></div></section>"""
tbody = page_hero("حاسبات وبرامج ضريبية مجانية", "احسب ضريبتك في ثواني. الأرقام تقديرية للتوضيح، ولحالتك بالظبط كلّمنا.", cr) + '<div class="wrap tools-page">' + \
  calc("salary", "حاسبة صافي المرتب 2026", "اكتب إجمالي المرتب الشهري، ونطلع لك التأمينات والضريبة والصافي.", "s-gross", "إجمالي المرتب الشهري", "مثلًا 15000",
       "بتفترض إن الأجر التأميني هو المرتب في حدود 2,700 لـ 16,700 جنيه، وإعفاء شخصي 20,000 في السنة.", "/articles/salary-tax-2026/") + \
  calc("simplified", "حاسبة النظام الضريبي المبسط", "اكتب حجم أعمالك (إيرادك) السنوي، ونقولك نسبتك والضريبة.", "m-turn", "حجم الأعمال السنوي", "مثلًا 1200000",
       "طبقًا لشرائح القانون 6 لسنة 2025 للمشروعات اللي حجم أعمالها لحد 20 مليون جنيه.", "/articles/simplified-tax-regime-guide-2026/") + \
  calc("realestate", "حاسبة ضريبة التصرفات العقارية", "اكتب ثمن البيع، ونحسب لك الضريبة.", "r-price", "ثمن البيع", "مثلًا 1800000",
       "2.5% من إجمالي قيمة التصرف لغير التجار.", "/articles/real-estate-disposition-tax-2026/") + \
  f"""<section class="calc prog"><div><h2>حاسبة الزكاة</h2><p>كل أنواع الزكاة في شاشات منفصلة، بأسعار الذهب المحدّثة، مع إقرار زكوي للشركات وشرح القواعد الشرعية.</p><a class="btn" href="/zakat/">احسب زكاتك</a></div></section>
<section class="calc prog"><div><h2>برنامج تحويل المنشأة الفردية لشركة</h2><p>اعرف منشأتك تنفع تتحول بنفس رقم السجل ولا لأ، وجهّز المستندات، واحسب مواعيد الهيئة.</p><a class="btn" href="/tahweel/">افتح البرنامج</a></div></section>
<section class="calc prog"><div><h2>التقويم الضريبي</h2><p>كل مواعيد الإقرارات الشهرية وربع السنوية والسنوية في صفحة واحدة.</p><a class="btn" href="/calendar/">افتح التقويم</a></div></section>
<section class="calc prog"><div><h2>قاموس المصطلحات الضريبية</h2><p>أكتر من 30 مصطلح بتسمعهم في المأمورية، متشرحين ببساطة.</p><a class="btn" href="/glossary/">افتح القاموس</a></div></section>
<section class="calc prog"><div><h2>بوابة عملاء AHTC</h2><p>ارفع مستنداتك، وتابع ملفك، واحجز ميعاد استشارة.</p><a class="btn line" href="/portal/#login">ادخل البوابة</a></div></section></div>""" + TOOLS_JS + closing("النتيجة طلعت مختلفة عن اللي متوقعه؟", "ابعتلنا الأرقام على واتساب، ونراجعها لك على حالتك بالظبط.")
tschema = {"@context": "https://schema.org", "@type": "WebApplication", "name": "حاسبات ضريبية مجانية – AHTC", "url": BASE + "/tools/", "applicationCategory": "FinanceApplication",
           "operatingSystem": "Web", "inLanguage": "ar-EG", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}}
write("/tools/", page("/tools/", "حاسبة ضريبة المرتبات 2026 والنظام المبسط والتصرفات العقارية | AHTC",
    "حاسبات ضريبية مجانية: احسب صافي مرتبك وضريبة المرتبات 2026، وضريبة النظام المبسط، وضريبة بيع شقة أو أرض (التصرفات العقارية)، من د. أحمد هنداوي.",
    tbody, "/tools/", [tschema, crumbs(cr)], kw="حاسبة ضريبة المرتبات 2026، حساب صافي المرتب، حاسبة النظام الضريبي المبسط، حساب ضريبة بيع شقة", og="og-tools.jpg"))


# glossary
cr = [("الرئيسية", "/"), ("قاموس المصطلحات", "/glossary/")]
gl = "".join(f'<div class="term" id="{t[1]}"><dt>{esc(t[0])}</dt><dd>{esc(t[2])}{(" <a href=\"" + t[3] + "\">اعرف أكتر</a>") if t[3] else ""}</dd></div>' for t in TERMS)
gidx = '<nav class="cat-tabs wrap" aria-label="المصطلحات">' + "".join(f'<a href="#{t[1]}">{esc(t[0])}</a>' for t in TERMS) + '</nav>'
gschema = {"@context": "https://schema.org", "@type": "DefinedTermSet", "name": "قاموس المصطلحات الضريبية – AHTC", "url": BASE + "/glossary/",
           "hasDefinedTerm": [{"@type": "DefinedTerm", "name": t[0], "description": t[2], "url": f"{BASE}/glossary/#{t[1]}"} for t in TERMS]}
write("/glossary/", page("/glossary/", "قاموس المصطلحات الضريبية بالعربي البسيط | AHTC",
    "معنى كل كلمة بتسمعها في مصلحة الضرائب: الممول، المكلف، الربط، نموذج 19، الوعاء الضريبي، ضريبة المدخلات، حد التسجيل، التقادم، وأكتر من 30 مصطلح.",
    page_hero("قاموس المصطلحات الضريبية", "كل كلمة بتسمعها في المأمورية أو من محاسبك، متشرحة في سطر أو اتنين.", cr) + gidx +
    f'<section class="sec"><div class="wrap"><dl class="gloss">{gl}</dl></div></section>' + closing("في مصطلح مش فاهمه؟", "ابعتلنا على واتساب ونشرحهولك على حالتك."),
    "/glossary/", [gschema, crumbs(cr)], kw="مصطلحات ضريبية، معنى نموذج 19، الوعاء الضريبي، ضريبة المدخلات والمخرجات، الربط الضريبي", og="og-glossary.jpg"))

# calendar
cr = [("الرئيسية", "/"), ("التقويم الضريبي", "/calendar/")]
CAL = [
 ("شهري", [("إقرار القيمة المضافة", "كل شهر، خلال الشهر التالي للشهر اللي عليه الإقرار، ومعاه السداد. حتى لو مفيش مبيعات.", "/articles/vat-registration-monthly-return/"),
            ("ضريبة المرتبات", "بتتخصم من مرتبات الموظفين كل شهر وبتتورد للمصلحة، ومعاها تسوية سنوية.", "/articles/salary-tax-2026/")]),
 ("كل 3 شهور", [("الخصم تحت حساب الضريبة (نموذج 41)", "بيتقدم كل ربع سنة: في أبريل ويوليو وأكتوبر ويناير، عن الـ 3 شهور اللي قبلهم.", "/glossary/#withholding")]),
 ("سنوي", [("إقرار ضريبة الدخل للأفراد والمنشآت الفردية", "لحد 31 مارس عن السنة اللي فاتت. وده كمان ميعاد سداد ضريبة النظام المبسط للمنشآت الفردية.", "/articles/simplified-tax-regime-guide-2026/"),
           ("إقرار ضريبة الدخل للشركات", "خلال 4 شهور من نهاية السنة المالية، يعني لحد 30 أبريل للسنة اللي بتخلص 31 ديسمبر.", "/articles/company-vs-sole-proprietorship-tax/")]),
 ("مواعيد خاصة دلوقتي", [("طلبات إنهاء المنازعات الضريبية", "آخر موعد 31 ديسمبر 2026.", "/articles/tax-disputes-settlement-deadline-2026/"),
           ("إقرارات الضريبة العقارية", "آخر موعد بعد المد: نهاية ديسمبر 2026.", "/articles/real-estate-disposition-tax-2026/"),
           ("ضريبة التصرفات العقارية", "خلال 60 يوم من تاريخ البيع.", "/articles/real-estate-disposition-tax-2026/")]),
]
cal = "".join(f'<section class="cal-g"><h2>{g}</h2><ul>' + "".join(f'<li><b>{esc(n)}</b><p>{esc(d)} <a href="{u}">التفاصيل</a></p></li>' for n, d, u in items) + '</ul></section>' for g, items in CAL)
write("/calendar/", page("/calendar/", "التقويم الضريبي في مصر: مواعيد الإقرارات الشهرية والسنوية | AHTC",
    "كل مواعيد الضرائب في مكان واحد: إقرار القيمة المضافة الشهري، ضريبة المرتبات، نموذج 41 كل 3 شهور، إقرارات الدخل للأفراد (31 مارس) والشركات (30 أبريل).",
    page_hero("التقويم الضريبي", "علّق المواعيد دي قدامك. التأخير في الإقرار = غرامات.", cr) +
    f'<div class="wrap cal">{cal}<p class="fine">المواعيد للتوضيح، ولو الميعاد جه يوم إجازة رسمية بيترحّل لأول يوم عمل بعده. العبرة بتعليمات مصلحة الضرائب. خلي المتابعة علينا وإحنا نفكرك قبل كل ميعاد.</p></div>' + closing("عايز حد يتابع مواعيدك؟", "بنتابع كل إقراراتك ونقدمها في ميعادها علشان ما تدفعش غرامة تأخير."),
    "/calendar/", [crumbs(cr)], kw="مواعيد الإقرارات الضريبية، موعد إقرار القيمة المضافة، موعد إقرار ضريبة الدخل 2027، نموذج 41", og="og-calendar.jpg"))


# PWA
open(OUT + "/manifest.webmanifest", "w", encoding="utf-8").write(json.dumps(MANIFEST, ensure_ascii=False, indent=1))
open(OUT + "/sw.js", "w", encoding="utf-8").write(SW)
cr = [("الرئيسية", "/"), ("مفيش إنترنت", "/offline/")]
write("/offline/", page("/offline/", "مفيش اتصال بالإنترنت | AHTC", "أنت مش متصل بالإنترنت دلوقتي.",
    page_hero("مفيش اتصال بالإنترنت", "الصفحة دي مش محفوظة على موبايلك. أول ما النت يرجع، ارجع للصفحة تاني.", cr) +
    '<div class="wrap" style="padding-block:40px 80px"><p>اللي تقدر تفتحه من غير نت: <a href="/tools/">الحاسبات</a> · <a href="/calendar/">التقويم الضريبي</a> · <a href="/glossary/">قاموس المصطلحات</a></p></div>', "", []))

# advertise
cr = [("الرئيسية", "/"), ("أعلن معنا", "/advertise/")]
adv = page_hero("أعلن معنا", "اعرض شركتك أو خدمتك قدام أصحاب الأعمال والمستثمرين اللي بيتابعوا أخبار الضرائب.", cr) + f"""<section class="sec"><div class="wrap">
<div class="ad-plans">
 <div class="plan"><h3>بانر أول الصفحة</h3><p>إعلان عريض تحت شريط «عاجل» في الرئيسية وصفحة الأخبار.</p></div>
 <div class="plan"><h3>برعاية قسم</h3><p>«برعاية شركتك» على قسم كامل، زي قسم الفاتورة الإلكترونية أو القرارات والقوانين.</p></div>
 <div class="plan"><h3>شريط الشركاء</h3><p>شعارك ثابت في الشريط المتحرك أسفل كل صفحات الموقع، بلينك لموقعك.</p></div>
 <div class="plan"><h3>مربع جانبي</h3><p>مساحة 300 × 250 جنب الأخبار في الرئيسية وكل صفحة خبر.</p></div>
</div>
<p style="margin-top:40px">الأسعار حسب المساحة والمدة. ابعتلنا اسم شركتك ونوع الإعلان، ونرد عليك بالتفاصيل.</p>
<div class="actions"><a class="btn" href="{wa('السلام عليكم، عايز أعلن على موقع AHTC')}" rel="nofollow">{WA_ICON}اطلب الأسعار على واتساب</a><a class="btn line" href="tel:{PHONE1}">اتصل {PHONE1}</a></div>
</div></section>"""
write("/advertise/", page("/advertise/", "أعلن معنا | مساحات إعلانية على موقع AHTC", "مساحات إعلانية ورعاية أقسام على موقع AHTC لأخبار الضرائب: بانر، برعاية قسم، شريط الشركاء، مربع جانبي.", adv, "", [crumbs(cr)]))

# services index
cr = [("الرئيسية", "/"), ("الخدمات", "/services/")]
write("/services/", page("/services/", "خدمات المحاسبة والضرائب | د. أحمد هنداوي – AHTC",
    "خدمات مكتب د. أحمد هنداوي: فتح ملف ضريبي، الفاتورة الإلكترونية، إقرارات القيمة المضافة، الفحص الضريبي ولجان الطعن، تأسيس الشركات، مراجعة الحسابات.",
    page_hero("خدمات المحاسبة والضرائب", "اختار الخدمة اللي محتاجها، أو كلّمنا ونحدد معاك المطلوب.", cr) +
    f'<section class="sec"><div class="wrap">{svc_rows(SERVICES)}</div></section>{closing()}',
    "/services/", [crumbs(cr)]))

# service pages
for s in SERVICES:
    cr = [("الرئيسية", "/"), ("الخدمات", "/services/"), (s["short"], f"/services/{s['slug']}/")]
    extra = ""
    if s["slug"] == "company-formation":
        extra = f'<div class="note"><b>جديد:</b> اقرأ <a href="/articles/{A0["slug"]}/">شرح قرار 457 لسنة 2026</a>، أو جرّب <a href="/tahweel/">برنامج تحويل المنشأة الفردية</a> المجاني.</div>'
    body = page_hero(s["title"], ONE[s["slug"]], cr) + f'''<div class="wrap layout"><article class="prose">
<p class="lead">{esc(s["intro"])}</p>{extra}
<h2>إيه اللي بنعمله لك</h2><ul class="ticks">{"".join(f"<li>{esc(p)}</li>" for p in s["points"])}</ul>
<h2>أسئلة شائعة</h2>{faq_html(s["faq"])}
</article>{aside(s["short"], s["slug"])}</div>{closing()}'''
    svc_schema = {"@context": "https://schema.org", "@type": "Service", "name": s["title"], "serviceType": s["short"], "description": s["meta"],
                  "provider": {"@id": BASE + "/#office"}, "areaServed": ["الجيزة", "القاهرة", "مصر"], "url": f"{BASE}/services/{s['slug']}/"}
    write(f"/services/{s['slug']}/", page(f"/services/{s['slug']}/", f"{s['title']} | د. أحمد هنداوي", s["meta"], body, "/services/",
          [org_schema(), svc_schema, faq_schema(s["faq"]), crumbs(cr)], kw=s["kw"]))

# articles
for a in ARTICLES:
    abody = a["body_html"] if a.get("cms") else open(f"articles/{a['slug']}.html", encoding="utf-8").read()
    afaq = a["faq"] if a.get("cms") else json.load(open(f"articles/{a['slug']}.faq.json", encoding="utf-8"))
    au = a.get("author") or "د. أحمد هنداوي"
    au_html = '<a href="/about/">د. أحمد هنداوي</a>، محاسب قانوني وخبير ضرائب' if au == "د. أحمد هنداوي" else esc(au) + ("، " + esc(a["author_title"]) if a.get("author_title") else "")
    cr = [("الرئيسية", "/"), ("مقالات", "/articles/"), (a["h1"], f"/articles/{a['slug']}/")]
    art = {"@context": "https://schema.org", "@type": "Article", "headline": a["title"][:110], "description": a["meta"], "inLanguage": "ar-EG",
           "datePublished": a["date"], "dateModified": a["date"], "author": ({"@type": "Person", "@id": BASE + "/#person", "name": "د. أحمد هنداوي", "url": BASE + "/about/"} if au == "د. أحمد هنداوي" else {"@type": "Person", "name": au}),
           "publisher": {"@id": BASE + "/#office"}, "mainEntityOfPage": f"{BASE}/articles/{a['slug']}/", "image": BASE + "/img/" + a["og"]}
    hero = page_hero(a["h1"], None, cr).replace("</h1>", f'</h1><p class="by">بقلم {au_html}. <time datetime="{a["date"]}">{a["date"]}</time></p>', 1)
    _u = quote(f"{BASE}/articles/{a['slug']}/", safe="")
    share = (f'<div class="share"><b>شارك المقال</b><a class="sh fb" href="https://www.facebook.com/sharer/sharer.php?u={_u}" target="_blank" rel="noopener nofollow">فيسبوك</a>'
             f'<a class="sh wa" href="https://wa.me/?text={quote(a["h1"])}%20{_u}" target="_blank" rel="noopener nofollow">واتساب</a>'
             f'<a class="sh li" href="https://www.linkedin.com/sharing/share-offsite/?url={_u}" target="_blank" rel="noopener nofollow">لينكد إن</a></div>')
    body = hero + f'''<div class="wrap layout"><article class="prose">{share}{abody}{share}
{"<h2>أسئلة شائعة</h2>" + faq_html(afaq) if afaq else ""}
{"" if "class=\"note\"" in abody else "<div class=\"note\">المقال للتوعية والاسترشاد، والعبرة بالنص المنشور في الوقائع المصرية وتعليمات الجهات المختصة وقت التقديم.</div>"}
</article>{aside(a["aside"], a["service"])}</div>{closing(*a["close"])}'''
    write(f"/articles/{a['slug']}/", page(f"/articles/{a['slug']}/", a["title"], a["meta"], body, "/articles/",
          [org_schema(), art] + ([faq_schema(afaq)] if afaq else []) + [crumbs(cr)], kw=a["kw"], ogtype="article", og=a["og"]))
cr = [("الرئيسية", "/"), ("مقالات", "/articles/")]
write("/articles/", page("/articles/", "مقالات ضريبية ومحاسبية | د. أحمد هنداوي",
    "مقالات مبسطة عن الضرائب المصرية والفاتورة الإلكترونية والقيمة المضافة وتأسيس الشركات والقرارات الجديدة، يكتبها د. أحمد هنداوي.",
    page_hero("مقالات ضريبية", "شرح مبسط لكل قرار أو تعديل ضريبي جديد أول ما يصدر.", cr) +
    f'<section class="sec"><div class="wrap"><div class="n-cards">{"".join(f"""<a class="n-card md" href="/articles/{a["slug"]}/"><span class="n-cat">{a["tag"]}</span><h3>{esc(a["h1"])}</h3><p>{esc(a["meta"])}</p><span class="n-meta"><time datetime="{a["date"]}">{ar_date(a["date"])}</time></span></a>""" for a in ARTICLES)}</div></div></section>{closing()}',
    "/articles/", [crumbs(cr)]))

# about
cr = [("الرئيسية", "/"), ("عن د. أحمد", "/about/")]
about = page_hero("د. أحمد هنداوي", "محاسب قانوني وخبير ضرائب، ومؤسس مكتب AHTC للمحاسبة والضرائب والاستشارات.", cr) + f'''<div class="wrap layout"><article class="prose">
<figure class="pic"><img src="/img/ahmed-office.jpg" alt="د. أحمد هنداوي في مكتب AHTC" width="454" height="430"></figure>
<p class="lead">من سنة 2013 في المحاسبة والضرائب ومراجعة الحسابات، مع شركات وأفراد في أنشطة مختلفة. الهدف واحد من أول يوم: إن صاحب الشغل يبقى مطمن على موقفه الضريبي، ومحمي من أي غرامة أو مطالبة مالهاش أساس.</p>
<h2>المؤهلات والعضويات</h2><ul class="ticks">
<li>ماجستير في الضرائب، ودراسات عليا في المحاسبة</li>
<li>محاسب قانوني ومراقب شركات مساهمة</li>
<li>معتمد لدى الهيئة العامة للرقابة المالية</li>
<li>عضو الجمعية المصرية للضرائب</li>
<li>عضو المستوى النهائي بالجمعية المصرية للمحاسبين والمراجعين</li>
<li>عضو الجمعية المصرية للمحاسبين والمراجعين القانونيين</li>
<li>شريك مؤسس في المجموعة الاستشارية للمحاسبة والضرائب</li></ul>
<h2>في الإعلام</h2><p>د. أحمد هنداوي بيظهر كخبير ضرائب على القنوات الفضائية، يشرح القرارات والتعديلات الضريبية الجديدة وتأثيرها على أصحاب الأعمال.</p>
<figure class="pic tall"><img src="/img/ahmed-tv.jpg" alt="د. أحمد هنداوي في كواليس قناة الحدث اليوم" width="800" height="1379" loading="lazy"><figcaption>في كواليس قناة الحدث اليوم</figcaption></figure>
<h2>مكتب AHTC</h2><p>د. أحمد بدأ مشواره بمجهوده سنة 2013، وأسس مكتب AHTC سنة 2018، والمكتب النهارده بيقدم خدمات المحاسبة والضرائب ومراجعة الحسابات وتأسيس الشركات من 3 فروع في فيصل والعياط والشروق، ومتابعة أونلاين لعملائه في كل مصر.</p>
<h2>اللي بنعمله لعملائنا</h2><ul class="ticks">
<li>فتح الملف الضريبي واستخراج البطاقة الضريبية</li><li>تسجيل القيمة المضافة وتقديم الإقرارات الشهرية</li>
<li>إقرارات ضريبة الدخل للأفراد والشركات</li><li>الانضمام للنظام الضريبي المبسط وحساب هو أوفر ولا لأ</li>
<li>الفاتورة والإيصال الإلكتروني</li><li>ضريبة المرتبات والتسويات السنوية</li><li>مسك الدفاتر والقوائم المالية</li>
<li>مراجعة الحسابات للشركات</li><li>الفحص الضريبي والطعون وحل المشاكل مع المصلحة</li></ul>
<h2>على الشاشة وعلى السوشيال</h2><p>ظهر د. أحمد في لقاءات مع الإعلامي أيمن هاشم في برنامج «ستوري» على قناة المحور، وفي برنامج «البوصلة»، بيرد على أسئلة الناس عن الضرايب. وصفحته على فيسبوك بيتابعها أكتر من مليون متابع. <a href="/videos/">شوف الفيديوهات</a>.</p>
</article>{aside()}</div>{closing()}'''
write("/about/", page("/about/", "عن د. أحمد هنداوي | محاسب قانوني وخبير ضرائب – AHTC",
    "د. أحمد هنداوي، محاسب قانوني وخبير ضرائب ومراقب شركات مساهمة، معتمد لدى الهيئة العامة للرقابة المالية، ومؤسس مكتب AHTC للمحاسبة والضرائب.",
    about, "/about/", [org_schema(), {"@context": "https://schema.org", "@type": "ProfilePage", "mainEntity": {"@id": BASE + "/#person"}}, crumbs(cr)]))

# contact
cr = [("الرئيسية", "/"), ("الفروع والتواصل", "/contact/")]
cbody = page_hero("الفروع والتواصل", "أسرع طريقة واتساب: ابعت سؤالك أو صورة الإخطار ونرد عليك.", cr) + f'''<section class="sec"><div class="wrap">
<div class="actions" style="margin-bottom:48px"><a class="btn" href="{wa()}" rel="nofollow">{WA_ICON}واتساب {PHONE1}</a><a class="btn line" href="tel:{PHONE2}">اتصال {PHONE2}</a></div>
<div class="branches">{"".join(f'<div class="branch"><h3>{b[0]}</h3><p>{b[1]}</p><a class="textlink" href="{maps(b[1])}" rel="noopener">افتح على الخريطة</a></div>' for b in BRANCHES)}</div>
<p style="margin-top:48px">تابعنا على <a class="textlink" href="{FB}" rel="noopener">فيسبوك</a> لشرح كل قرار ضريبي جديد.</p>
</div></section>'''
write("/contact/", page("/contact/", "الفروع والتواصل | مكتب د. أحمد هنداوي للمحاسبة والضرائب",
    f"عناوين وأرقام مكتب AHTC للمحاسبة والضرائب: فيصل، العياط، الشروق. واتساب {PHONE1}، تليفون {PHONE2}.",
    cbody, "/contact/", [org_schema(), crumbs(cr)]))

# program (kept as its own app)
shutil.copytree("tahweel", OUT + "/tahweel"); shutil.copytree("feasibility", OUT + "/feasibility")
# zakat calculator (its own app)
shutil.copytree("zakat", OUT + "/zakat")
_zp = OUT + "/zakat/index.html"
_z = open(_zp, encoding="utf-8").read()
_zt = "حاسبة الزكاة – كل أنواع الزكاة والإقرار الزكوي للشركات | د. أحمد هنداوي AHTC"
_zd = "حاسبة زكاة مجانية من مكتب AHTC: زكاة المال والذهب والفضة وعروض التجارة والأسهم والزروع والأنعام والمستغلات وزكاة الفطر، مع إقرار زكوي للشركات وشرح مصارف الزكاة."
_z = _z.replace("<title>حاسبة الزكاة</title>", f'<title>{_zt}</title>\n<meta name="description" content="{_zd}">\n<link rel="canonical" href="{BASE}/zakat/">\n<meta property="og:title" content="{_zt}">\n<meta property="og:description" content="{_zd}">\n<meta property="og:image" content="{BASE}/img/og.png">\n<meta property="og:url" content="{BASE}/zakat/">\n<link rel="icon" href="/img/icon32.png">', 1)
assert _zt in _z
_z = _z.replace("<body>", '<body>\n<a href="/" style="display:block;background:#000;color:#fff;text-align:center;padding:8px;font:600 14px system-ui;text-decoration:none">ارجع لموقع AHTC الرئيسي</a>', 1)
open(_zp, "w", encoding="utf-8").write(_z)
_p = OUT + "/tahweel/index.html"
_t = open(_p, encoding="utf-8").read()
_t = re.sub(r"/\* VOICE:.*?\*/\n?", "", _t, count=1, flags=re.S)
_tm = "تحويل المنشأة الفردية إلى شركة – برنامج مجاني | د. أحمد هنداوي AHTC"
_dm = "برنامج مجاني من مكتب AHTC: اختبر أهلية منشأتك الفردية للتحويل لشركة بنفس رقم السجل التجاري وفق قرار 457 لسنة 2026، وجهّز المستندات، واحسب مواعيد الهيئة."
_t = _t.replace("<title>AHTC | تحويل المنشأة الفردية لشركة</title>",
    f'<title>{_tm}</title>\n<meta name="description" content="{_dm}">\n<link rel="canonical" href="{BASE}/tahweel/">\n'
    f'<meta property="og:title" content="{_tm}">\n<meta property="og:description" content="{_dm}">\n<meta property="og:image" content="{BASE}/img/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">\n'
    f'<meta property="og:url" content="{BASE}/tahweel/">\n<link rel="icon" href="/img/icon32.png">\n'
    '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebApplication", "name": "برنامج تحويل المنشأة الفردية إلى شركة",
        "applicationCategory": "BusinessApplication", "operatingSystem": "Web", "inLanguage": "ar-EG", "url": BASE + "/tahweel/",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EGP"}, "provider": {"@type": "AccountingService", "name": "AHTC – د. أحمد هنداوي", "url": BASE + "/"}}, ensure_ascii=False) + '</script>')
assert _tm in _t
# small "back to site" bar on the program
_t = _t.replace("<body>", '<body>\n<a href="/" style="display:block;background:#000;color:#fff;text-align:center;padding:8px;font:600 14px system-ui;text-decoration:none">ارجع لموقع AHTC الرئيسي</a>', 1)
open(_p, "w", encoding="utf-8").write(_t)

# portal (demo SPA) + login aliases
os.makedirs(OUT + "/portal", exist_ok=True)
open(OUT + "/portal/index.html", "w", encoding="utf-8").write(open("portal/app.html", encoding="utf-8").read().replace("/*__SITECSS__*/", CSS))
for alias, h in (("login", "login"), ("register", "register")):
    os.makedirs(f"{OUT}/{alias}", exist_ok=True)
    open(f"{OUT}/{alias}/index.html", "w", encoding="utf-8").write(f'<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=/portal/#{h}"><a href="/portal/#{h}">بوابة العملاء</a>')

# 404
write("/404.html", page("/404.html", "الصفحة مش موجودة | AHTC", "الصفحة مش موجودة.",
    f'<section class="hero"><div class="wrap">{ROOF}<h1 style="font-size:clamp(48px,8vw,96px)">الصفحة دي مش موجودة</h1><p class="lede">ممكن اللينك اتغير. ابدأ من الرئيسية أو شوف الخدمات.</p><div class="actions"><a class="btn" href="/">الرئيسية</a><a class="btn line" href="/services/">الخدمات</a></div></div></section><div style="height:80px"></div>'))

# sitemap / robots / headers
urls = ["/", "/news/"] + [news_url(n) for n in NEWS] + ["/tools/", "/calendar/", "/glossary/", "/posts/", "/videos/", "/advertise/", "/services/"] + [f"/services/{s['slug']}/" for s in SERVICES] + ["/tahweel/", "/zakat/", "/articles/"] + [f"/articles/{a['slug']}/" for a in ARTICLES] + ["/about/", "/contact/"]
open(OUT + "/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open(OUT + "/robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /portal/\n\nSitemap: {BASE}/sitemap.xml\n")
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com; img-src 'self' data: https:; media-src 'self' https:; "
       "frame-src https://www.youtube-nocookie.com https://www.youtube.com https://www.facebook.com; connect-src 'self' https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com; "
       "object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests")
# admin (Decap CMS) gets its own policy; every other path gets the strict one
os.makedirs(OUT + "/admin", exist_ok=True)
for f in os.listdir("admin_src"): shutil.copy("admin_src/" + f, OUT + "/admin/" + f)
open(OUT + "/admin/index.html", "w", encoding="utf-8").write(cms.ADMIN_HTML)
open(OUT + "/admin/config.yml", "w", encoding="utf-8").write(cms.admin_config(REPO))
if os.path.isdir("content/uploads"):
    shutil.copytree("content/uploads", OUT + "/img/uploads", dirs_exist_ok=True)
ADMIN_CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval'; style-src 'self' 'unsafe-inline'; "
             "img-src 'self' data: blob: https:; media-src 'self' blob: https:; font-src 'self' data:; "
             "connect-src 'self' https://api.github.com https://api.netlify.com https://raw.githubusercontent.com https://github.com; "
             "frame-src 'self'; object-src 'none'; base-uri 'self'")
strict = f"  Content-Security-Policy: {CSP}\n  Cross-Origin-Opener-Policy: same-origin\n"
site_rules = "/\n" + strict + "".join(f"/{d}/*\n" + strict for d in sorted(os.listdir(OUT)) if os.path.isdir(OUT + "/" + d) and d != "admin")
open(OUT + "/_headers", "w").write(
    "/*\n  Strict-Transport-Security: max-age=63072000; includeSubDomains; preload\n"
    "  X-Content-Type-Options: nosniff\n  X-Frame-Options: DENY\n"
    "  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=()\n"
    + site_rules + f"/admin/*\n  Content-Security-Policy: {ADMIN_CSP}\n  Cache-Control: no-cache\n"
    "/img/*\n  Cache-Control: public, max-age=2592000, immutable\n/fonts/*\n  Cache-Control: public, max-age=31536000, immutable\n/sw.js\n  Cache-Control: no-cache\n/manifest.webmanifest\n  Content-Type: application/manifest+json\n")
open(OUT + "/_redirects", "w").write("/index.html  /  301\n")
print("built", len(urls), "urls for", BASE)
