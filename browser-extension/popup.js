const DEFAULT_API_URL = "http://localhost:8000";

let currentUrl = "";

document.addEventListener("DOMContentLoaded", async () => {
  const tabUrlDisplay = document.getElementById("tabUrlDisplay");
  const scanBtn = document.getElementById("scanBtn");
  const scanBtnText = document.getElementById("scanBtnText");
  const loadingSection = document.getElementById("loadingSection");
  const errorSection = document.getElementById("errorSection");
  const errorMsg = document.getElementById("errorMsg");
  const resultSection = document.getElementById("resultSection");
  const scoreNumber = document.getElementById("scoreNumber");
  const gaugePath = document.getElementById("gaugePath");
  const riskBadge = document.getElementById("riskBadge");
  const flagsList = document.getElementById("flagsList");
  const explanationText = document.getElementById("explanationText");
  const dashboardLink = document.getElementById("dashboardLink");

  // Load configured backend URL from chrome storage
  let apiUrl = DEFAULT_API_URL;
  if (typeof chrome !== "undefined" && chrome.storage && chrome.storage.sync) {
    const config = await chrome.storage.sync.get(["apiUrl", "autoScan"]);
    if (config.apiUrl) {
      apiUrl = config.apiUrl;
    }
  }

  // Get active tab URL
  if (typeof chrome !== "undefined" && chrome.tabs) {
    try {
      const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
      if (tab && tab.url) {
        currentUrl = tab.url;
        tabUrlDisplay.textContent = currentUrl;
      } else {
        tabUrlDisplay.textContent = "No active URL found.";
      }
    } catch (e) {
      tabUrlDisplay.textContent = "Unable to read active tab.";
    }
  } else {
    currentUrl = window.location.href;
    tabUrlDisplay.textContent = currentUrl;
  }

  // Trigger analysis function
  async function performScan() {
    if (!currentUrl || currentUrl.startsWith("chrome://") || currentUrl.startsWith("edge://")) {
      errorMsg.textContent = "Cannot analyze internal browser pages.";
      errorSection.classList.remove("hidden");
      return;
    }

    loadingSection.classList.remove("hidden");
    resultSection.classList.add("hidden");
    errorSection.classList.add("hidden");
    scanBtn.disabled = true;
    scanBtnText.textContent = "Scanning...";

    try {
      const response = await fetch(`${apiUrl}/api/analyze-url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: currentUrl })
      });

      if (!response.ok) {
        throw new Error(`Server returned HTTP ${response.status}`);
      }

      const data = await response.json();
      renderResults(data);
    } catch (err) {
      errorMsg.textContent = `Backend connection failed (${err.message}). Ensure TrustShield AI backend is running on ${apiUrl}.`;
      errorSection.classList.remove("hidden");
    } finally {
      loadingSection.classList.add("hidden");
      scanBtn.disabled = false;
      scanBtnText.textContent = "Re-analyze Page";
    }
  }

  function renderResults(data) {
    const score = data.risk_score || 0;
    const level = (data.risk_level || "low").toLowerCase();

    scoreNumber.textContent = score;

    // Update gauge SVG dasharray & color
    gaugePath.setAttribute("stroke-dasharray", `${score}, 100`);

    let strokeColor = "#10b981"; // green
    if (level === "medium") strokeColor = "#f59e0b"; // amber
    if (level === "high") strokeColor = "#f43f5e"; // rose/red
    gaugePath.style.stroke = strokeColor;

    // Update badge
    riskBadge.className = `risk-badge ${level}`;
    riskBadge.textContent = level === "high" ? "DANGER" : (level === "medium" ? "CAUTION" : "SAFE");

    // Populate flags
    flagsList.innerHTML = "";
    const flags = data.flags || [];
    if (flags.length > 0) {
      flags.forEach(flag => {
        const li = document.createElement("li");
        li.textContent = flag;
        flagsList.appendChild(li);
      });
    } else {
      const li = document.createElement("li");
      li.textContent = "No suspicious structural flags detected.";
      flagsList.appendChild(li);
    }

    // Explanation
    explanationText.textContent = data.explanation || "No explanation provided.";

    resultSection.classList.remove("hidden");
  }

  scanBtn.addEventListener("click", performScan);
});

