/**
 * Busywallet AI platform adapter.
 * Windows uses a loopback companion. Android remains camera/detection-only
 * until a separately tested on-device inference runtime is added.
 */
const WINDOWS_ENGINE_ORIGIN = "http://127.0.0.1:8765";

export function getCapabilities() {
  const ua = navigator.userAgent || "";
  const platform = /Android/i.test(ua) ? "android" : /Windows/i.test(ua) ? "windows" : "other";
  return {
    platform,
    camera: Boolean(navigator.mediaDevices?.getUserMedia),
    webgpu: Boolean(navigator.gpu),
    webassembly: typeof WebAssembly !== "undefined",
    windowsLocalEngine: platform === "windows",
    androidBrowser: platform === "android",
  };
}

export async function connectWindowsEngine({ timeoutMs = 1800 } = {}) {
  if (getCapabilities().platform !== "windows") return { connected: false, reason: "windows_only" };
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(`${WINDOWS_ENGINE_ORIGIN}/health`, {
      method: "GET", mode: "cors", cache: "no-store", credentials: "omit",
      signal: controller.signal,
    });
    if (!response.ok) return { connected: false, reason: "service_unavailable" };
    const health = await response.json();
    if (health?.service !== "busywallet-local-engine" || health?.ready !== true) {
      return { connected: false, reason: "unrecognized_service" };
    }
    return {
      connected: true,
      serviceVersion: health.version || null,
      inferenceReady: health.inferenceReady === true,
      modelLicenseVerified: health.modelLicenseVerified === true,
      engine: health.engine || "local engine",
    };
  } catch (error) {
    return { connected: false, reason: error?.name === "AbortError" ? "timeout" : "not_installed_or_blocked" };
  } finally {
    clearTimeout(timeout);
  }
}

async function postJson(path, payload, token) {
  const response = await fetch(`${WINDOWS_ENGINE_ORIGIN}${path}`, {
    method: "POST",
    mode: "cors",
    credentials: "omit",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { "X-Busywallet-Token": token } : {}),
    },
    body: JSON.stringify(payload),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || `Engine request failed (${response.status}).`);
  return data;
}

export async function startWindowsSession(referenceDataUrl, consent) {
  if (getCapabilities().platform !== "windows") {
    throw new Error("The local companion currently runs on Windows only.");
  }
  if (consent !== true) throw new Error("Confirm you have permission to use this reference image.");
  const result = await postJson("/session", { consent: true, reference: referenceDataUrl });
  if (!result.token) throw new Error("The engine did not return a session token.");
  return result.token;
}

export async function processWindowsFrame(frameDataUrl, token) {
  if (!token) throw new Error("Start the face-swap session first.");
  return postJson("/frame", { frame: frameDataUrl }, token);
}

export async function stopWindowsSession(token) {
  if (!token) return;
  try { await postJson("/session/stop", {}, token); } catch (_) { /* local session expires automatically */ }
}
