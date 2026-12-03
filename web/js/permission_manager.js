// PermissionManager (phone): explains camera/microphone use once, before the first
// browser permission prompt, and remembers which features were denied (FR01).

export class PermissionManager {
  constructor({ storage = globalThis.sessionStorage } = {}) {
    this.storage = storage;
    this.cameraDenied = false;
    this.micDenied = false;
  }

  // True the first time in this session: the app should speak the explanation first.
  needsExplanation() {
    try {
      if (this.storage?.getItem("va_explained")) return false;
      this.storage?.setItem("va_explained", "1");
    } catch (_) { /* storage blocked: explain every time */ }
    return true;
  }

  markDenied(code) {
    if (code === "permission_denied_camera") this.cameraDenied = true;
    if (code === "permission_denied_mic") this.micDenied = true;
  }
}
