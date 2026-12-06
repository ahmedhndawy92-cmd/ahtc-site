# -*- coding: utf-8 -*-
import json
MANIFEST = {
 "name": "AHTC | د. أحمد هنداوي – أخبار وحاسبات ضريبية",
 "short_name": "AHTC",
 "description": "أخبار الضرائب المصرية، حاسبات ضريبية مجانية، مقالات وشروحات، وبوابة عملاء مكتب د. أحمد هنداوي.",
 "lang": "ar", "dir": "rtl", "start_url": "/?source=app", "scope": "/", "id": "/",
 "display": "standalone", "orientation": "portrait", "background_color": "#ffffff", "theme_color": "#c8102e",
 "categories": ["finance", "business", "news"],
 "icons": [
  {"src": "/img/app192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
  {"src": "/img/app512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
  {"src": "/img/app512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}],
 "shortcuts": [
  {"name": "حاسبة المرتب", "url": "/tools/#salary", "icons": [{"src": "/img/app192.png", "sizes": "192x192"}]},
  {"name": "أخبار الضرائب", "url": "/news/", "icons": [{"src": "/img/app192.png", "sizes": "192x192"}]},
  {"name": "التقويم الضريبي", "url": "/calendar/", "icons": [{"src": "/img/app192.png", "sizes": "192x192"}]},
  {"name": "بوابة العملاء", "url": "/portal/#login", "icons": [{"src": "/img/app192.png", "sizes": "192x192"}]}]
}
SW = r"""const V='ahtc-v1';
const CORE=['/','/offline/','/tools/','/calendar/','/glossary/','/img/logo.png','/img/app192.png','/fonts/Lalezar-Regular.woff2','/fonts/IBMPlexSansArabic-Regular.woff2','/fonts/IBMPlexSansArabic-Bold.woff2','/fonts/IBMPlexSansArabic-Medium.woff2'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>Promise.all(CORE.map(u=>c.add(u).catch(()=>{})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(V).then(x=>x.put(r,c));return res}).catch(()=>caches.match(r).then(m=>m||caches.match('/offline/'))));return}
 e.respondWith(caches.match(r).then(m=>m||fetch(r).then(res=>{if(res.ok){const c=res.clone();caches.open(V).then(x=>x.put(r,c))}return res})))});
"""
INSTALL_JS = """<script>(function(){if('serviceWorker'in navigator){window.addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})})}
var d,b=document.getElementById('app-install'),ios=/iphone|ipad|ipod/i.test(navigator.userAgent),st=window.matchMedia('(display-mode: standalone)').matches||navigator.standalone;
var seen=false;try{seen=localStorage.getItem('ahtc_ios_tip')==='1'}catch(e){}
if(!b||st)return;window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();d=e;b.hidden=false});
if(ios&&!seen){b.hidden=false}
b.addEventListener('click',function(){if(d){d.prompt();d=null;b.hidden=true}else if(ios){document.getElementById('ios-tip').hidden=false}});
var c=document.getElementById('ios-close');if(c)c.addEventListener('click',function(){document.getElementById('ios-tip').hidden=true;b.hidden=true;try{localStorage.setItem('ahtc_ios_tip','1')}catch(e){}})})();</script>"""
INSTALL_UI = """<button id="app-install" class="app-install" type="button" hidden><img src="/img/app192.png" alt="" width="28" height="28">ثبّت تطبيق AHTC</button>
<div id="ios-tip" class="ios-tip" hidden role="dialog" aria-label="تثبيت التطبيق على الآيفون"><b>تثبيت التطبيق على الآيفون</b><ol><li>افتح الموقع من <b>Safari</b></li><li>دوس على زرار المشاركة (المربع اللي طالع منه سهم)</li><li>اختار <b>«إضافة إلى الشاشة الرئيسية»</b></li></ol><button id="ios-close" type="button">تمام</button></div>"""
