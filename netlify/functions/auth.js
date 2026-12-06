// Starts GitHub sign-in for the /admin dashboard (Decap CMS).
const crypto = require("crypto");
exports.handler = async (event) => {
  const id = process.env.GITHUB_CLIENT_ID;
  if (!id) return { statusCode: 500, body: "GITHUB_CLIENT_ID is not set" };
  const host = event.headers["x-forwarded-host"] || event.headers.host;
  const state = crypto.randomBytes(16).toString("hex");
  const scope = (event.queryStringParameters && event.queryStringParameters.scope) || "public_repo,user";
  const url = "https://github.com/login/oauth/authorize?" + new URLSearchParams({
    client_id: id, redirect_uri: `https://${host}/.netlify/functions/callback`, scope, state,
  });
  return {
    statusCode: 302,
    headers: { Location: url, "Set-Cookie": `ahtc_oauth=${state}; Path=/.netlify/functions; HttpOnly; Secure; SameSite=Lax; Max-Age=600`, "Cache-Control": "no-store" },
    body: "",
  };
};
