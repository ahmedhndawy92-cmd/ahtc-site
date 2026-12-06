# Side "about Dr. Ahmed" panel that slides in from the right edge.
SLIDES = [
    ("/img/ahmed-4x6.jpg", "حامي حِمى المستثمرين", "د. أحمد هنداوي، محاسب قانوني وخبير ضرائب"),
    ("/img/ahmed-office.jpg", "شغّال مع أصحاب الشغل من 2013", "ضرايب، ومحاسبة، وتأسيس شركات، واستشارات"),
    ("/img/ahmed-4x6.jpg", "مراقب شركات مساهمة", "ومعتمد لدى الهيئة العامة للرقابة المالية"),
    ("/img/ahmed-office.jpg", "ماجستير في الضرائب", "ودراسات عليا في المحاسبة"),
    ("/img/ahmed-4x6.jpg", "عضو الجمعيات المهنية", "جمعية المحاسبين والمراجعين المصرية، والجمعية المصرية للضرائب"),
    ("/img/ahmed-tv.jpg|center 58%", "ضيف على القنوات الفضائية", "بيشرح الضرايب للناس بالعربي البسيط"),
]

def promo_html(wa_link):
    slides = "".join(
        f'<figure class="pr-s{" on" if i == 0 else ""}" data-i="{i}"><img src="{img.split("|")[0]}" alt=""{(" style=\"object-position:" + img.split("|")[1] + "\"") if "|" in img else ""} decoding="async">'
        f'<figcaption><b>{h}</b><span>{s}</span></figcaption></figure>'
        for i, (img, h, s) in enumerate(SLIDES))
    dots = "".join(f'<button type="button" class="pr-d{" on" if i == 0 else ""}" data-i="{i}" aria-label="الشريحة {i+1}"></button>' for i in range(len(SLIDES)))
    return f'''<aside class="promo" id="promo" aria-label="تعرّف على د. أحمد هنداوي" hidden>
<button type="button" class="pr-x" aria-label="إغلاق">×</button>
<div class="pr-stage">{slides}</div>
<div class="pr-dots">{dots}</div>
<div class="pr-act"><a class="pr-wa" href="{wa_link}" rel="nofollow">كلّمنا على واتساب</a><a class="pr-more" href="/about/">اعرف أكتر</a></div>
</aside>
<button type="button" class="promo-tab" id="promoTab" hidden aria-controls="promo">حامي حِمى المستثمرين</button>'''

PROMO_CSS = """
.promo{position:fixed;right:0;top:150px;z-index:70;width:330px;background:#000;color:#fff;border-radius:14px 0 0 14px;box-shadow:-18px 20px 40px -18px rgba(0,0,0,.55);overflow:hidden;transform:translateX(105%);transition:transform .55s cubic-bezier(.2,.8,.2,1)}
.promo.show{transform:none}
.promo[hidden],.promo-tab[hidden]{display:none}
.promo::before{content:"";position:absolute;inset:0 0 auto 0;height:5px;background:var(--red)}
.pr-x{position:absolute;top:10px;left:10px;z-index:3;width:34px;height:34px;border-radius:50%;border:0;background:rgba(255,255,255,.14);color:#fff;font:700 22px/1 var(--body);cursor:pointer}
.pr-x:hover,.pr-x:focus-visible{background:var(--red)}
.pr-stage{position:relative;height:330px}
.pr-s{position:absolute;inset:0;margin:0;opacity:0;transition:opacity .6s}
.pr-s.on{opacity:1}
.pr-s img{width:100%;height:100%;object-fit:cover;object-position:center 18%}
.pr-s figcaption{position:absolute;inset:auto 0 0 0;padding:70px 20px 16px;background:linear-gradient(transparent,#000 62%)}
.pr-s b{display:block;font:400 30px/1.25 var(--display);margin-bottom:4px}
.pr-s[data-i="0"] b{font-size:36px;color:#fff;text-shadow:0 2px 0 var(--red)}
.pr-s span{display:block;font:500 14px/1.6 var(--body);color:#d6d8dc}
.pr-dots{display:flex;justify-content:center;gap:7px;padding:10px 0 4px}
.pr-d{width:8px;height:8px;border-radius:50%;border:0;padding:0;background:#555;cursor:pointer}
.pr-d.on{background:var(--red);width:22px;border-radius:5px}
.pr-act{display:flex;gap:8px;padding:10px 16px 16px}
.pr-act a{flex:1;text-align:center;text-decoration:none;font:700 14px var(--body);padding:10px 8px;border-radius:999px}
.pr-wa{background:var(--red);color:#fff}
.pr-more{border:1.5px solid #fff;color:#fff}
.pr-act a:hover,.pr-act a:focus-visible{filter:brightness(1.15)}
.promo-tab{position:fixed;right:0;top:220px;z-index:69;writing-mode:vertical-rl;background:var(--red);color:#fff;border:0;border-radius:10px 0 0 10px;padding:16px 9px;font:400 17px var(--display);cursor:pointer;box-shadow:-6px 8px 18px -8px rgba(0,0,0,.5)}
.promo-tab:hover,.promo-tab:focus-visible{background:#000}
@media (max-width:600px){
 .promo{top:auto;bottom:84px;width:min(300px,86vw)}
 .pr-stage{height:250px}
 .pr-s b{font-size:24px}.pr-s[data-i="0"] b{font-size:28px}
 .promo-tab{top:auto;bottom:150px;font-size:15px;padding:12px 7px}
}
@media (prefers-reduced-motion:reduce){.promo,.pr-s{transition:none}}
@media print{.promo,.promo-tab{display:none!important}}
"""

PROMO_JS = """<script>(function(){var p=document.getElementById('promo'),t=document.getElementById('promoTab');if(!p)return;
var ss=p.querySelectorAll('.pr-s'),ds=p.querySelectorAll('.pr-d'),i=0,timer=null,rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
function go(n){ss[i].classList.remove('on');ds[i].classList.remove('on');i=(n+ss.length)%ss.length;ss[i].classList.add('on');ds[i].classList.add('on');}
function play(){if(rm)return;stop();timer=setInterval(function(){go(i+1)},4500);}function stop(){clearInterval(timer);timer=null;}
function open(){t.hidden=true;p.hidden=false;requestAnimationFrame(function(){requestAnimationFrame(function(){p.classList.add('show')})});go(0);play();}
function close(){p.classList.remove('show');stop();setTimeout(function(){p.hidden=true;t.hidden=false;},rm?0:550);try{sessionStorage.setItem('ahtc_promo','1')}catch(e){}}
p.querySelector('.pr-x').onclick=function(){close();t.focus();};
ds.forEach(function(d){d.onclick=function(){go(+d.dataset.i);play();}});
p.addEventListener('mouseenter',stop);p.addEventListener('mouseleave',play);p.addEventListener('focusin',stop);
t.onclick=open;document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!p.hidden)close();});
var seen=false;try{seen=sessionStorage.getItem('ahtc_promo')}catch(e){}
if(seen){t.hidden=false;}else{setTimeout(open,3500);}})();</script>"""
