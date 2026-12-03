// T06/T07 (phone) - FR01, FR08, NFR04: camera opens, captures JPEG, releases; permission errors.
import { test } from "node:test";
import assert from "node:assert/strict";
import { CameraManager } from "../../web/js/camera_manager.js";
import { PermissionManager } from "../../web/js/permission_manager.js";
import { fakeMediaDevices, fakeVideo, fakeCanvas } from "./fakes.mjs";

const make = opts => {
  const md = fakeMediaDevices(opts);
  const cam = new CameraManager({ mediaDevices: md, video: fakeVideo(), makeCanvas: fakeCanvas });
  return { cam, md };
};

test("captures one JPEG frame", async () => {
  const { cam } = make();
  const blob = await cam.captureJpeg();
  assert.equal(blob.type, "image/jpeg");
  assert.ok(cam.isOpen);
});

test("camera is opened only once for many frames", async () => {
  const { cam, md } = make();
  for (let i = 0; i < 5; i++) await cam.captureJpeg();
  assert.equal(md.calls, 1);
});

test("release stops every track (camera light off)", async () => {
  const { cam, md } = make();
  await cam.captureJpeg();
  cam.release();
  assert.ok(md.tracks.every(t => t.stopped));
  assert.equal(cam.isOpen, false);
});

test("denied permission gives permission_denied_camera", async () => {
  const { cam } = make({ deny: true });
  await assert.rejects(cam.captureJpeg(), e => e.code === "permission_denied_camera");
});

test("no camera gives camera_unavailable", async () => {
  const { cam } = make({ missing: true });
  await assert.rejects(cam.captureJpeg(), e => e.code === "camera_unavailable");
  const none = new CameraManager({ mediaDevices: undefined, video: fakeVideo(), makeCanvas: fakeCanvas });
  await assert.rejects(none.captureJpeg(), e => e.code === "camera_unavailable");
});

test("permission explanation is given only once per session", () => {
  const store = new Map();
  const storage = { getItem: k => store.get(k) ?? null, setItem: (k, v) => store.set(k, v) };
  const p = new PermissionManager({ storage });
  assert.equal(p.needsExplanation(), true);
  assert.equal(p.needsExplanation(), false);
  p.markDenied("permission_denied_mic");
  assert.equal(p.micDenied, true);
  assert.equal(p.cameraDenied, false);
});
