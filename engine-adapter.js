/**
 * Busywallet AI — inference adapter boundary.
 *
 * This module deliberately does not load a face-swap model or transmit frames.
 * It gives the web UI one stable interface for future Android and Windows
 * inference backends while keeping the current camera preview independent.
 *
 * Windows local-service contract (to be implemented separately):
 *   GET  http://127.0.0.1:8765/health
 *   POST http://127.0.0.1:8765/session
 *   POST http://127.0.0.1:8765/frame
 *   POST http://127.0.0.1:8765/session/stop
 *
 * The local service must bind to loopback only, enforce an origin/token check,
 * and use a model whose licence permits the intended use and distribution.
 */

const WINDOWS_ENGINE_ORIGIN = "http://127.0.0.1:8765";

export function getCapabilities() {
  return {
    platform: detectPlatform(),
    camera: Boolean(navigator.mediaDevices?.getUserMedia),
    webgpu: Boolean(navigator.gpu),
    webassembly: typeof WebAssembly !== "undefined",
    windowsLocalEngine: detectPlatform() === "windows",
    androidBrowser: detectPlatform() === "android",
  };
}

function detectPlatform() {
  const ua = navigator.userAgent || "";
  if (/Android/i.test(ua)) return "android";
  if (/Windows/i.test(ua)) return "windows";
  return "other";
}

/**
 * Checks whether the optional Windows companion service is installed and
 * reachable. This is a health check only; no camera or image data is sent.
 */
export async function connectWindowsEngine({ timeoutMs = 1800 } = {}) {
  if (detectPlatform() !== "windows") {
    return { connected: false, reason: "windows_only" };
  }

  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${WINDOWS_ENGINE_ORIGIN}/health`, {
      method: "GET",
      mode: "cors",
      cache: "no-store",
      credentials: "omit",
      signal: controller.signal,
    });

    if (!response.ok) {
      return { connected: false, reason: "service_unavailable" };
    }

    const health = await response.json();
    if (health?.service !== "busywallet-local-engine" || health?.ready !== true) {
      return { connected: false, reason: "unrecognized_service" };
    }

    return {
      connected: true,
      serviceVersion: typeof health.version === "string" ? health.version : null,
      inferenceReady: health.inferenceReady === true,
      modelLicenseVerified: health.modelLicenseVerified === true,
    };
  } catch (error) {
    return {
      connected: false,
      reason: error?.name === "AbortError" ? "timeout" : "not_installed_or_blocked",
    };
  } finally {
    clearTimeout(timeout);
  }
}

/**
 * Platform-neutral contract for future inference providers.
 * Implementations must reject processing unless consent is explicit.
 */
export function createInferenceAdapter(provider) {
  if (!provider || typeof provider.processFrame !== "function") {
    throw new TypeError("An inference provider with processFrame(frame) is required.");
  }

  let active = false;

  return {
    async getCapabilities() {
      return typeof provider.getCapabilities === "function"
        ? provider.getCapabilities()
        : { available: false };
    },

    async startSession({ consent, reference }) {
      if (consent !== true) throw new Error("Explicit consent is required.");
      if (typeof provider.startSession !== "function") {
        throw new Error("This inference provider is not configured.");
      }
      await provider.startSession({ consent, reference });
      active = true;
    },

    async processFrame(frame) {
      if (!active) throw new Error("No active inference session.");
      return provider.processFrame(frame);
    },

    async stopSession() {
      if (!active) return;
      active = false;
      if (typeof provider.stopSession === "function") {
        await provider.stopSession();
      }
    },
  };
}
