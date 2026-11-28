// TrustShield AI - Chrome Manifest V3 Background Service Worker

const DEFAULT_API_URL = "http://localhost:8000";

chrome.runtime.onInstalled.addListener(() => {
  console.log("[TrustShield AI] Background service worker initialized.");
  chrome.storage.sync.set({
    apiUrl: DEFAULT_API_URL,
    autoScan: false,
    language: "en"
  });
});

// Update badge if needed
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  // Clear badge when switching tabs
  chrome.action.setBadgeText({ text: "" });
});

