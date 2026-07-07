// Background service worker for phishing URL detector extension

// API endpoint for prediction
const API_URL = 'http://localhost:8000/api/predict/';

// Cache for recent results to avoid repeated checks for same URL
const resultCache = new Map();
const CACHE_TTL = 5 * 60 * 1000; // 5 minutes

// Function to check if a URL is phishing
async function checkUrlPhishing(url) {
  try {
    // Check cache first
    const cached = resultCache.get(url);
    if (cached && Date.now() - cached.timestamp < CACHE_TTL) {
      return cached.result;
    }

    // Call API
    const response = await fetch(API_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ url: url }),
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }

    const data = await response.json();
    const result = {
      is_phishing: data.is_phishing,
      probability: data.phishing_probability,
      confidence: data.confidence
    };

    // Cache result
    resultCache.set(url, {
      result: result,
      timestamp: Date.now()
    });

    // Clean old cache entries (simple cleanup)
    if (resultCache.size > 100) {
      const oldestKey = [...resultCache.entries()]
        .sort((a, b) => a[1].timestamp - b[1].timestamp)[0][0];
      resultCache.delete(oldestKey);
    }

    return result;
  } catch (error) {
    console.error('Error checking URL:', error);
    // Return safe default on error
    return {
      is_phishing: false,
      probability: 0,
      confidence: 'Error',
      error: error.message
    };
  }
}

// Function to show badge and popup notification
async function updateTabBadge(tabId, url) {
  try {
    const result = await checkUrlPhishing(url);
    
    // Set badge text and color based on result
    let badgeText = '';
    let badgeColor = [0, 255, 0, 128]; // Green, semi-transparent (safe)
    
    if (result.error) {
      badgeText = '?';
      badgeColor = [128, 128, 128, 128]; // Gray
    } else if (result.is_phishing) {
      badgeText = '!';
      badgeColor = [255, 0, 0, 200]; // Red, more opaque
    } else {
      // Safe URL, show checkmark or nothing
      badgeText = '✓';
      badgeColor = [0, 200, 0, 150]; // Green
    }

    // Set badge
    await chrome.action.setBadgeText({
      tabId: tabId,
      text: badgeText
    });
    
    await chrome.action.setBadgeBackgroundColor({
      tabId: tabId,
      color: badgeColor
    });

    // Set tooltip
    let tooltip = 'Phishing URL Detector';
    if (!result.error) {
      tooltip += `\nStatus: ${result.is_phishing ? 'PHISHING' : 'SAFE'}\n`;
      tooltip += `Probability: ${(result.probability * 100).toFixed(1)}%\n`;
      tooltip += `Confidence: ${result.confidence}`;
    } else {
      tooltip += `\nError: ${result.error}`;
    }
    
    await chrome.action.setTitle({
      tabId: tabId,
      title: tooltip
    });

  } catch (error) {
    console.error('Error updating badge:', error);
  }
}

// Listen for tab updates
chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
  // Only act when tab is fully loaded and has a URL
  if (changeInfo.status === 'complete' && tab.url && tab.url.startsWith('http')) {
    updateTabBadge(tabId, tab.url).catch(console.error);
  }
});

// Listen for tab activation (when user switches tabs)
chrome.tabs.onActivated.addListener(async (activeInfo) => {
  try {
    const tab = await chrome.tabs.get(activeInfo.tabId);
    if (tab.url && tab.url.startsWith('http')) {
      await updateTabBadge(activeInfo.tabId, tab.url);
    }
  } catch (error) {
    console.error('Error on tab activated:', error);
  }
});

// Optional: Add a context menu item for manual checking
chrome.contextMenus.create({
  id: 'check-phishing',
  title: 'Check for phishing',
  contexts: ['page']
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === 'check-phishing' && tab.url) {
    await updateTabBadge(tab.id, tab.url);
  }
});

// Initialize badge for existing tabs when extension starts
chrome.tabs.query({}, (tabs) => {
  tabs.forEach(tab => {
    if (tab.url && tab.url.startsWith('http')) {
      updateTabBadge(tab.id, tab.url).catch(console.error);
    }
  });
});