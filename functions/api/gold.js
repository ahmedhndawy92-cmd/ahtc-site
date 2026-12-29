// Cloudflare Pages Function: /api/gold
// يجلب سعر الذهب والفضة العالمي ويحوّله للجنيه المصري، ويحفظه 6 ساعات (يتحدث تلقائيًا يوميًا).
export async function onRequest(context) {
  const cache = caches.default;
  const key = new Request('https://ahtc-eg.com/__gold_cache_v1');
  const hit = await cache.match(key);
  if (hit) return hit;

  const get = async (u) => { const r = await fetch(u, { headers: { 'accept': 'application/json' } }); if (!r.ok) throw new Error(u); return r.json(); };
  try {
    const [xau, xag, fx] = await Promise.all([
      get('https://api.gold-api.com/price/XAU'),
      get('https://api.gold-api.com/price/XAG'),
      get('https://open.er-api.com/v6/latest/USD'),
    ]);
    const egp = fx.rates.EGP;
    const OZ = 31.1035;
    const p24 = (xau.price / OZ) * egp;
    const body = JSON.stringify({ p24, p21: p24 * 0.875, p18: p24 * 0.75, pS: (xag.price / OZ) * egp, usdEgp: egp, t: Date.now() });
    const res = new Response(body, { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'public, max-age=21600', 'access-control-allow-origin': '*' } });
    context.waitUntil(cache.put(key, res.clone()));
    return res;
  } catch (e) {
    return new Response(JSON.stringify({ error: 'unavailable' }), { status: 502, headers: { 'content-type': 'application/json' } });
  }
}
