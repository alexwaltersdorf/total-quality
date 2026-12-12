/** Pure validation shared by Vite and the browser. Never log environment values. */
export interface AdsClickEnvironment {
  VITE_ADS_CLICK_TRACKING_MODE?: unknown;
  VITE_ADS_CLICK_WEBHOOK_URL?: unknown;
  ADS_CLICK_TRACKING_PAUSE_REASON?: unknown;
}

export function adsClickWebhook(env: AdsClickEnvironment): string | null {
  if (env.VITE_ADS_CLICK_TRACKING_MODE !== "enabled") return null;
  const raw = env.VITE_ADS_CLICK_WEBHOOK_URL;
  if (typeof raw !== "string" || raw !== raw.trim()) return null;
  try {
    const url = new URL(raw);
    if (url.protocol !== "https:" || url.username || url.password || url.search || url.hash) return null;
    if (url.pathname !== "/webhook/ads-whatsapp-click") return null;
    return url.href;
  } catch {
    return null;
  }
}

export function validateAdsClickBuild(env: AdsClickEnvironment): "enabled" | "paused" {
  const mode = env.VITE_ADS_CLICK_TRACKING_MODE;
  if (mode === "paused") {
    if (typeof env.ADS_CLICK_TRACKING_PAUSE_REASON !== "string" || !env.ADS_CLICK_TRACKING_PAUSE_REASON.trim()) {
      throw new Error("Attribution paused: ADS_CLICK_TRACKING_PAUSE_REASON is required.");
    }
    return mode;
  }
  if (mode !== "enabled") {
    throw new Error("Set VITE_ADS_CLICK_TRACKING_MODE explicitly to enabled or paused.");
  }
  if (!adsClickWebhook(env)) {
    throw new Error("Attribution enabled: configure an HTTPS VITE_ADS_CLICK_WEBHOOK_URL with /webhook/ads-whatsapp-click, without credentials, query or fragment.");
  }
  return mode;
}

