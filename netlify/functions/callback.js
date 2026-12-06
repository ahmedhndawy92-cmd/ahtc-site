// Finishes GitHub sign-in and hands the token to the /admin window (Decap CMS handshake).
exports.handler = async (event) => {
  const q = event.queryStringParameters || {};
  const cookie = (event.headers.cookie || "").split(/;\s*/).find((c) => c.startsWith("ahtc_oauth="));
  const saved = cookie ? cookie.split("=")[1] : "";
  let status = "error", content = { error: "sign-in failed" };
  if (!q.code || !q.state || q.state !== saved) {
    content = { error: "invalid state" };
  } else {
    try {
      const r = await fetch("https://github.com/login/oauth/access_token", {
        method: "POST",
        headers: { Accept: "application/json", "Content-Type": "application/json" },
        body: JSON.stringify({ client_id: process.env.GITHUB_CLIENT_ID, client_secret: process.env.GITHUB_CLIENT_SECRET, code: q.code }),
      });
      const j = await r.json();
      if (j.access_token) { status = "success"; content = { token: j.access_token, provider: "github" }; }
      else content = { error: j.error_description || j.error || "no token" };
    } catch (e) { content = { error: "token request failed" }; }
  }
  const host = event.headers["x-forwarded-host"] || event.headers.host;
  const msg = JSON.stringify(`authorization:github:${status}:${JSON.stringify(content)}`);
  const origin = JSON.stringify(`https://${host}`);
  const html = `<!doctype html><html><body><p>جارٍ تسجيل الدخول…</p><script>
(function(){var o=window.opener;if(!o){document.body.textContent="افتح لوحة التحكم من ahtc-eg.com/admin";return;}
function receive(e){if(e.origin!==${origin})return;window.removeEventListener("message",receive);o.postMessage(${msg},e.origin);setTimeout(function(){window.close()},300);}
window.addEventListener("message",receive);o.postMessage("authorizing:github",${origin});})();
</script></body></html>`;
  return {
    statusCode: 200,
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store",
      "Set-Cookie": "ahtc_oauth=; Path=/.netlify/functions; HttpOnly; Secure; SameSite=Lax; Max-Age=0" },
    body: html,
  };
};
