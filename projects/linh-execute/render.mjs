// Mix audio and render both aspects: node projects/linh-execute/render.mjs [--mix-only]
// Run build_audio.py first. Output lands in out/.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { startStaticServer, REPO_ROOT, resolvePythonBin } from "../../core/render/server.mjs";
import { launchHeadlessBrowser } from "../../core/render/browser.mjs";
import { renderExplainer } from "../../core/render/render-video.mjs";

const here = path.dirname(fileURLToPath(import.meta.url)), out = (f) => path.join(here, "out", f);
const target = path.join(here, "index.html");

const srv = await startStaticServer({ rootDir: REPO_ROOT }), browser = await launchHeadlessBrowser();
const page = await browser.newPage();
await page.goto(`${srv.baseUrl}/${path.relative(REPO_ROOT, target)}?capture=1`);
await page.waitForFunction(() => window.READY);
const { events, duration, bgm } = await page.evaluate(() => window.EXPLAINER_META);
await browser.close(); await srv.close();

// Call the mixer directly: its CLI delays the voice by 0.25 s, which would break lip sync.
const voice = fs.existsSync(out("voice.wav")) ? out("voice.wav") : null;
execFileSync(resolvePythonBin(), ["-c", `
import json, sys
a = json.loads(sys.argv[1]); sys.path.insert(0, a.pop("lib"))
from mix_master import build_master_mix
build_master_mix(voice_offset=0.0, **a)`, JSON.stringify({
  lib: path.join(REPO_ROOT, "core/audio"), duration, out_wav: out("mix.wav"), bgm_style: bgm, bgm_gain: 0.2, events, voice_path: voice,
})], { stdio: "inherit" });

if (!process.argv.includes("--mix-only"))
  await Promise.all([["9:16", "doc"], ["16:9", "ngang"]].map(([aspect, name]) =>
    renderExplainer({ target, aspect, fps: 30, duration, outMp4: out(`linh-execute-${name}.mp4`), audioPath: out("mix.wav") })));
console.log("done", duration);
