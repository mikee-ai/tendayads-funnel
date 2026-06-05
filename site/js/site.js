// Email-unlock flow.
// Configure your endpoint via a meta tag in the HTML head or by editing
// CAPTURE_ENDPOINT below. Anything that accepts a JSON {email, source}
// POST works: Formspree, ConvertKit, Mailchimp embedded forms with a
// proxy, your own /api/leads, etc.

const CAPTURE_ENDPOINT =
  document.querySelector('meta[name="capture-endpoint"]')?.content ||
  "/api/leads";

const form = document.getElementById("unlock-form");
const msg = document.getElementById("unlock-msg");
const zone = document.getElementById("download-zone");

const UNLOCK_KEY = "10dayads-unlocked";

function showDownload() {
  zone.classList.remove("hidden");
  zone.scrollIntoView({ behavior: "smooth", block: "start" });
}

if (localStorage.getItem(UNLOCK_KEY) === "1") {
  showDownload();
}

if (form) {
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = form.elements["email"].value.trim();
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      msg.textContent = "That email looks off — try again?";
      msg.style.color = "var(--red)";
      return;
    }
    msg.textContent = "Sending…";
    msg.style.color = "var(--muted)";
    try {
      const res = await fetch(CAPTURE_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          // Source = where the lead came from. Lets us segment by entry
          // point later (homepage vs course/* vs support, etc.). Form can
          // override via data-source="…" if needed.
          email,
          source: form.dataset.source || window.location.pathname || "/",
          ts: new Date().toISOString(),
        }),
      });
      // We treat any 2xx as success; if your endpoint returns a JSON
      // {ok:true} you can tighten this.
      if (!res.ok && res.status !== 0) {
        throw new Error(`HTTP ${res.status}`);
      }
    } catch (err) {
      // Soft-fail: still unlock locally; you can audit your inbox later.
      // (If a strict gate is required, comment this branch and `return;`)
      console.warn("capture failed, unlocking anyway:", err);
    }
    localStorage.setItem(UNLOCK_KEY, "1");
    msg.textContent = "Thanks. Your download is below.";
    msg.style.color = "var(--green)";
    form.reset();
    showDownload();
  });
}

// Smooth-scroll for in-page anchors
for (const a of document.querySelectorAll('a[href^="#"]')) {
  a.addEventListener("click", (e) => {
    const id = a.getAttribute("href").slice(1);
    const el = document.getElementById(id);
    if (!el) return;
    e.preventDefault();
    el.scrollIntoView({ behavior: "smooth", block: "start" });
  });
}
