// Cloudflare Pages Function: /api/gold
// سعر الذهب والفضة العالمي محوّلًا للجنيه المصري، مع مصادر احتياطية، ويُحفظ 6 ساعات.
const H = { 'user-agent': 'Mozilla/5.0 (compatible; AHTC-zakat/1.0; +https://ahtc-eg.com)', 'accept': 'application/json' };
const OZ = 31.1035;

async function getJSON(url) {
  const r = await fetch(url, { headers: H, cf: { cacheTtl: 600 } });
  if (!r.ok) throw new Error(url + ' -> ' + r.status);
  return r.json();
}
async function first(list, errs) {
  for (const [name, fn] of list) {
    try { const v = await fn(); if (v > 0) return v; errs.push(name + ': empty'); }
    catch (e) { errs.push(name + ': ' + (e && e.message || e)); }
  }
  return 0;
}
const json = (obj, status = 200, maxAge = 0) => new Response(JSON.stringify(obj), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': maxAge ? `public, max-age=${maxAge}` : 'no-store', 'access-control-allow-origin': '*' }
});

export async function onRequest(context) {
  const errs = [];
  try {
    let cache = null, key = null;
    try { cache = caches.default; key = new Request('https://ahtc-eg.com/__gold_cache_v2'); const hit = await cache.match(key); if (hit) return hit; } catch (e) { cache = null; }

    const [xau, xag, egp] = await Promise.all([
      first([
        ['gold-api', async () => (await getJSON('https://api.gold-api.com/price/XAU')).price],
        ['xaus', async () => (await getJSON('https://xaus.com/api/v1/spot')).spot_usd_oz],
      ], errs),
      first([
        ['gold-api XAG', async () => (await getJSON('https://api.gold-api.com/price/XAG')).price],
      ], errs),
      first([
        ['er-api', async () => (await getJSON('https://open.er-api.com/v6/latest/USD')).rates.EGP],
        ['jsdelivr', async () => (await getJSON('https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json')).usd.egp],
      ], errs),
    ]);

    if (!(xau > 0 && egp > 0)) return json({ error: 'unavailable', details: errs }, 503);
    const p24 = xau / OZ * egp;
    const res = json({ p24, p21: p24 * 0.875, p18: p24 * 0.75, pS: xag > 0 ? xag / OZ * egp : 0, usdEgp: egp, xauUsd: xau, t: Date.now(), notes: errs }, 200, 21600);
    if (cache) context.waitUntil(cache.put(key, res.clone()));
    return res;
  } catch (e) {
    return json({ error: 'crash', message: String(e && e.message || e), details: errs }, 503);
  }
}
