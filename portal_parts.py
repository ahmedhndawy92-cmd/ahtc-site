# -*- coding: utf-8 -*-
"""News-portal chrome: date bar, breaking ticker, sponsor marquee, news cards."""
from base import esc, FB, WA, PHONE1, TODAY
from news import NEWS, CATS, DEADLINES

AR_MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
def ar_date(iso):
    if not iso: return ""
    y, m, d = iso.split("-")
    return f"{int(d)} {AR_MONTHS[int(m)-1]} {y}"

def news_url(n): return f"/news/{n['slug']}/"

UTIL = f'''<div class="util"><div class="wrap util-in">
 <span class="today" id="today">{ar_date(TODAY)}</span>
 <nav class="util-links" aria-label="روابط سريعة"><a href="/portal/#register">حساب جديد</a><a href="/portal/#login">دخول العملاء</a><a href="/advertise/">أعلن معنا</a><a href="{FB}" rel="noopener">فيسبوك</a></nav>
</div></div>'''

_tick_items = [(t, u) for _, t, u in DEADLINES] + [(n["title"], news_url(n)) for n in NEWS[:6]]
_tick = "".join(f'<li><a href="{u}"{" rel=\"noopener\"" if u.startswith("http") else ""}>{esc(t)}</a></li>' for t, u in _tick_items)
TICKER = f'''<div class="ticker" role="region" aria-label="آخر الأخبار"><div class="wrap ticker-in">
 <b class="tk-label">عاجل</b>
 <div class="tk-view"><ul class="tk-track">{_tick}</ul><ul class="tk-track" aria-hidden="true">{_tick.replace('<a ', '<a tabindex="-1" ')}</ul></div>
 <span class="tk-count" id="countdown" data-deadline="2026-12-31">آخر موعد للتسوية: 31 ديسمبر</span>
</div></div>'''

# Sponsors: own brands + honest open slots. Real company logos go here only with their written OK.
SPONSORS = [("AHTC", "مكتب د. أحمد هنداوي", "/"), ("برنامج التحويل", "منشأة فردية ← شركة", "/tahweel/"),
            ("المجموعة الاستشارية", "للمحاسبة والضرائب", "/about/"), ("مكانك هنا", "اعرض شعار شركتك", "/advertise/"),
            ("بوابة العملاء", "تابع ملفك أونلاين", "/portal/#login"), ("مكانك هنا", "اعرض شعار شركتك", "/advertise/")]
_sp = "".join(f'<li><a class="sp{" open" if u=="/advertise/" else ""}" href="{u}"><b>{esc(a)}</b><small>{esc(b)}</small></a></li>' for a, b, u in SPONSORS)
MARQUEE = f'''<section class="partners" aria-label="شركاء ورعاة"><div class="wrap partners-in">
 <h2>شركاؤنا ورعاة المنصة</h2>
 <div class="mq"><ul class="mq-track">{_sp}</ul><ul class="mq-track" aria-hidden="true">{_sp.replace('<a ', '<a tabindex="-1" ')}</ul></div>
</div></section>'''

CLOCK_JS = '''<script>(function(){try{var d=new Date(),t=document.getElementById("today");if(t){var g=new Intl.DateTimeFormat("ar-EG",{weekday:"long",day:"numeric",month:"long",year:"numeric"}).format(d);var h=new Intl.DateTimeFormat("ar-EG-u-ca-islamic-umalqura",{day:"numeric",month:"long",year:"numeric"}).format(d);t.textContent=g+" · "+h;}
var c=document.getElementById("countdown");if(c){var dl=new Date(c.dataset.deadline+"T23:59:59+02:00"),n=Math.ceil((dl-d)/864e5);if(n>1)c.textContent="باقي "+n.toLocaleString("ar-EG")+" يوم على آخر موعد للتسوية";else if(n>=0)c.textContent="النهارده آخر يوم لطلبات التسوية";else c.hidden=true;}}catch(e){}})();</script>'''

def card(n, size=""):
    return (f'<a class="n-card {size}" href="{news_url(n)}"><span class="n-cat c-{n["cat"]}">{CATS[n["cat"]]}</span>'
            f'<h3>{esc(n["title"])}</h3>{"<p>"+esc(n["sum"])+"</p>" if size else ""}'
            f'<span class="n-meta"><time datetime="{n["date"]}">{ar_date(n["date"])}</time> · {esc(n["src"])}</span></a>')

def ad_slot(kind="wide"):
    if kind == "wide":
        return '''<aside class="ad ad-wide" aria-label="مساحة إعلانية"><span class="ad-tag">مساحة إعلانية</span>
<div><b>اعرض شركتك قدام أصحاب الأعمال والمستثمرين</b><p>بانر في أول الصفحة، برعاية قسم كامل، أو مكان ثابت في شريط الشركاء.</p></div>
<a class="btn sm light" href="/advertise/">احجز مكانك</a></aside>'''
    return '''<aside class="ad ad-box" aria-label="مساحة إعلانية"><span class="ad-tag">مساحة إعلانية</span>
<b>مكان إعلانك هنا</b><p>300 × 250</p><a class="textlink" href="/advertise/">اعرف الأسعار</a></aside>'''
