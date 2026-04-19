const downloadBtn = document.getElementById("download-btn");
const statusEl = document.getElementById("status");

function extractVideoId(url) {
  try {
    const u = new URL(url);
    if ((u.hostname === "www.youtube.com" || u.hostname === "youtube.com") && u.searchParams.has("v")) {
      return u.searchParams.get("v");
    }
    if (u.hostname === "youtu.be" && u.pathname.length > 1) {
      return u.pathname.slice(1).split("?")[0];
    }
    if ((u.hostname === "www.youtube.com" || u.hostname === "youtube.com") && u.pathname.startsWith("/shorts/")) {
      return u.pathname.split("/shorts/")[1].split("/")[0];
    }
  } catch {}
  return null;
}

chrome.tabs.query({ active: true, currentWindow: true }, ([tab]) => {
  const url = tab?.url || "";
  const videoId = extractVideoId(url);

  if (!videoId) {
    statusEl.textContent = "Not a YouTube video.";
    return;
  }

  downloadBtn.disabled = false;

  downloadBtn.addEventListener("click", () => {
    chrome.runtime.sendMessage({ type: "download", url });
    downloadBtn.disabled = true;
    downloadBtn.textContent = "Downloading…";
    setTimeout(() => window.close(), 800);
  });
});