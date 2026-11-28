document.addEventListener("DOMContentLoaded", () => {
  const apiUrlInput = document.getElementById("apiUrl");
  const autoScanInput = document.getElementById("autoScan");
  const saveBtn = document.getElementById("saveBtn");
  const statusDiv = document.getElementById("status");

  // Load existing settings
  if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.sync) {
    chrome.storage.sync.get(["apiUrl", "autoScan"], (items) => {
      if (items.apiUrl) apiUrlInput.value = items.apiUrl;
      if (items.autoScan) autoScanInput.checked = items.autoScan;
    });
  }

  saveBtn.addEventListener("click", () => {
    const apiUrl = apiUrlInput.value.trim() || "http://localhost:8000";
    const autoScan = autoScanInput.checked;

    if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.sync) {
      chrome.storage.sync.set({ apiUrl, autoScan }, () => {
        statusDiv.textContent = "Preferences saved successfully!";
        setTimeout(() => { statusDiv.textContent = ""; }, 2500);
      });
    } else {
      statusDiv.textContent = "Preferences saved (local preview mode).";
    }
  });
});

