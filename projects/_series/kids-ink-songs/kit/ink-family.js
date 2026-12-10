/*
 * InkFamily — reusable kit for the "Kids' Ink Sing-Along" series.
 * Mom / Lily / Max as Ink Puppet stick figures driven by real CMU mocap, plus
 * scenery helpers (rain window, sun, rainbow, puddles + splashes, flowers,
 * birds) and handwritten lyric captions. Load AFTER gsap, ink-theater.js,
 * ink-puppet.js and clips.js.
 *
 * Determinism contract (HyperFrames): every time-varying thing that is not a
 * plain GSAP tween is computed in an update(t) function registered with
 * film.onRender(fn). One 'director' tween calls them all with the timeline
 * time, so frame N is a pure function of t. Character MOTION comes only from
 * named mocap clips — scene code chooses clips, holds, frame ranges and the
 * sideways slide (clips play in place). Never hand-animate limbs.
 *
 * Mocap facts (measured, see SERIES_BIBLE.md):
 *   - frame 0 of every clip is a T-pose -> skipped automatically
 *   - clip skeletons are ~25% taller than InkPuppet.STAND -> after the draw-in
 *     the figure blends to REST (wave frame 1)
 *   - jump lands 2.4 s into the clip; kick peaks at ~4.77 s
 *   - 'sit' only lowers the hips ~60 px (frames 90->162 = sitting down);
 *     put a bench of height InkFamily.SIT_HIP * scale under the character
 */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var C = { INK: "#333", PAPER: "#fcfbf8", RAIN: "#7c9cc0", SUN: "#fbe39a", SUN_LINE: "#e0a72a", GRASS: "#8fae6a", STEM: "#5f8f4a", GREY: "#8a857a",
    RAINBOW: ["#e0524b", "#f08c3a", "#f4cf3e", "#62b56a", "#4f8fd6", "#8a62c4"], PUDDLE: "#d6e4f2", PINK: "#e88aa6", YELLOW: "#f4cf3e", LILAC: "#b48ad8" };

  // ---------------- small pure helpers ----------------
  function el(tag, a, parent) { var n = document.createElementNS(NS, tag); for (var k in a) n.setAttribute(k, a[k]); if (parent) parent.appendChild(n); return n; }
  function stroke(d, sw, color, parent, extra) {
    var a = { d: d, fill: "none", stroke: color || C.INK, "stroke-width": sw, "stroke-linecap": "round", "stroke-linejoin": "round" };
    if (extra) for (var k in extra) a[k] = extra[k];
    return el("path", a, parent);
  }
  function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
  function ss(a, b, t) { var x = clamp((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
  function lerp(a, b, k) { return a + (b - a) * k; }
  function rng(s) { return function () { s |= 0; s = s + 0x6D2B79F5 | 0; var t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function keys(k, t) { // piecewise-linear [[t, v], ...]
    if (t <= k[0][0]) return k[0][1];
    for (var i = 1; i < k.length; i++) if (t <= k[i][0]) return lerp(k[i - 1][1], k[i][1], (t - k[i - 1][0]) / (k[i][0] - k[i - 1][0]));
    return k[k.length - 1][1];
  }
  function arc(cx, cy, r) { return "M " + (cx - r) + " " + cy + " A " + r + " " + r + " 0 0 1 " + (cx + r) + " " + cy; }

  // ---------------- film: timeline + director ----------------
  function film(opts) {
    opts = opts || {};
    var tl = gsap.timeline({ paused: true }), renders = [];
    if (document.fonts && document.fonts.load) document.fonts.load("90px InkHand");
    var f = {
      tl: tl, T: window.InkTheater, ground: opts.ground || 900, duration: opts.duration,
      drawOn: function (p, at, dur) { var L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L; tl.to(p, { strokeDashoffset: 0, duration: dur || 0.5, ease: "power1.inOut" }, at); return p; },
      fadeIn: function (n, at, dur) { tl.fromTo(n, { opacity: 0 }, { opacity: 1, duration: dur || 0.5 }, at); return n; },
      ink: function (pts, sw, color, parent, at, dur, seed, wobble) { // hand-drawn line that draws itself
        var p = stroke(f.T.inkPath(pts, { wobble: wobble != null ? wobble : 1.3, step: 30, seed: seed || 7 }), sw, color, parent);
        if (at != null) f.drawOn(p, at, dur); return p;
      },
      onRender: function (fn) { renders.push(fn); },
      finish: function (boilTurbId) {
        var clock = { t: 0 }, D = f.duration;
        tl.to(clock, { t: D, duration: D, ease: "none", onUpdate: function () { for (var i = 0; i < renders.length; i++) renders[i](clock.t); } }, 0);
        for (var i = 0; i < renders.length; i++) renders[i](0);
        if (boilTurbId !== false) f.T.boil(document.getElementById(boilTurbId || "boilTurb"), tl, { duration: D, fps: 10 });
        return tl;
      },
    };
    return f;
  }

  // ---------------- cast: Mom / Lily / Max ----------------
  // Accessory presets: series character design (keep identical across episodes)
  var DESIGN = {
    mom: { scale: 1.0, headR: 44, accessory: function (g) {
      var hair = stroke("", 5, C.INK, g); // shoulder-length wavy hair
      return function (x, y, r) {
        hair.setAttribute("d", "M " + (x - r - 2) + " " + (y + r * 1.15) + " Q " + (x - r - 16) + " " + (y + r * 0.5) + " " + (x - r - 6) + " " + (y - r * 0.1) +
          " Q " + (x - r) + " " + (y - r - 12) + " " + x + " " + (y - r - 8) + " Q " + (x + r) + " " + (y - r - 12) + " " + (x + r + 6) + " " + (y - r * 0.1) +
          " Q " + (x + r + 16) + " " + (y + r * 0.5) + " " + (x + r + 2) + " " + (y + r * 1.15));
      };
    } },
    lily: { scale: 0.74, headR: 48, accessory: function (g) {
      var pl = el("circle", { r: 21, fill: "none", stroke: C.INK, "stroke-width": 6 }, g), pr = el("circle", { r: 21, fill: "none", stroke: C.INK, "stroke-width": 6 }, g); // two hair puffs
      return function (x, y, r) { pl.setAttribute("cx", x - r * 0.95); pl.setAttribute("cy", y - r * 0.8); pr.setAttribute("cx", x + r * 0.95); pr.setAttribute("cy", y - r * 0.8); };
    } },
    max: { scale: 0.6, headR: 52, accessory: function (g, plan) {
      var tuft = stroke("", 6, C.INK, g), bun = el("g", {}, g); // messy tufts + Bunny in his left hand
      var e1 = el("ellipse", { rx: 12, ry: 40, fill: C.PAPER, stroke: C.INK, "stroke-width": 6 }, bun), e2 = el("ellipse", { rx: 12, ry: 40, fill: C.PAPER, stroke: C.INK, "stroke-width": 6 }, bun);
      var bb = el("ellipse", { rx: 30, ry: 36, fill: C.PAPER, stroke: C.INK, "stroke-width": 6 }, bun);
      var bh = el("circle", { r: 34, fill: C.PAPER, stroke: C.INK, "stroke-width": 6 }, bun);
      var be1 = el("circle", { r: 4.5, fill: C.INK }, bun), be2 = el("circle", { r: 4.5, fill: C.INK }, bun), bn = el("circle", { r: 5, fill: C.PINK }, bun);
      var droops = (plan && plan.bunnyDroop) || []; // [[from, to], ...] seconds when Bunny's ears flop
      return function (x, y, r, po, t) {
        tuft.setAttribute("d", "M " + (x - 16) + " " + (y - r + 2) + " L " + (x - 22) + " " + (y - r - 18) + " M " + x + " " + (y - r) + " L " + (x + 2) + " " + (y - r - 22) + " M " + (x + 16) + " " + (y - r + 2) + " L " + (x + 24) + " " + (y - r - 16));
        var hx = po.haL[0], hy = po.haL[1] - 6;
        bh.setAttribute("cx", hx); bh.setAttribute("cy", hy); bb.setAttribute("cx", hx); bb.setAttribute("cy", hy + 56);
        be1.setAttribute("cx", hx - 12); be1.setAttribute("cy", hy - 4); be2.setAttribute("cx", hx + 12); be2.setAttribute("cy", hy - 4);
        bn.setAttribute("cx", hx); bn.setAttribute("cy", hy + 10);
        var droop = 0;
        droops.forEach(function (d) { droop = Math.max(droop, ss(d[0], d[0] + 0.8, t) * (1 - ss(d[1], d[1] + 0.6, t))); });
        var ang = 8 + droop * 62;
        e1.setAttribute("cx", hx - 14); e1.setAttribute("cy", hy - 60); e1.setAttribute("transform", "rotate(" + (-ang) + " " + (hx - 14) + " " + (hy - 28) + ")");
        e2.setAttribute("cx", hx + 14); e2.setAttribute("cy", hy - 60); e2.setAttribute("transform", "rotate(" + ang + " " + (hx + 14) + " " + (hy - 28) + ")");
      };
    } },
  };

  // choreography helpers (absolute seconds). c: clip, a: start, d: duration
  function seg(c, a, d, o) { var s = { c: c, a: a, d: d }; if (o) for (var k in o) s[k] = o[k]; return s; }
  var SIT_DOWN = { f0: 90, f1: 162, loop: false, bout: false }, SIT_HOLD = { f0: 162, f1: 162, bin: false, bout: false }, SIT_UP = { f0: 162, f1: 90, loop: false, bin: false };
  var moves = {
    seg: seg,
    jumps: function (starts) { return starts.map(function (a) { return seg("jump", a, 3.4, { loop: false }); }); },
    waves: function (starts) { return starts.map(function (a) { return seg("wave", a, 2.5); }); },
    sitDown: function (a) { return seg("sit", a, 2.4, SIT_DOWN); },
    sitHold: function (a, b) { return seg("sit", a, b - a, SIT_HOLD); },
    sitUp: function (a) { return seg("sit", a, 2.4, SIT_UP); },
    // sit for a stretch: down at a, hold, up so standing again at b
    sitBetween: function (a, b) { return [moves.sitDown(a), moves.sitHold(a + 2.4, b - 2.4), moves.sitUp(b - 2.4)]; },
  };
  var EVENTS = { jump: 2.4, kick: 4.77 }; // seconds into the clip when the foot lands / kicks

  /*
   * cast(film, parent, plans)
   *   plans = { lily: { draw: 15, segs: [...], x: [[t, x], ...], bunnyDroop: [[t0,t1]] (max only) }, ... }
   * Only the ids present in plans are created. Returns { people, events(clipName) }.
   */
  function cast(f, parent, plans) {
    var IP = window.InkPuppet, CL = window.INK_CLIPS, G = f.ground;
    function abs(clip, fr) { var o = {}, off = -clip.groundY + (fr.rootY || 0); for (var k in fr) if (Array.isArray(fr[k])) o[k] = [fr[k][0], fr[k][1] + off]; return o; }
    function mix(A, B, k) { if (k <= 0) return A; if (k >= 1) return B; var o = {}; for (var j in A) o[j] = [lerp(A[j][0], B[j][0], k), lerp(A[j][1], B[j][1], k)]; return o; }
    var REST = abs(CL.wave, CL.wave.frames[1]);
    var STAND = (function () { var o = {}, S = IP.STAND; for (var k in S) if (Array.isArray(S[k])) o[k] = [S[k][0], S[k][1] - S.groundY]; return o; })();

    var people = Object.keys(plans).map(function (id) {
      var D = DESIGN[id], plan = plans[id];
      if (!D) throw new Error("InkFamily: unknown character " + id);
      var mover = el("g", { opacity: 0 }, parent);
      var pup = IP.create(mover, { cx: 0, ground: 0, boil: "boil", headR: D.headR, strokeWidth: 6 / Math.sqrt(D.scale) });
      var fxg = el("g", { opacity: 0 }, pup.ink);
      var eyeL = el("circle", { r: 5.5, fill: C.INK }, fxg), eyeR = el("circle", { r: 5.5, fill: C.INK }, fxg), smile = stroke("", 4.5, C.INK, fxg);
      var acc = D.accessory(fxg, plan), base = pup.setPose, R = D.headR;
      pup.setPose = function (po, t) {
        base(po);
        var hx = po.head[0], hy = po.head[1] - R * 0.32;
        eyeL.setAttribute("cx", hx - R * 0.34); eyeL.setAttribute("cy", hy - R * 0.08);
        eyeR.setAttribute("cx", hx + R * 0.34); eyeR.setAttribute("cy", hy - R * 0.08);
        smile.setAttribute("d", "M " + (hx - R * 0.3) + " " + (hy + R * 0.3) + " Q " + hx + " " + (hy + R * 0.58) + " " + (hx + R * 0.3) + " " + (hy + R * 0.3));
        acc(hx, hy, R, po, t || 0);
      };
      plan.segs = (plan.segs || []).slice().sort(function (a, b) { return a.a - b.a; });
      f.tl.set(mover, { opacity: 1 }, plan.draw);
      plan.drawEnd = pup.drawIn(f.tl, { start: plan.draw, each: 0.42 });
      pup.place(0, 0); // drawIn re-places at STAND.groundY; our poses are ground-relative
      f.tl.to(fxg, { opacity: 1, duration: 0.35 }, plan.drawEnd - 0.2);
      return { id: id, scale: D.scale, mover: mover, pup: pup, plan: plan };
    });

    function poseAt(P, t) {
      var plan = P.plan;
      if (t < plan.drawEnd) return STAND;
      var idle = mix(STAND, REST, ss(plan.drawEnd, plan.drawEnd + 0.6, t));
      var S = null;
      for (var i = 0; i < plan.segs.length; i++) { var s = plan.segs[i]; if (t >= s.a && t < s.a + s.d) S = s; }
      if (!S) return idle;
      var clip = CL[S.c];
      if (!clip) return idle;
      var lt = t - S.a, idx;
      if (S.f0 != null) idx = Math.round(lerp(S.f0, S.f1, clamp(lt / S.d, 0, 1)));
      else {
        var n = clip.frames.length - 1;
        idx = Math.floor(lt * clip.fps);
        idx = S.loop === false ? Math.min(idx, n - 1) + 1 : (idx % n) + 1; // skip T-pose frame 0
      }
      var po = abs(clip, clip.frames[clamp(idx, 1, clip.frames.length - 1)]);
      var k = 1;
      if (S.bin !== false) k = Math.min(k, ss(S.a, S.a + 0.3, t));
      if (S.bout !== false) k = Math.min(k, 1 - ss(S.a + S.d - 0.3, S.a + S.d, t));
      return mix(idle, po, k);
    }
    f.onRender(function (t) {
      people.forEach(function (P) {
        P.pup.setPose(poseAt(P, t), t);
        P.mover.setAttribute("transform", "translate(" + keys(P.plan.x, t) + "," + G + ") scale(" + P.scale + ")");
      });
    });
    return {
      people: people,
      // [{id, t, x, scale}] for every segment of clipName after `after` seconds (e.g. splash on jump landings)
      events: function (clipName, after) {
        var out = [];
        people.forEach(function (P) {
          P.plan.segs.forEach(function (s) {
            if (s.c === clipName && s.a >= (after || 0)) { var te = s.a + (EVENTS[clipName] || 0); out.push({ id: P.id, t: te, x: keys(P.plan.x, te), scale: P.scale }); }
          });
        });
        return out;
      },
    };
  }

  // ---------------- scenery ----------------
  function windowFrame(f, parent, o) { // o: {x, y, w, h, at, sill:true}
    var x0 = o.x, y0 = o.y, x1 = o.x + o.w, y1 = o.y + o.h, mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    [[[x0, y0], [x1, y0]], [[x1, y0], [x1, y1]], [[x1, y1], [x0, y1]], [[x0, y1], [x0, y0]], [[mx, y0], [mx, y1]], [[x0, my], [x1, my]], [[x0 - 36, y1 + 18], [x1 + 36, y1 + 18]]]
      .forEach(function (s, i) { f.ink(s, i === 6 ? 7 : 5, C.INK, parent, o.at + i * 0.12, 0.5, 11 + i); });
  }
  function clouds(f, parent, list, o) { // list: [[cx, cy, size]]; o: {appear, leaveAt, shakeAt}
    o = o || {};
    var gs = list.map(function (c, k) {
      var g = el("g", { opacity: 0 }, parent), r = 34 * c[2];
      [[-1.1, 0.25, 0.75], [-0.4, -0.15, 1], [0.45, -0.05, 0.9], [1.1, 0.3, 0.7]].forEach(function (b) {
        el("circle", { cx: c[0] + b[0] * r, cy: c[1] + b[1] * r, r: r * b[2], fill: "#dedbd5", stroke: "#8f8a80", "stroke-width": 3 }, g);
      });
      return g;
    });
    f.onRender(function (t) {
      var leave = o.leaveAt != null ? ss(o.leaveAt, o.leaveAt + 10, t) : 0;
      gs.forEach(function (g, k) {
        var dx = Math.sin(t * 0.21 + k * 1.7) * 18 + leave * (k % 2 ? -520 : 560);
        var shake = (o.shakeAt != null && t > o.shakeAt - 0.6 && t < o.shakeAt + 1.4) ? Math.sin(t * 60 + k) * 3 : 0;
        g.setAttribute("transform", "translate(" + (dx + shake) + ",0)");
        var a = o.appear || 0.6;
        g.setAttribute("opacity", ss(a + k * 0.15, a + 0.8 + k * 0.15, t) * (o.leaveAt != null ? 1 - ss(o.leaveAt + 6, o.leaveAt + 10, t) : 1));
      });
    });
    return gs;
  }
  function rain(f, parent, o) { // o: {x, y, w, h, level: [[t, 0..1], ...], count, seed}
    var R = rng(o.seed || 2024), N = o.count || 120, drops = [];
    for (var i = 0; i < N; i++) drops.push({ x: o.x - 10 + R() * (o.w + 40), ph: R() * 600, sp: 760 + R() * 260, n: el("line", { x1: 0, y1: 0, x2: -7, y2: 30, stroke: C.RAIN, "stroke-width": 3, "stroke-linecap": "round", opacity: 0 }, parent) });
    f.onRender(function (t) {
      var shown = Math.round(keys(o.level, t) * N), H = o.h + 90;
      for (var i = 0; i < N; i++) {
        var d = drops[i];
        if (i >= shown) { d.n.setAttribute("opacity", 0); continue; }
        var y = o.y - 30 + ((t * d.sp + d.ph) % H);
        d.n.setAttribute("opacity", 0.85);
        d.n.setAttribute("transform", "translate(" + (d.x - y * 0.12) + "," + y + ")");
      }
    });
  }
  function lightning(f, parent, o) { // o: {x, y, w, h, at}
    var bolt = stroke("M " + (o.x + o.w * 0.6) + " " + (o.y + 130) + " l -30 70 l 40 0 l -35 80", 7, "#e6b422", parent, { opacity: 0 });
    var flash = el("rect", { x: o.x, y: o.y, width: o.w, height: o.h, fill: "#ffffff", opacity: 0 }, parent);
    f.onRender(function (t) { var k = Math.max(0, 1 - Math.abs(t - o.at) / 0.35); flash.setAttribute("opacity", k * 0.7); bolt.setAttribute("opacity", k); });
  }
  function sun(f, parent, o) { // o: {cx, cy, r, appear (t or null = always)}
    var g = el("g", { opacity: o.appear != null ? 0 : 1 }, parent);
    el("circle", { cx: o.cx, cy: o.cy, r: o.r, fill: C.SUN, stroke: C.SUN_LINE, "stroke-width": 6 }, g);
    var rays = el("g", {}, g);
    for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6; stroke("M " + (o.cx + Math.cos(a) * o.r * 1.32) + " " + (o.cy + Math.sin(a) * o.r * 1.32) + " L " + (o.cx + Math.cos(a) * o.r * 1.77) + " " + (o.cy + Math.sin(a) * o.r * 1.77), 6, C.SUN_LINE, rays); }
    f.onRender(function (t) {
      if (o.appear != null) g.setAttribute("opacity", ss(o.appear, o.appear + 2.5, t));
      rays.setAttribute("transform", "rotate(" + (t * 6) + " " + o.cx + " " + o.cy + ")");
    });
    return g;
  }
  function rainbow(f, parent, o) { // o: {cx, cy, r, band, at}
    C.RAINBOW.forEach(function (c, i) { f.drawOn(stroke(arc(o.cx, o.cy, o.r - i * o.band), o.band - 2, c, parent, { opacity: 0.88 }), o.at + i * 0.12, 2.4); });
  }
  function puddles(parent, ground, list) { // list: [[x, rx]]
    list.forEach(function (p) { el("ellipse", { cx: p[0], cy: ground + 6, rx: p[1], ry: p[1] * 0.14, fill: C.PUDDLE, stroke: C.RAIN, "stroke-width": 4 }, parent); });
  }
  function splashes(f, parent, events) { // events from cast.events('jump', t) etc.
    var G = f.ground;
    var S = events.map(function (e) {
      var g = el("g", { opacity: 0 }, parent), parts = [];
      for (var k = 0; k < 7; k++) parts.push({ ang: Math.PI * (1.08 + k * 0.14), n: stroke("", 5, C.RAIN, g) });
      return { e: e, g: g, parts: parts };
    });
    f.onRender(function (t) {
      S.forEach(function (s) {
        var u = (t - s.e.t) / 0.7;
        if (u < 0 || u > 1) { s.g.setAttribute("opacity", 0); return; }
        s.g.setAttribute("opacity", 1 - u * u);
        var R0 = 30 + 120 * s.e.scale * Math.sqrt(u), R1 = R0 + 34 * s.e.scale;
        s.parts.forEach(function (p) {
          p.n.setAttribute("d", "M " + (s.e.x + Math.cos(p.ang) * R0) + " " + (G + Math.sin(p.ang) * R0 * 0.8) + " L " + (s.e.x + Math.cos(p.ang) * R1) + " " + (G + Math.sin(p.ang) * R1 * 0.8));
        });
      });
    });
  }
  function flowers(f, parent, xs, at, o) { // flowers draw themselves in from `at`
    o = o || {}; var FR = rng(o.seed || 77), G = f.ground, cols = [C.PINK, C.YELLOW, C.LILAC];
    xs.forEach(function (x, i) {
      var h = 50 + FR() * 40, col = cols[i % 3];
      f.drawOn(stroke("M " + x + " " + G + " Q " + (x + 8) + " " + (G - h / 2) + " " + x + " " + (G - h), 4, C.STEM, parent), at + i * 0.7, 0.8);
      var fl = el("g", { opacity: 0 }, parent);
      for (var p = 0; p < 5; p++) { var pa = p * 2 * Math.PI / 5; el("circle", { cx: x + Math.cos(pa) * 11, cy: G - h + Math.sin(pa) * 11, r: 9, fill: col, stroke: C.INK, "stroke-width": 2 }, fl); }
      el("circle", { cx: x, cy: G - h, r: 6, fill: C.YELLOW, stroke: C.INK, "stroke-width": 2 }, fl);
      f.fadeIn(fl, at + 0.6 + i * 0.7, 0.4);
    });
  }
  function tree(f, parent, x) {
    var G = f.ground;
    stroke(f.T.inkPath([[x, G], [x - 4, G - 200], [x + 2, G - 300]], { wobble: 2, step: 30, seed: 91 }), 12, "#7a5a3a", parent);
    [[x + 2, G - 360, 90], [x - 70, G - 300, 70], [x + 75, G - 300, 70]].forEach(function (c) { el("circle", { cx: c[0], cy: c[1], r: c[2], fill: "#cfe3b0", stroke: C.INK, "stroke-width": 4 }, parent); });
  }
  function birds(f, parent, o) { // o: {start, dur, x0, x1, y, count}
    var bs = []; for (var i = 0; i < (o.count || 3); i++) bs.push(stroke("", 4, C.INK, parent, { opacity: 0 }));
    f.onRender(function (t) {
      bs.forEach(function (b, k) {
        var u = (t - o.start - k * 1.6) / o.dur;
        if (u < 0 || u > 1) { b.setAttribute("opacity", 0); return; }
        var x = lerp(o.x0, o.x1, u), y = o.y + k * 50 + Math.sin(u * 9 + k) * 14, w = 10 + Math.sin(t * 9 + k) * 8;
        b.setAttribute("opacity", 1);
        b.setAttribute("d", "M " + (x - 22) + " " + (y - w) + " Q " + (x - 10) + " " + y + " " + x + " " + y + " Q " + (x + 10) + " " + y + " " + (x + 22) + " " + (y - w));
      });
    });
  }

  // ---------------- captions ----------------
  function lyrics(f, container, lines) { // lines: [[start, end, text]] -> handwritten line in the bottom band
    lines.forEach(function (l) {
      var d = document.createElement("div"); d.className = "cap lyric"; d.textContent = l[2]; container.appendChild(d);
      f.tl.fromTo(d, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.3 }, l[0] - 0.15);
      f.tl.to(d, { opacity: 0, duration: 0.25 }, l[1] - 0.25);
    });
  }
  function chant(f, container, word, spans) { // big bouncy word (e.g. "Hooray!") alternating left/right
    spans.forEach(function (h, i) {
      var d = document.createElement("div"); d.className = "cap chant"; d.textContent = word; container.appendChild(d);
      d.style.left = (i % 2 ? 260 : -260) + "px";
      f.tl.fromTo(d, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(2.5)" }, h[0]);
      f.tl.to(d, { opacity: 0, duration: 0.3 }, h[1] - 0.3);
    });
  }
  // title card at start, "The End" + channel at the end, fade to paper
  function bookends(f, o) { // o: {titleOut, endAt}
    var tl = f.tl;
    tl.fromTo("#title", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.8 }, 1.2);
    tl.fromTo("#sub", { opacity: 0 }, { opacity: 1, duration: 0.8 }, 2.0);
    tl.to(["#title", "#sub"], { opacity: 0, duration: 0.6 }, o.titleOut);
    tl.fromTo("#theend", { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 1.0 }, o.endAt);
    tl.fromTo("#channel", { opacity: 0 }, { opacity: 1, duration: 1.0 }, o.endAt + 1.5);
    tl.to("#fade", { opacity: 1, duration: 1.4 }, f.duration - 1.6);
  }

  // camera: translate(960,540) scale(s) translate(-cx,-cy); shots = [{from, to, cx, cy, s}] eased in over 2 s
  function camera(f, world, shots) {
    f.onRender(function (t) {
      var cx = 960, cy = 540, s = 1;
      shots.forEach(function (sh) {
        var k = ss(sh.from, sh.from + (sh.ease || 2), t) * (sh.to != null ? 1 - ss(sh.to - (sh.ease || 2), sh.to, t) : 1);
        cx = lerp(cx, sh.cx != null ? sh.cx : cx, k); cy = lerp(cy, sh.cy != null ? sh.cy : cy, k); s = lerp(s, sh.s != null ? sh.s : s, k);
      });
      world.setAttribute("transform", "translate(960,540) scale(" + s + ") translate(" + (-cx) + "," + (-cy) + ")");
    });
  }

  window.InkFamily = {
    C: C, el: el, stroke: stroke, ss: ss, lerp: lerp, clamp: clamp, rng: rng, keys: keys, arc: arc,
    film: film, cast: cast, moves: moves, DESIGN: DESIGN, EVENTS: EVENTS, SIT_HIP: 282,
    windowFrame: windowFrame, clouds: clouds, rain: rain, lightning: lightning, sun: sun, rainbow: rainbow,
    puddles: puddles, splashes: splashes, flowers: flowers, tree: tree, birds: birds,
    lyrics: lyrics, chant: chant, bookends: bookends, camera: camera,
  };
})();
