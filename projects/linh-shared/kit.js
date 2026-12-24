/** Shared look of the "Linh đi thực tập" series: palette, characters, props, subtitles and the scene engine. */
import { ExplainerStage } from "/core/runtime/stage.js";
import { TAU, Easing, clamp, spring } from "/core/runtime/motion.js";

/** @param TL timeline.js of the episode. @param opts { id, title, chapters: { sceneId: label } } */
export function episode(TL, { id, title, chapters }) {
const { dur: DUR, scenes: SC, lines: LN, envFps } = TL;
const ORDER = Object.keys(SC), chapterIds = Object.keys(chapters);
const st = new ExplainerStage({
  id, title, aspect: "9:16", duration: DUR, fps: 30, bg: "#E4572E",
  chapters: chapterIds.map((k, i) => ({ start: SC[k].s, end: i + 1 < chapterIds.length ? SC[chapterIds[i + 1]].s : DUR, title: chapters[k] })),
});
const c = st.ctx;
function mid(id, u) { return LN[id].s + (LN[id].e - LN[id].s) * u; }
// 0..1 mouth opening of a speaker at film time T, from the voice envelope
function talk(who, T) {
  for (const l of Object.values(LN)) if (l.who === who && T >= l.s && T < l.e) {
    const f = (T - l.s) * envFps, i = Math.floor(f);
    return 0.12 + 0.88 * ((l.env[i] ?? 0) * (1 - f + i) + (l.env[i + 1] ?? 0) * (f - i));
  }
  return 0;
}
const INK = "#1D2433", PAPER = "#FFFDF7", RED = "#E4572E", YEL = "#FFC93C", BLUE = "#BFE0EA",
  TEAL = "#0F6E6E", SKIN = "#F3C19B", SHADE = "#E2A57C";

// ---------- drawing helpers ----------
const at = (x, y, k, a, fn) => { c.save(); c.translate(x, y); c.rotate(a); c.scale(k, k); fn(); c.restore(); };
const pop = (t) => clamp(spring(t, { stiffness: 220, damping: 18 }), 0, 1.15);
function shape(d, fill, stroke, w = 5) {
  const p = typeof d === "string" ? new Path2D(d) : d;
  if (fill) { c.fillStyle = fill; c.fill(p); }
  if (stroke) { c.strokeStyle = stroke; c.lineWidth = w; c.stroke(p); }
}
function rect(x, y, w, h, r, fill, stroke, lw) {
  const p = new Path2D(); p.roundRect(x, y, w, h, r); shape(p, fill, stroke, lw);
}
function oval(x, y, rx, ry, fill, stroke, lw) {
  const p = new Path2D(); p.ellipse(x, y, rx, ry, 0, 0, TAU); shape(p, fill, stroke, lw);
}
const text = (s, x, y, size, o = {}) =>
  st.drawText(s, x, y, { size, color: INK, weight: 700, baseline: "middle", ...o });

// Pre-broken lines; words wrapped in *asterisks* get a marker highlight that sweeps with p.
function marked(lines, x, y, size, lh, p, o = {}) {
  lines.forEach((ln, i) => {
    const yy = y + i * lh;
    let xx = x;
    for (const part of ln.split(/(\*[^*]+\*)/).filter(Boolean)) {
      const hot = part[0] === "*", s = hot ? part.slice(1, -1) : part, weight = hot ? 800 : (o.weight ?? 500);
      c.save(); c.font = `normal ${weight} ${size.toFixed(1)}px Inter, sans-serif`;
      const w = c.measureText(s).width; c.restore();
      if (hot && p > 0) rect(xx - 10, yy - size * 0.62, (w + 20) * p, size * 1.22, 8, YEL);
      if (s.trim()) text(s, xx, yy, size, { ...o, weight });
      xx += w;
    }
  });
}
// Speech bubble with a tail pointing to (tx, ty)
function bubble(x, y, w, h, tx, ty, fill = PAPER) {
  if (tx > x + w) { // tail leaves from the right-hand side
    const cy = clamp(ty, y + 80, y + h - 80);
    shape(`M${x + w - 4} ${cy - 34}L${tx} ${ty}L${x + w - 4} ${cy + 34}Z`, fill);
    rect(x, y, w, h, 40, fill);
    return;
  }
  const bx = clamp(tx, x + 80, x + w - 80), by = ty > y ? y + h : y, side = ty > y ? -4 : 4;
  shape(`M${bx - 34} ${by + side}L${tx} ${ty}L${bx + 34} ${by + side}Z`, fill);
  rect(x, y, w, h, 40, fill);
}

// ---------- characters (origin = centre of the head) ----------
function eyes(mood, t, look = 0) {
  const blink = mood !== "shock" && Math.abs((t % 2.7) - 1.9) < 0.07;
  for (const x of [-42, 42]) {
    if (blink) { shape(`M${x - 13} 4h26`, null, INK, 6); continue; }
    if (mood === "happy") { shape(`M${x - 16} 8Q${x} -16 ${x + 16} 8`, null, INK, 7); continue; }
    if (mood === "shock") { oval(x, 0, 25, 27, "#fff", INK, 4); oval(x + look * 7, 2, 8, 9, INK); continue; }
    oval(x + look * 5, 2, 10, 12, INK);
  }
}
function mouth(mood, open = 0) {
  if (open > 0) { const h = 6 + 24 * open; oval(0, 60 + h * 0.3, mood === "shock" ? 20 : 25 - 6 * open, h, "#7A2A2A", INK, 4); }
  else if (mood === "shock") { oval(0, 66, 19, 25, "#7A2A2A", INK, 4); shape("M-10 81Q0 72 10 81Q0 92 -10 81Z", "#E98074"); }
  else if (mood === "happy") shape("M-30 50Q0 60 30 50Q24 86 0 86Q-24 86 -30 50Z", "#7A2A2A", INK, 4);
  else if (mood === "smile") shape("M-24 56Q0 74 24 56", null, INK, 6);
  else shape("M-18 62h36", null, INK, 6);
}
// outfit "due": the school polo, posed with armL / armR (see polo); otherwise the intern blazer
function linh(t, x, y, k, { mood = "smile", look = 0, tilt = 0, arm = null, say = 0, outfit = "intern", armL, armR } = {}) {
  at(x, y + Math.sin(t * 2.2) * 4, k, 0, () => {
    if (outfit === "due") polo(SKIN, SHADE, armL, armR, 0.94);
    else { // body: mustard blazer, white shirt, intern lanyard
    shape("M-215 520Q-226 230 -150 186L-48 150H48L150 186Q226 230 215 520Z", YEL);
    shape("M-52 146L0 262L52 146Z", "#fff");
    shape("M-52 146L-92 170L-58 214L-74 236L0 330L74 236L58 214L92 170L52 146L0 262Z", "#EFAE1B");
    shape("M-30 92V150Q0 182 30 150V92Z", SHADE);
    shape("M-44 158Q-30 300 0 338Q30 300 44 158", null, TEAL, 9);
    rect(-43, 336, 86, 104, 10, "#fff", TEAL, 6);
    oval(0, 368, 14, 14, SKIN); rect(-24, 392, 48, 8, 4, INK); rect(-24, 410, 34, 7, 3, "#A8B0BA");
    }
    if (arm) arm();
    c.save(); c.rotate(tilt);
    // back hair, face, fringe
    shape("M-134 96Q-160 -40 -110 -112Q-60 -166 0 -164Q60 -166 110 -112Q160 -40 134 96Q118 116 84 104H-84Q-118 116 -134 96Z", INK);
    shape("M-100 -40Q-104 60 -62 98Q0 138 62 98Q104 60 100 -40Q60 -110 0 -110Q-60 -110 -100 -40Z", SKIN);
    shape("M-112 -4Q-116 -104 -30 -134Q60 -150 104 -84Q118 -50 112 -4Q92 -34 84 -66Q30 -44 -30 -84Q-52 -44 -92 -40Q-104 -24 -112 -4Z", INK);
    shape("M-72 -110Q-40 -138 6 -138", null, "#46516A", 9);
    oval(-68, 42, 17, 11, "#EE9A80"); oval(68, 42, 17, 11, "#EE9A80");
    eyes(mood, t, look); mouth(mood, say);
    shape("M-4 26Q4 36 8 26", null, SHADE, 5);
    if (mood === "shock") {
      shape("M-66 -46L-26 -56M66 -46L26 -56", null, INK, 7);
      shape("M118 -96Q98 -62 118 -52Q138 -62 118 -96Z", "#8FD3F0", INK, 4);
    }
    c.restore();
    if (outfit === "due") limbs(SKIN, SHADE, armL, armR, 0.94, true);
  });
}
function client(t, x, y, k, mood = "happy", say = 0) {
  at(x, y + Math.sin(t * 2 + 1) * 4, k, 0, () => {
    shape("M-225 520Q-236 226 -150 184L-50 152H50L150 184Q236 226 225 520Z", "#F1E4CB");
    shape("M-54 148L0 236L54 148L84 172L28 262L0 236L-28 262L-84 172Z", "#D9C6A0");
    shape("M-34 92V152Q0 190 34 152V92Z", "#CF9468");
    oval(-108, 8, 17, 25, "#CF9468"); oval(108, 8, 17, 25, "#CF9468");
    shape("M-104 -50Q-106 74 -58 106Q0 136 58 106Q106 74 104 -50Q60 -120 0 -120Q-60 -120 -104 -50Z", "#E3AD82");
    shape("M-112 -14Q-126 -112 -50 -138Q40 -160 96 -108Q120 -74 112 -14Q98 -30 94 -62Q20 -92 -60 -72Q-92 -60 -96 -24Z", "#3B2F2F");
    shape("M-62 -34Q-42 -46 -22 -36M22 -36Q42 -46 62 -34", null, "#3B2F2F", 8);
    shape("M-4 24Q4 36 10 24", null, "#B97E54", 5);
    eyes(mood, t); mouth(mood, say);
    shape("M-36 48Q-18 30 0 42Q18 30 36 48Q16 54 0 50Q-16 54 -36 48Z", "#3B2F2F");
  });
}
function hand(x, y, skin = SKIN) { oval(x, y, 40, 34, skin); for (const i of [0, 1, 2]) rect(x - 44, y - 30 + i * 21, 38, 17, 8, skin, SHADE, 3); }

function contract(x, y, w, a, t) {
  at(x, y, w / 420, a, () => {
    rect(12, 14, 420, 540, 10, "#1D243333"); rect(0, 0, 420, 540, 10, PAPER);
    text("AGREEMENT", 210, 62, 38, { align: "center", weight: 800 });
    for (let i = 0; i < 7; i++) rect(46, 116 + i * 34, [328, 300, 328, 250, 328, 310, 190][i], 9, 4, "#D5D3CB");
    const g = 0.5 + 0.5 * Math.sin(t * 6);
    c.save(); c.setLineDash([14, 10]); rect(40, 386, 340, 116, 14, `rgba(228,87,46,${0.08 + 0.12 * g})`, RED, 6); c.restore();
    text("Chưa có chữ ký", 210, 444, 34, { align: "center", color: "#B93A16", weight: 800 });
  });
}

// ---------- shared pieces ----------
const on = (T, t0, d = 0.45) => Easing.easeOutCubic(clamp((T - t0) / d));
const fade = (a, fn) => { if (a <= 0) return; c.save(); c.globalAlpha *= a; fn(); c.restore(); };
const popIn = (T, t0, x, y, fn) => { const p = pop(T - t0); if (T > t0 && p > 0) at(x, y, p, 0, () => { c.translate(-x, -y); fn(); }); };
const SIG = "M40 -70C10 60 50 50 110 10S180 -40 170 20S250 -50 250 20S330 -130 330 -60S340 60 390 0S480 -20 540 -30";
const sigPath = document.createElementNS("http://www.w3.org/2000/svg", "path");
sigPath.setAttribute("d", SIG);
const SIGLEN = sigPath.getTotalLength();
function sign(x, y, k, p) {
  if (p <= 0) return;
  at(x, y, k, 0, () => { c.setLineDash([SIGLEN * p, 4000]); shape(SIG, null, "#1F3FA8", 11); });
}
function pen(x, y, k) {
  at(x, y, k, 0.6, () => {
    shape("M0 0L-20 -52H20Z", "#D9D4C6"); shape("M0 0L-7 -18H7Z", INK);
    rect(-22, -270, 44, 220, 8, INK); rect(-22, -96, 44, 16, 0, RED);
  });
}
function receipt(x, y, k) {
  at(x, y, k, 0.02, () => {
    rect(-310, -76, 620, 152, 30, PAPER);
    oval(-236, 0, 42, 42, "#2E9E5B"); shape("M-256 0L-241 16L-214 -16", null, "#fff", 10);
    text("Đã chuyển khoản", -172, -28, 32, { color: "#5C6675", weight: 600 });
    text("2.000.000.000 ₫", -172, 24, 50, { weight: 800 });
  });
}
function office(x, y, w, h) {
  rect(x, y, w, h, 14, "#E9F6FA");
  c.save(); const clip = new Path2D(); clip.rect(x, y, w, h); c.clip(clip);
  [[0, .45], [.13, .62], [.3, .38], [.44, .7], [.6, .5], [.76, .8], [.9, .55]].forEach(([u, v]) =>
    rect(x + u * w, y + h * (1 - v), w * .13, h, 0, "#CBE3EA"));
  c.restore();
  rect(x, y, w, h, 14, null, "#fff", 18); rect(x + w / 2 - 7, y, 14, h, 0, "#fff");
}
function mailHead(x, y, w, when) {
  oval(x + 92, y + 88, 42, 42, RED); text("S", x + 92, y + 90, 44, { align: "center", color: "#fff", weight: 800, decorative: true });
  text("Sếp", x + 156, y + 70, 40, { weight: 800 });
  text(when, x + 156, y + 114, 30, { color: "#5C6675", weight: 500 });
  rect(x + 50, y + 156, w - 100, 3, 0, "#E4E1D8");
}
function card(x, y, w, h) { rect(x + 10, y + 14, w, h, 28, "#1D243322"); rect(x, y, w, h, 28, PAPER); }

// Subtitle: "|" splits a line into phrases shown one after another
function subtitle(T) {
  const l = Object.values(LN).find((l) => l.cap && T >= l.s && T < l.e + 0.25);
  if (!l) return;
  const parts = l.cap.split("|").map((s) => s.trim()), total = parts.join("").length;
  let u = clamp((T - l.s) / (l.e - l.s), 0, 0.9999) * total, i = 0;
  while (i < parts.length - 1 && u >= parts[i].length) u -= parts[i++].length;
  const P = st.isPortrait, size = P ? 46 : 42, maxW = P ? 860 : 1500;
  c.save(); c.font = `normal 700 ${size}px Inter, sans-serif`;
  const rows = [""];
  for (const w of parts[i].split(" ")) {
    const next = (rows.at(-1) + " " + w).trim();
    if (c.measureText(next).width > maxW) rows.push(w); else rows[rows.length - 1] = next;
  }
  // Balance two-row captions so the second row is never a lone word
  if (rows.length === 2) {
    const ws = parts[i].split(" "); let best = Infinity;
    for (let k = 1; k < ws.length; k++) {
      const a = ws.slice(0, k).join(" "), b = ws.slice(k).join(" "), m = Math.max(c.measureText(a).width, c.measureText(b).width);
      if (m < best) { best = m; rows[0] = a; rows[1] = b; }
    }
  }
  const w = Math.max(...rows.map((r) => c.measureText(r).width)) + 64, lh = size * 1.28, h = rows.length * lh + 30;
  c.restore();
  const cy = P ? 1655 : 985;
  rect(st.W / 2 - w / 2, cy - h / 2, w, h, 22, "#1D2433F2");
  rows.forEach((r, k) => text(r, st.W / 2, cy + (k - (rows.length - 1) / 2) * lh + 2, size, { align: "center", color: "#fff", role: "caption" }));
}


// Opposing counsel: bun, glasses, plum suit
function opp(t, x, y, k, { mood = "smile", look = 0, tilt = 0, say = 0 } = {}) {
  at(x, y + Math.sin(t * 1.9 + 2) * 4, k, 0, () => {
    shape("M-212 520Q-222 230 -146 184L-48 150H48L146 184Q222 230 212 520Z", "#6B2D5C");
    shape("M-50 148L0 280L50 148Z", "#fff");
    shape("M-50 148L-96 170L-60 226L-78 250L0 380L78 250L60 226L96 170L50 148L0 280Z", "#54214A");
    shape("M-30 92V150Q0 182 30 150V92Z", "#D99F78");
    c.save(); c.rotate(tilt);
    oval(0, -178, 56, 48, "#7A4A2B"); shape("M-30 -196Q0 -214 26 -200", null, "#9A6642", 8);
    shape("M-118 30Q-140 -150 0 -154Q140 -150 118 30L98 40V-30H-98V40Z", "#7A4A2B");
    shape("M-98 -44Q-102 62 -58 100Q0 140 58 100Q102 62 98 -44Q56 -106 0 -106Q-56 -106 -98 -44Z", "#EDB48C");
    shape("M-108 -20Q-112 -128 6 -136Q112 -128 108 -20Q96 -72 30 -92Q-60 -92 -108 -20Z", "#7A4A2B");
    oval(-108, 52, 9, 13, YEL); oval(108, 52, 9, 13, YEL);
    shape("M-68 -36Q-46 -52 -20 -34M20 -40Q46 -58 70 -44", null, "#5A3520", 7);
    eyes(mood, t, look);
    for (const g of [-42, 42]) rect(g - 34, -26, 68, 56, 20, "#ffffff22", INK, 6);
    shape("M-8 -4Q0 -12 8 -4", null, INK, 6);
    shape("M-3 28Q5 40 10 28", null, "#C98B62", 5);
    if (say > 0) mouth(mood, say); else shape("M-24 62Q6 74 30 52", null, "#A8324A", 8); // a one-sided smile
    c.restore();
  });
}
// ---------- the DUE students: white polo, orange sleeves, green cuffs, blue collar and placket ----------
const DUE = { orange: "#F47A20", green: "#0E9F4F", blue: "#2B3F9B", deep: "#0B5CAD" };
function dueLogo(x, y, k, big = false) {
  at(x, y, k, 0, () => {
    shape("M0 -128L98 -84V58Q98 78 80 88L0 128L-80 88Q-98 78 -98 58V-84Z", "#fff", "#5B7DB8", big ? 5 : 7);
    [["D", -52, "#F05A1A"], ["U", 1, "#0A8A3C"], ["E", 51, "#1F4FA3"]].forEach(([s, dx, color]) => text(s, dx, -8, 72, { align: "center", color, weight: 900, decorative: true }));
    if (big) text("SINCE 1975", 0, 42, 17, { align: "center", color: "#1F4FA3", weight: 700, decorative: true });
    else rect(-34, 36, 68, 7, 3, "#5B7DB8");
  });
}
// Arms are [upper angle, fore angle, 1 = in front of the head, forearm length], 90 degrees = straight down; the left
// arm is mirrored.
const ARM = { down: [84, 92], fist: [68, -80, 1, 212], cheer: [98, -88, 1, 200], salute: [-28, -125, 1, 193], hold: [70, 168] };
function limbs(skin, shade, armL = "down", armR = "down", w = 1, front = false) {
  for (const [name, m] of [[armL, -1], [armR, 1]]) {
    const [u, f, over, len = 172] = typeof name === "string" ? ARM[name] : name;
    if (!!over !== front) continue;
    c.save(); c.scale(m, 1); c.lineCap = "round";
    const r = (d) => (d * Math.PI) / 180, sx = 138 * w, sy = 236, ex = sx + 158 * Math.cos(r(u)), ey = sy + 158 * Math.sin(r(u)),
      hx = ex + len * Math.cos(r(f)), hy = ey + len * Math.sin(r(f)), px = (d) => sx + d * Math.cos(r(u)), py = (d) => sy + d * Math.sin(r(u));
    shape(`M${px(90)} ${py(90)}L${ex} ${ey}L${hx} ${hy}`, null, skin, 56);
    if (name === "salute") at(hx, hy, 1, r(f) - 0.25, () => { rect(-22, -26, 118, 48, 22, skin); rect(-6, 10, 62, 22, 11, skin, shade, 3); });
    else if (name === "fist" || name === "cheer") at(hx, hy, 1, 0, () => { rect(-44, -52, 88, 84, 32, skin); for (const i of [-1, 0, 1]) shape(`M${i * 20 - 2} -46V-14`, null, shade, 5); rect(-46, -14, 62, 28, 14, skin, shade, 4); });
    else oval(hx, hy, 34, 34, skin);
    shape(`M${sx} ${sy}L${px(96)} ${py(96)}`, null, DUE.orange, 104);
    c.lineCap = "butt"; shape(`M${px(112)} ${py(112)}L${px(148)} ${py(148)}`, null, DUE.green, 106);
    shape(`M${px(90)} ${py(90)}L${px(118)} ${py(118)}`, null, DUE.orange, 104);
    c.restore();
  }
}
function polo(skin, shade, armL, armR, w = 1) {
  limbs(skin, shade, armL, armR, w);
  c.save(); c.scale(w, 1);
  rect(-150, 560, 300, 420, 0, "#262B3A");
  shape("M-52 150Q-120 166 -156 214Q-128 262 -146 350L-156 610H156L146 350Q128 262 156 214Q120 166 52 150Z", "#fff");
  shape("M156 610L146 350Q138 306 137 280Q120 420 96 610Z", "#E6EBF3");
  c.restore();
  shape("M-34 88V158Q0 230 34 158V88Z", shade);
  shape("M-34 150Q0 196 34 150L22 214H-22Z", shade);
  rect(-19, 200, 38, 158, 5, DUE.blue);
  for (const y of [226, 276, 326]) oval(0, y, 6, 6, "#fff");
  shape("M-40 138L-86 178L-66 246L-4 206L-34 160Z", DUE.blue, "#22337F", 3); shape("M40 138L86 178L66 246L4 206L34 160Z", DUE.blue, "#22337F", 3);
  dueLogo(78 * w, 318, 0.36);
}
const TAN = "#E9B48A", TANS = "#CF9468";
function boyHead(t, { mood, look, tilt, say }, cap, hair, extra) {
  c.save(); c.rotate(tilt);
  shape("M-104 -10Q-108 -138 0 -146Q108 -138 104 -10Z", cap); // hair behind the forehead
  oval(-104, 12, 17, 25, TANS); oval(104, 12, 17, 25, TANS);
  shape("M-102 -50Q-106 66 -56 104Q0 136 56 104Q106 66 102 -50Q60 -116 0 -116Q-60 -116 -102 -50Z", TAN);
  hair();
  shape(mood === "shock" ? "M-66 -44L-24 -54M66 -44L24 -54" : "M-64 -34Q-42 -48 -22 -36M22 -36Q42 -48 64 -34", null, INK, 9);
  shape("M-4 26Q4 38 10 26", null, TANS, 5);
  eyes(mood, t, look); mouth(mood, say);
  if (extra) extra();
  if (mood === "shock") shape("M122 -92Q102 -58 122 -48Q142 -58 122 -92Z", "#8FD3F0", INK, 4);
  c.restore();
}
function khoa(t, x, y, k, { mood = "smile", look = 0, tilt = 0, say = 0, armL, armR } = {}) {
  at(x, y + Math.sin(t * 2.1 + 1.4) * 4, k, 0, () => {
    polo(TAN, TANS, armL, armR);
    boyHead(t, { mood, look, tilt, say }, "#2A2326", () => {
      shape("M-110 -6Q-128 -96 -84 -138Q-30 -190 50 -168Q130 -150 112 -6Q102 -28 96 -62Q70 -84 44 -112Q-10 -58 -88 -58Q-100 -30 -110 -6Z", "#2A2326");
      shape("M-52 -132Q-10 -158 40 -146", null, "#54484E", 9);
    });
    limbs(TAN, TANS, armL, armR, 1, true);
  });
}
function minh(t, x, y, k, { mood = "smile", look = 0, tilt = 0, say = 0, armL, armR } = {}) {
  at(x, y + Math.sin(t * 2 + 3) * 4, k, 0, () => {
    polo(TAN, TANS, armL, armR);
    boyHead(t, { mood, look, tilt, say }, "#3A2A20", () => {
      shape("M-110 0Q-124 -70 -104 -110Q-96 -150 -56 -144Q-34 -178 4 -158Q44 -178 66 -146Q112 -142 108 -98Q124 -60 110 0Q100 -30 98 -56Q82 -48 70 -72Q48 -44 24 -74Q2 -44 -24 -74Q-46 -46 -68 -72Q-86 -52 -98 -56Q-100 -30 -110 0Z", "#3A2A20");
    }, () => { for (const g of [-42, 42]) oval(g, 1, 35, 33, "#ffffff22", INK, 6); shape("M-7 -2Q0 -9 7 -2", null, INK, 6); });
    limbs(TAN, TANS, armL, armR, 1, true);
  });
}
// The overseas customer: silver hair and beard, navy suit
function carter(t, x, y, k, { mood = "stern", look = 0, tilt = 0, say = 0 } = {}) {
  at(x, y + Math.sin(t * 1.8 + 2) * 3, k, 0, () => {
    const S = "#F5CDB0", SS = "#DBA684", G = "#C9CED6";
    shape("M-228 720Q-240 226 -152 184L-50 150H50L152 184Q240 226 228 720Z", "#24406B");
    shape("M-50 148L0 330L50 148Z", "#fff"); shape("M-14 196H14L24 330L0 372L-24 330Z", RED);
    shape("M-50 148L-100 172L-64 232L-84 258L0 420L84 258L64 232L100 172L50 148L0 330Z", "#1A3054");
    shape("M-34 92V152Q0 190 34 152V92Z", SS);
    c.save(); c.rotate(tilt);
    oval(-106, 10, 17, 25, SS); oval(106, 10, 17, 25, SS);
    shape("M-104 -50Q-106 74 -58 110Q0 144 58 110Q106 74 104 -50Q60 -118 0 -118Q-60 -118 -104 -50Z", S);
    shape("M-104 6Q-104 84 -56 116Q0 152 56 116Q104 84 104 6Q86 36 58 40Q0 28 -58 40Q-86 36 -104 6Z", G);
    shape("M-112 4Q-132 -108 -58 -146Q30 -180 90 -128Q128 -92 112 4Q100 -22 96 -56Q34 -70 -34 -104Q-70 -70 -96 -56Q-102 -22 -112 4Z", G);
    shape(mood === "stern" ? "M-68 -40L-22 -28M68 -40L22 -28" : "M-66 -36Q-42 -48 -20 -36M20 -36Q42 -48 66 -36", null, "#8E96A3", 10);
    shape("M-4 22Q5 36 12 22", null, SS, 5);
    eyes(mood, t, look);
    if (say > 0) mouth(mood, say); else shape(mood === "stern" ? "M-24 70Q0 58 24 70" : "M-24 60Q0 78 24 60", null, INK, 6);
    c.restore();
  });
}
function strike(x0, x1, y, p, w = 12) { if (p > 0) shape(`M${x0} ${y + 6}L${x0 + (x1 - x0) * p} ${y - 6}`, null, RED, w); }
function badge(x, y, r, ok) {
  oval(x, y, r, r, ok ? "#2E9E5B" : INK); const k = r / 78;
  shape(ok ? `M${x - 36 * k} ${y + 2 * k}L${x - 10 * k} ${y + 30 * k}L${x + 38 * k} ${y - 28 * k}` : `M${x - 28 * k} ${y - 28 * k}l${56 * k} ${56 * k}m0 ${-56 * k}l${-56 * k} ${56 * k}`, null, "#fff", 18 * k);
}

const WIPE = 0.28;
const run = (scenes) => st.start((T) => {
  let i = ORDER.findIndex((id) => T < SC[id].e);
  if (i < 0) i = ORDER.length - 1;
  const id = ORDER[i], t = T - SC[id].s;
  c.lineJoin = c.lineCap = "round";
  const draw = (k, time) => {
    const len = SC[k].e - SC[k].s;
    st.useCamera({ t: time, zoom: 1 + 0.018 * clamp((time - SC[k].s) / len), shake: k === "crisis" ? 7 * Math.exp(-(time - SC[k].s) * 2.5) : 0 }, () => scenes[k](time));
  };
  if (i > 0 && t < WIPE) { // the next scene slides over the last frame of the previous one
    draw(ORDER[i - 1], SC[id].s - 0.001);
    st.frameTexts.length = 0;
    const x = st.W * (1 - Easing.easeOutCubic(t / WIPE));
    c.save(); const p = new Path2D(); p.rect(x, 0, st.W, st.H); c.clip(p); c.translate(x, 0); draw(id, T); c.restore();
  } else draw(id, T);
  subtitle(T);
});

return { st, c, TL, SC, LN, mid, talk, INK, PAPER, RED, YEL, BLUE, TEAL, SKIN, SHADE, at, pop, shape, rect, oval, text, marked, bubble, linh, opp, client, khoa, minh, carter, dueLogo, DUE, hand, contract, on, fade, popIn, sign, pen, receipt, office, mailHead, card, strike, badge, run };
}
