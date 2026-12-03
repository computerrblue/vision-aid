// CameraManager (phone): opens the back camera, grabs one JPEG frame, releases it
// (FR02, FR08, NFR04). Frames are only kept in memory and sent to our own server.

export class CameraError extends Error {
  constructor(code) { super(code); this.code = code; }
}

export class CameraManager {
  constructor({ mediaDevices = globalThis.navigator?.mediaDevices, video = null,
                makeCanvas = () => document.createElement("canvas") } = {}) {
    this.mediaDevices = mediaDevices;
    this.video = video;           // <video> element for the small preview
    this.makeCanvas = makeCanvas;
    this.stream = null;
  }

  get isOpen() { return this.stream !== null; }

  async start() {
    if (this.stream) return;
    if (!this.mediaDevices?.getUserMedia) throw new CameraError("camera_unavailable");
    try {
      this.stream = await this.mediaDevices.getUserMedia({
        video: { facingMode: "environment", width: { ideal: 1280 } }, audio: false,
      });
    } catch (err) {
      if (err && (err.name === "NotAllowedError" || err.name === "SecurityError")) {
        throw new CameraError("permission_denied_camera");
      }
      throw new CameraError("camera_unavailable");
    }
    if (this.video) {
      this.video.srcObject = this.stream;
      await this.video.play();
    }
  }

  // Returns a JPEG Blob of the current camera view.
  async captureJpeg(quality = 0.8) {
    await this.start();
    const v = this.video;
    const canvas = this.makeCanvas();
    canvas.width = v.videoWidth;
    canvas.height = v.videoHeight;
    canvas.getContext("2d").drawImage(v, 0, 0, canvas.width, canvas.height);
    return new Promise((resolve, reject) =>
      canvas.toBlob(b => (b ? resolve(b) : reject(new CameraError("camera_unavailable"))),
                    "image/jpeg", quality));
  }

  // FR08: stop every camera track so the camera light turns off.
  release() {
    if (this.stream) {
      this.stream.getTracks().forEach(t => t.stop());
      this.stream = null;
    }
    if (this.video) this.video.srcObject = null;
  }
}
