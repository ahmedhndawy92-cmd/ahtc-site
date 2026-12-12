// Cloudflare Pages Function: starts GitHub sign-in for the /admin dashboard (Decap CMS).
export async function onRequestGet({ request, env }) {
  const id = env.GITHUB_CLIENT_ID;
  if (!id) return new Response("GITHUB_CLIENT_ID is not set", { status: 500 });
  const url = new URL(request.url);
  const bytes = new Uint8Array(16); crypto.getRandomValues(bytes);
  const state = [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
  const scope = url.searchParams.get("scope") || "public_repo,user";
  const gh = "https://github.com/login/oauth/authorize?" + new URLSearchParams({
    client_id: id, redirect_uri: `https://${url.host}/api/callback`, scope, state,
  });
  return new Response("", { status: 302, headers: {
    Location: gh, "Cache-Control": "no-store",
    "Set-Cookie": `ahtc_oauth=${state}; Path=/api; HttpOnly; Secure; SameSite=Lax; Max-Age=600`,
  }});
}
