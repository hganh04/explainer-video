// Mix audio and render both aspects: node projects/linh-execute/render.mjs [--mix-only]
// Run build_audio.py first. Output lands in out/. --mix-only puts a new mix on the films already rendered.
import path from "node:path";
import fs from "node:fs";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { resolvePythonBin } from "../../core/render/server.mjs";
import { renderExplainer } from "../../core/render/render-video.mjs";

const here = path.dirname(fileURLToPath(import.meta.url)), out = (f) => path.join(here, "out", f);
const { default: { dur: duration } } = await import("./timeline.js");
const films = [["9:16", "doc"], ["16:9", "ngang"]].map(([aspect, name]) => [aspect, out(`linh-execute-${name}.mp4`)]);

execFileSync(resolvePythonBin(), [path.join(here, "sound_mix.py")], { stdio: "inherit" });

if (process.argv.includes("--mix-only")) {
  for (const [, mp4] of films) {
    const tmp = mp4.replace(".mp4", ".tmp.mp4");
    execFileSync("ffmpeg", ["-v", "error", "-y", "-i", mp4, "-i", out("mix.wav"), "-map", "0:v", "-map", "1:a",
      "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", tmp]);
    fs.renameSync(tmp, mp4);
  }
} else {
  await Promise.all(films.map(([aspect, outMp4]) =>
    renderExplainer({ target: path.join(here, "index.html"), aspect, fps: 30, duration, outMp4, audioPath: out("mix.wav") })));
}
console.log("done", duration);
