const NOTIF_ID = "yt2mp3-progress";

chrome.runtime.onMessage.addListener((msg) => {
  if (msg.type !== "download") return;

  chrome.notifications.create(NOTIF_ID, {
    type: "progress",
    iconUrl: "icons/icon48.png",
    title: "Downloading MP3...",
    message: "Starting...",
    progress: 0,
  });

  const port = chrome.runtime.connectNative("com.yt2mp3.downloader");
  port.postMessage({ url: msg.url });

  port.onMessage.addListener((response) => {
    if (response.progress !== undefined) {
      chrome.notifications.update(NOTIF_ID, {
        progress: response.progress,
        message: `${response.progress}%`,
      });
      return;
    }

    port.disconnect();
    chrome.notifications.clear(NOTIF_ID);

    chrome.notifications.create({
      type: "basic",
      iconUrl: "icons/icon48.png",
      title: response.ok ? "Download complete ✓" : "Download failed",
      message: response.ok
        ? (response.filename || "Saved to ~/Desktop/beats_test")
        : (response.error || "Unknown error"),
    });
  });

  port.onDisconnect.addListener(() => {
    chrome.notifications.clear(NOTIF_ID);
    if (chrome.runtime.lastError) {
      console.warn("[YouTube→MP3] native host:", chrome.runtime.lastError.message);
    }
  });
});