// The one place the site's call to action is decided. The growth agent edits
// STAGE and the links when the app moves from list -> TestFlight -> App Store.
// growth/funnel.md explains each stage.
const CALI = {
  stage: "list",          // "list" | "testflight" | "appstore"
  testflight: "",         // public TestFlight link, when there is one
  appstore: "",           // App Store link, when approved
  supabase: "https://sbzuoqxgtbpobnrqqmhw.supabase.co",
  key: "sb_publishable_AfJEv5uIZmeB8Z4B7oQwqA_UxikNOB8",
};

// Where this visit came from: ?src=ig (set by our own links), else the referrer.
function caliSource() {
  let src = new URLSearchParams(location.search).get("src");
  try {
    if (src) sessionStorage.setItem("cali-src", src);
    else src = sessionStorage.getItem("cali-src");
  } catch (e) { /* private mode: fine */ }
  if (!src && document.referrer) {
    const r = document.referrer;
    src = /instagram/.test(r) ? "ig" : /tiktok/.test(r) ? "tt" : /pinterest|pin\.it/.test(r) ? "pin"
      : /google|bing|duckduckgo/.test(r) ? "search" : /calicare\.vercel\.app/.test(r) ? "" : "web";
  }
  return (src || "direct").slice(0, 40);
}

// Fills every [data-cta] block on the page for the current stage.
function caliCTA() {
  document.querySelectorAll("[data-cta]").forEach(box => {
    const big = CALI.stage === "appstore" && CALI.appstore ? { href: CALI.appstore, label: "Download on the App Store" }
      : CALI.stage === "testflight" && CALI.testflight ? { href: CALI.testflight, label: "Try it free on iPhone (TestFlight)" }
      : null;
    box.querySelector(".cta-download").hidden = !big;
    if (big) { const a = box.querySelector(".cta-download a"); a.href = big.href; a.textContent = big.label; }
    box.querySelector(".cta-list-intro").textContent = big
      ? "Or get one email when it's in the App Store."
      : "Cali Care is almost ready. Leave your email and we'll send one note when you can download it.";
    box.hidden = false;
  });
}

async function caliJoin(form) {
  const msg = form.querySelector(".cta-msg");
  const email = form.email.value.trim();
  if (form.website.value) return; // the hidden field only bots fill in
  if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) { msg.textContent = "That email doesn't look right. Try again?"; return; }
  form.querySelector("button").disabled = true;
  msg.textContent = "Saving…";
  try {
    const res = await fetch(CALI.supabase + "/rest/v1/waitlist", {
      method: "POST",
      headers: { apikey: CALI.key, "Content-Type": "application/json", Prefer: "return=minimal" },
      body: JSON.stringify({ email, source: caliSource(), page: location.pathname.slice(0, 60) }),
    });
    if (res.ok || res.status === 409) {
      form.replaceChildren(Object.assign(document.createElement("p"), { className: "lede", textContent: "You're on the list. We'll write once, when it's ready." }));
    } else throw new Error(res.status);
  } catch (e) {
    form.querySelector("button").disabled = false;
    msg.textContent = "Couldn't save that just now. Please try again in a minute.";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  caliCTA();
  document.querySelectorAll("form.cta-form").forEach(f => f.addEventListener("submit", e => { e.preventDefault(); caliJoin(f); }));
  // Keep ?src on links to our own funnel pages.
  const src = caliSource();
  document.querySelectorAll('a[href^="/get"]').forEach(a => { if (src !== "direct") a.search = "src=" + encodeURIComponent(src); });
});
