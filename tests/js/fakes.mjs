// Fakes for browser APIs so the phone code can be tested with Node (node --test tests/js/).

export class FakeSynth {
  constructor() { this.queue = []; this.spoken = []; this.cancelled = 0; }
  speak(u) { this.queue.push(u.text); this.spoken.push(u.text); }
  cancel() { this.cancelled += 1; this.queue = []; }
}
export class FakeUtterance { constructor(text) { this.text = text; } }

export class FakeTrack { constructor() { this.stopped = false; } stop() { this.stopped = true; } }

export function fakeMediaDevices({ deny = false, missing = false } = {}) {
  const tracks = [new FakeTrack()];
  return {
    tracks,
    calls: 0,
    async getUserMedia() {
      this.calls += 1;
      if (deny) { const e = new Error("denied"); e.name = "NotAllowedError"; throw e; }
      if (missing) { const e = new Error("none"); e.name = "NotFoundError"; throw e; }
      return { getTracks: () => tracks };
    },
  };
}

export const fakeVideo = () => ({ srcObject: null, videoWidth: 640, videoHeight: 480, async play() {} });

export const fakeCanvas = () => ({
  getContext: () => ({ drawImage() {} }),
  toBlob: (cb, type) => cb({ type, size: 1234 }),
});

// SpeechRecognition that "hears" a phrase or fails with an error code.
export function fakeRecognition({ heard = "describe", error = null } = {}) {
  return class {
    start() {
      setTimeout(() => {
        if (error) { this.onerror?.({ error }); this.onend?.(); return; }
        this.onresult?.({ results: [[{ transcript: heard }]] });
        this.onend?.();
      }, 5);
    }
    stop() { this.onend?.(); }
    abort() { this.onerror?.({ error: "aborted" }); this.onend?.(); }
  };
}

// Minimal DOM: elements with textContent, classList, listeners.
export function fakeDocument() {
  const els = {};
  const make = id => ({
    id, textContent: "", listeners: {}, attrs: {},
    classList: { on: false, toggle(_c, v) { this.on = v; } },
    addEventListener(t, fn) { this.listeners[t] = fn; },
    setAttribute(k, v) { this.attrs[k] = v; },
    click() { return this.listeners.click?.(); },
    ...(id === "preview" ? fakeVideo() : {}),
  });
  for (const id of ["status", "indicator", "describe", "repeat", "stop", "help", "listen", "preview"]) {
    els[id] = make(id);
  }
  return {
    els, hidden: false, listeners: {},
    getElementById: id => els[id],
    createElement: () => fakeCanvas(),
    addEventListener(t, fn) { this.listeners[t] = fn; },
  };
}

// fetch that answers like our Flask server.
export function fakeFetch({ describeText = "I see a chair on the left.", command = "describe",
                            down = false } = {}) {
  const log = [];
  const fn = async (url, opts = {}) => {
    log.push(url);
    if (down) throw new TypeError("Failed to fetch");
    let body;
    if (url === "/api/messages") body = MESSAGES;
    else if (url === "/api/describe") body = { text: describeText, objects: ["chair"] };
    else if (url === "/api/command") body = command === "unknown"
      ? { command, text: MESSAGES.retry } : { command };
    return { json: async () => body };
  };
  fn.log = log;
  return fn;
}

export const MESSAGES = {
  welcome: "Vision Aid is ready.", help: "Say Describe, Repeat, Stop or Help.",
  nothing_to_repeat: "There is no description yet.", retry: "Sorry, I did not understand.",
  permission_explanation: "Vision Aid needs the camera.",
  errors: {
    permission_denied_camera: "Camera access was denied.",
    permission_denied_mic: "Microphone access was denied.",
    camera_unavailable: "The camera could not be opened.",
    recognition_unavailable: "Voice recognition is not available.",
    server_unavailable: "The Vision Aid server cannot be reached.",
    speech_unavailable: "Speech output is not available.",
  },
};

export const tick = (ms = 20) => new Promise(r => setTimeout(r, ms));
