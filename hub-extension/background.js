const BACKEND = "http://127.0.0.1:8000/connect";

async function sendCookie() {
  const c = await chrome.cookies.get({
    url: "https://hub.rgukt.ac.in",
    name: "hub_session",
  });
  if (!c) return { ok: false, reason: "not_logged_in" };
  try {
    const r = await fetch(BACKEND, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ cookie: `hub_session=${c.value}` }),
    });
    const data = await r.json();
    return { ok: data.ok === true, reason: data.ok ? "connected" : "server:" + (data.error || "?") };
  } catch (e) {
    return { ok: false, reason: "fetch_failed:" + e.message };
  }
}

chrome.cookies.onChanged.addListener((info) => {
  if (info.cookie.name === "hub_session" && !info.removed) sendCookie();
});

chrome.runtime.onMessage.addListener((msg, _s, reply) => {
  if (msg === "send") sendCookie().then(reply);
  return true;   // keep the channel open for the async reply
});