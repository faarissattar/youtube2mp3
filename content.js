// Runs on yt2mp3.gs — fills URL, clicks Convert, then clicks Download

(async () => {
  const { pendingYouTubeURL } = await chrome.storage.local.get("pendingYouTubeURL");
  if (!pendingYouTubeURL) return;
  await chrome.storage.local.remove("pendingYouTubeURL");

  function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

  function waitForElement(selectors, timeout = 20000) {
    const list = Array.isArray(selectors) ? selectors : [selectors];
    return new Promise((resolve, reject) => {
      function check() {
        for (const sel of list) {
          const el = document.querySelector(sel);
          if (el) return el;
        }
        // Also check by button text
        for (const sel of list) {
          const match = [...document.querySelectorAll("button, a, input[type='submit']")]
            .find(el => (el.textContent || el.value || "").trim().toLowerCase() === sel.toLowerCase());
          if (match) return match;
        }
        return null;
      }

      const found = check();
      if (found) return resolve(found);

      const observer = new MutationObserver(() => {
        const el = check();
        if (el) { observer.disconnect(); resolve(el); }
      });
      observer.observe(document.body, { childList: true, subtree: true });
      setTimeout(() => { observer.disconnect(); reject(new Error("Timeout: " + list[0])); }, timeout);
    });
  }

  try {
    await sleep(1000);

    // ── 1. Fill the URL input ────────────────────────────────────────────────
    const input = await waitForElement([
      "input[placeholder*='video URL' i]",
      "input[placeholder*='Insert' i]",
      "input[placeholder*='youtube' i]",
      "input[placeholder*='url' i]",
      "input[type='url']",
      "input[type='text']",
    ]);

    const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, "value").set;
    nativeSetter.call(input, pendingYouTubeURL);
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));

    await sleep(300);

    // ── 2. Click Convert ─────────────────────────────────────────────────────
    const convertBtn = await waitForElement(["Convert", "convert"]);
    convertBtn.click();

    // ── 3. Wait for Download link, send URL to background for silent save ────
    const downloadBtn = await waitForElement(["Download", "download"], 30000);
    await sleep(300);

    const href = downloadBtn.href
      || downloadBtn.closest("a")?.href
      || downloadBtn.querySelector("a")?.href;

    if (href) {
      chrome.runtime.sendMessage({ type: "download", url: href });
    } else {
      downloadBtn.click(); // fallback if no direct href
    }

  } catch (err) {
    console.warn("[YouTube→MP3]", err.message);
  }
})();