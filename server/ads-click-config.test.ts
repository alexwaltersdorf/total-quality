import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { adsClickWebhook, validateAdsClickBuild } from "../shared/adsClickConfig";
import { registrarCliqueWhatsApp } from "../client/src/lib/adsClickTracker";

const endpoint = "https://collector.example.test/webhook/ads-whatsapp-click";
const enabled = { VITE_ADS_CLICK_TRACKING_MODE: "enabled", VITE_ADS_CLICK_WEBHOOK_URL: endpoint };

describe("attribution build contract", () => {
  it("rejects the silent-off regression when config is absent", () => {
    expect(() => validateAdsClickBuild({})).toThrow(/MODE/);
    expect(() => validateAdsClickBuild({ VITE_ADS_CLICK_WEBHOOK_URL: endpoint })).toThrow(/MODE/);
  });
  it("permits only a documented pause", () => {
    expect(() => validateAdsClickBuild({ VITE_ADS_CLICK_TRACKING_MODE: "paused" })).toThrow(/PAUSE_REASON/);
    expect(validateAdsClickBuild({ ...enabled, VITE_ADS_CLICK_TRACKING_MODE: "paused", ADS_CLICK_TRACKING_PAUSE_REASON: "Pending review" })).toBe("paused");
    expect(adsClickWebhook({ ...enabled, VITE_ADS_CLICK_TRACKING_MODE: "paused" })).toBeNull();
  });
  it("validates the production webhook contract", () => {
    expect(validateAdsClickBuild(enabled)).toBe("enabled");
    expect(adsClickWebhook(enabled)).toBe(endpoint);
  });
  it.each([
    "", "https://", "http://collector.example.test/webhook/ads-whatsapp-click",
    "https://user:password@collector.example.test/webhook/ads-whatsapp-click",
    endpoint + "?token=secret", endpoint + "#secret", " " + endpoint,
    "https://collector.example.test/webhook-test/ads-whatsapp-click",
  ])("rejects an invalid destination without exposing its value (%#)", (url) => {
    const config = { ...enabled, VITE_ADS_CLICK_WEBHOOK_URL: url };
    expect(adsClickWebhook(config)).toBeNull();
    expect(() => validateAdsClickBuild(config)).toThrow(/configure an HTTPS/);
    try { validateAdsClickBuild(config); } catch (error) {
      expect(String(error)).not.toMatch(/password|token=secret/);
    }
  });
});

describe("WhatsApp capture respects consent and queue outcome", () => {
  let consent: string | null;
  const beacon = vi.fn();
  beforeEach(() => {
    consent = "granted";
    beacon.mockReset().mockReturnValue(true);
    vi.stubEnv("VITE_ADS_CLICK_TRACKING_MODE", "enabled");
    vi.stubEnv("VITE_ADS_CLICK_WEBHOOK_URL", endpoint);
    vi.stubGlobal("window", {
      location: { href: "https://clinic.example.test/", search: "", pathname: "/" },
      localStorage: { getItem: () => consent },
    });
    vi.stubGlobal("document", { referrer: "" });
    vi.stubGlobal("sessionStorage", { getItem: () => null });
    vi.stubGlobal("navigator", { sendBeacon: beacon });
  });
  afterEach(() => { vi.unstubAllEnvs(); vi.unstubAllGlobals(); });
  it.each([null, "denied"])("does not send without marketing consent (%s)", (value) => {
    consent = value;
    expect(registrarCliqueWhatsApp("TQ-ABCDE", "test")).toBe(false);
    expect(beacon).not.toHaveBeenCalled();
  });
  it("does not send in paused mode, even with a destination", () => {
    vi.stubEnv("VITE_ADS_CLICK_TRACKING_MODE", "paused");
    expect(registrarCliqueWhatsApp("TQ-ABCDE", "test")).toBe(false);
    expect(beacon).not.toHaveBeenCalled();
  });
  it("returns queue acceptance, with the existing ADS-01 payload format", async () => {
    expect(registrarCliqueWhatsApp("TQ-ABCDE", "test")).toBe(true);
    expect(beacon).toHaveBeenCalledTimes(1);
    const [url, blob] = beacon.mock.calls[0];
    expect(url).toBe(endpoint);
    expect(blob.type).toBe("text/plain");
    expect(JSON.parse(await blob.text())).toMatchObject({ codigo: "TQ-ABCDE", source: "test" });
  });
  it("preserves the safe fallback on queue refusal or exception", () => {
    beacon.mockReturnValue(false);
    expect(registrarCliqueWhatsApp("TQ-ABCDE", "test")).toBe(false);
    beacon.mockImplementation(() => { throw new Error("simulated failure"); });
    expect(registrarCliqueWhatsApp("TQ-ABCDE", "test")).toBe(false);
  });
  it("rejects invalid codes before calling the transport", () => {
    expect(registrarCliqueWhatsApp("TQ-00O1I", "test")).toBe(false);
    expect(beacon).not.toHaveBeenCalled();
  });
  it("preserves the fallback when the browser has no beacon support", () => {
    vi.stubGlobal("navigator", {});
    expect(registrarCliqueWhatsApp("TQ-ABCDE", "test")).toBe(false);
  });
});

