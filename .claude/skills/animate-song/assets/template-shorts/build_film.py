"""Build film/index.html (HyperFrames, 1080x1920) for a crayon-cast YouTube Short.

Template = the Twinkle, Twinkle, Little Star Short (168 s, approved). Edit blocks() (who stands where, which
moves), the scene markup in TEMPLATE and the scene JS; all times come from assets/music/sections.json.

Crayon cast from the animate-song skill: every character is a chain of PRERENDERED library clips
(.claude/skills/animate-song/assets/cast/<name>/library, idle -> move -> idle). No character rendering.

Scenes: window (v1-v2) -slide-> bed (v3) -slide-> door (v4) -star-> garden (v5-v6) -star-> sleeping picture.
Everything is timed from T (section edges of the chosen ACE-Step take, from the vocal map + word timings).

    python build_film.py
"""
import difflib
import json
import re
import shutil
from pathlib import Path

PD = Path(__file__).resolve().parents[1]           # projects/<id>
REPO = PD.parents[1]
CAST = REPO / ".claude" / "skills" / "animate-song" / "assets" / "cast"
FILM = PD / "film"
A = FILM / "assets"
MUS = PD / "assets" / "music"

# ====================== CONFIG ======================
SONG = MUS / "song.mp3"                             # chosen take, trimmed + faded to DURATION
LYRICS = MUS / "lyrics_shorts.txt"
WORDS = MUS / "words.json"                          # faster-whisper words of the chosen take
SKIP = 0.0                                          # ignore whisper words before this (intro hallucinations)
FONT = REPO / "ink-theater" / "assets" / "patrickhand.ttf"
BACKGROUNDS = ["bg_window.png", "bg_bed.png", "bg_door.png", "bg_garden.png", "bg_sleeping.png"]
T = json.loads((MUS / "sections.json").read_text(encoding="utf-8"))   # section times (s)
DURATION = T["dur"]
# =====================================================


def norm(w):
    return re.sub(r"[^a-z']", "", w.lower())


def lyric_cues():
    lines = [l.strip() for l in LYRICS.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.strip().startswith("[")]
    w = json.loads(WORDS.read_text(encoding="utf-8"))
    words = [x for x in w[list(w)[0]] if x["s"] > SKIP]
    lw, owner = [], []
    for i, l in enumerate(lines):
        for x in l.split():
            lw.append(norm(x))
            owner.append(i)
    sm = difflib.SequenceMatcher(None, lw, [norm(x["w"]) for x in words], autojunk=False)
    t_of = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            t_of[a + k] = words[b + k]["s"]
    starts = []
    for i in range(len(lines)):
        idx = [j for j, o in enumerate(owner) if o == i]
        hit = [(j, t_of[j]) for j in idx if j in t_of]
        starts.append(max(0.0, hit[0][1] - 0.42 * (hit[0][0] - idx[0])) if hit else None)
    for i, s in enumerate(starts):
        if s is None:
            prev = next((starts[k] for k in range(i - 1, -1, -1) if starts[k] is not None), 0.0)
            nxt = next((starts[k] for k in range(i + 1, len(starts)) if starts[k] is not None), prev + 8)
            starts[i] = prev + (nxt - prev) / 2
    for i in range(1, len(starts)):
        starts[i] = max(starts[i], starts[i - 1] + 1.2)
    out = []
    for i, (l, s) in enumerate(zip(lines, starts)):
        end = starts[i + 1] if i + 1 < len(starts) else s + 5.0
        out.append((round(s - 0.15, 2), round(min(end, s + 6.0) - 0.2, 2), l))
    return out


# ---------- layout (portrait) ----------
SIZE = {"mom": (720, 960), "lily": (570, 760), "max": (480, 640), "bunny": (372, 496)}
FEET = 0.875
FY = 1445          # floor line for feet; lyrics sit just below, text stays above y 1600


def place(cid, k, cx, feet_y):
    w, h = SIZE[cid]
    w, h = w * k, h * k
    return int(cx - w / 2), int(feet_y - FEET * h), int(w), int(h)


def S(c, a, d, **kw):
    return {"c": c, "a": a, "d": d, **kw}


def blocks():
    """id -> (character, scene, t0, t1, scale, cx, feet_y, segments)."""
    v1, v2, v3, v4, v5, v6 = (T[f"v{i}"] for i in range(1, 7))   # each [sung start, sung end]
    tr1, tr2, tr3, tr4 = T["tr1"], T["tr2"], T["tr3"], T["tr4"]
    nm = T["names"]                                                # time each name is sung
    B = {
        # ---- window: verse 1 (classic) + verse 2 (Lily) ----
        "win_lily": ("lily", "win", T["in_lily"], tr1, 0.92, 320, FY, [
            S("wave", T["in_lily"] + 0.6, 3.0), S("twist", v1[0] + 6.0, 5.0),
            S("shuffle", v2[0] - 3.0, 6.0), S("wave", nm["lily"] - 0.4, 3.0),
            S("wave", v2[0] + 13.0, 3.0), S("twist", v2[1] - 4.0, 5.0)]),
        "win_max": ("max", "win", T["in_max"], tr1, 0.92, 790, FY + 5, [
            S("jump", T["in_max"] + 0.4, 3.4), S("wave", v1[0] + 12.0, 3.0), S("twist", v2[0] + 7.0, 5.0)]),
        # ---- bed: verse 3 (Max + Bunny) ----
        "bed_max": ("max", "bed", tr1 - 1.0, tr2, 1.0, 300, FY + 5, [
            S("wave", nm["max"] - 0.4, 3.0), S("wave", nm["max"] + 3.0, 3.0), S("jump", v3[0] + 15.0, 3.4)]),
        "bed_lily": ("lily", "bed", tr1 - 1.0, tr2, 0.82, 820, FY, [
            S("twist", v3[0] + 2.0, 5.0), S("wave", v3[1] - 3.5, 3.0)]),
        "bed_bunny": ("bunny", "bed", nm["bunny"] - 2.2, tr2, 0.9, 610, 1000, [
            S("jump", nm["bunny"] + 0.4, 6.8), S("twist", nm["bunny"] + 8.0, 5.0)]),
        # ---- door: verse 4 (Mommy) + tiptoe out ----
        "door_mom": ("mom", "door", nm["mom"] - 7.0, tr3, 0.84, 340, FY, [
            S("walk", nm["mom"] - 6.5, 6.0), S("wave", nm["mom"] - 0.3, 3.0), S("dance_glide", v4[0] + 8.0, 6.8),
            S("shuffle", T["out"], 6.0)]),
        "door_lily": ("lily", "door", tr2 - 1.0, tr3, 0.76, 620, FY, [
            S("wave", nm["mom"] + 2.5, 3.0), S("twist", v4[0] + 9.0, 5.0), S("shuffle", T["out"], 6.0)]),
        "door_max": ("max", "door", tr2 - 1.0, tr3, 0.78, 820, FY + 5, [
            S("jump", nm["mom"] + 2.5, 3.4), S("twist", v4[0] + 9.0, 5.0), S("shuffle", T["out"], 6.0)]),
        "door_bunny": ("bunny", "door", tr2 - 1.0, tr3, 0.74, 975, FY + 8, [
            S("jump", v4[0] + 9.0, 3.4), S("shuffle", T["out"], 6.0)]),
    }
    # ---- garden: verse 5 (family) + verse 6 (goodnight) ----
    g = {"mom": (0.64, 215, 0.0), "lily": (0.64, 445, 0.4), "max": (0.66, 655, 0.8), "bunny": (0.66, 860, 1.2)}
    for ch, (k, cx, d) in g.items():
        signature = {"mom": "dance_glide", "lily": "twist", "max": "jump", "bunny": "jump"}[ch]
        B[f"garden_{ch}"] = (ch, "garden", tr3 - 0.5, tr4, k, cx, FY + 5, [
            S("walk", tr3 + 0.4 + d, 6.0), S("wave", v5[0] + 0.3, 3.0),
            S("dance_spin", T["spin"] - 0.2, 5.0), S("wave", T["reach"] - 0.4, 3.0),
            S(signature, T["reach"] + 3.0, 6.0), S("wave", v6[0] + 0.3, 3.0), S("wave", v6[0] + 5.5, 3.0),
            S("walk", T["home"] + d * 0.5, 5.7)])
    return B


def schedule(b):
    ch, _, t0, t1, _, _, _, segs = b
    L = json.loads((CAST / ch / "library" / "library.json").read_text())["clips"]
    out, cur = [], t0

    def idle_fill(a, z):
        t = a
        while z - t >= L["idle_breathe"]:
            out.append(("idle_breathe", t, L["idle_breathe"]))
            t += L["idle_breathe"]
        while z - t > 1 / 30:
            d = min(L["idle_static"], z - t)
            out.append(("idle_static", t, d))
            t += d

    for sg in sorted(segs, key=lambda x: x["a"]):
        a = max(sg["a"], cur)
        if a >= t1:
            break
        idle_fill(cur, a)
        # one round trip = <move> (idle -> mid-move) + <move>_rev (exact reverse, back to idle on the same spot)
        unit = [sg["c"], sg["c"] + "_rev"] if sg["c"] + "_rev" in L else [sg["c"]]
        n = max(1, round(sg["d"] / sum(L[c] for c in unit)))
        for _ in range(n):
            for c in unit:
                if a >= t1:
                    break
                d = min(L[c], t1 - a)
                out.append((c, a, d))
                a += d
        cur = a
    idle_fill(cur, t1)
    return [(c, round(a, 3), round(d, 3)) for c, a, d in out]


def build():
    A.mkdir(parents=True, exist_ok=True)
    (PD / "artifacts").mkdir(exist_ok=True)
    for f in BACKGROUNDS:
        shutil.copy(PD / "assets" / "images" / f, A / f)
    shutil.copy(FONT, A / "patrickhand.ttf")
    shutil.copy(SONG, A / "song.mp3")
    for ch in ("mom", "lily", "max", "bunny"):
        (A / "lib" / ch).mkdir(parents=True, exist_ok=True)
        for f in (CAST / ch / "library").glob("*.webm"):
            shutil.copy(f, A / "lib" / ch / f.name)

    cues = lyric_cues()
    (PD / "artifacts" / "lyric_cues.json").write_text(json.dumps(cues, indent=1), encoding="utf-8")

    vids, track, sched = [], 2, {}
    for vid, b in blocks().items():
        ch, scene, _, _, k, cx, fy, _ = b
        l, t, w, h = place(ch, k, cx, fy)
        pieces = schedule(b)
        sched[vid] = pieces
        for clip, a, d in pieces:
            vids.append(
                f'      <video id="c{track}" class="actor sc-{scene} v-{vid}" src="assets/lib/{ch}/{clip}.webm" muted playsinline '
                f'data-start="{a}" data-duration="{d}" data-track-index="{track}" '
                f'style="left:{l}px;top:{t}px;width:{w}px;height:{h}px"></video>')
            track += 1
    (PD / "artifacts" / "library_schedule.json").write_text(json.dumps(sched, indent=1), encoding="utf-8")
    lyr = [f'      <div id="ly{i}" class="cap lyric">{txt}</div>' for i, (_, _, txt) in enumerate(cues)]
    flies = "\n".join(f'      <div id="ff{i}" class="fly sc-garden" style="left:{x}px;top:{y}px"></div>'
                      for i, (x, y) in enumerate([(120, 1180), (330, 1080), (560, 1150), (780, 1060), (960, 1170),
                                                  (870, 900), (250, 930), (640, 980)]))
    R, r = 100, 40
    import math
    pts = []
    for i in range(10):
        rad = R if i % 2 == 0 else r
        ang = math.radians(-90 + 36 * i)
        pts.append(f"{rad * math.cos(ang):.1f} {rad * math.sin(ang):.1f}")
    star = "M" + " L".join(pts) + " Z"
    html = (TEMPLATE.replace("%VIDS%", "\n".join(vids)).replace("%LYRICS%", "\n".join(lyr))
            .replace("%FLIES%", flies).replace("%CUES%", json.dumps([[a, b] for a, b, _ in cues]))
            .replace("%T%", json.dumps(T)).replace("%STAR%", star).replace("%DURATION%", f"{DURATION:g}"))
    (FILM / "index.html").write_text(html, encoding="utf-8")
    print("film written:", len(cues), "lyric lines,", track - 2, "library clips,", DURATION, "s")


TEMPLATE = r"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      @font-face { font-family: "InkHand"; src: url("assets/patrickhand.ttf") format("truetype"); font-display: block; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: #f6d860; }
      #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #f6d860; }
      .bg { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; transform-origin: 50% 30%; }
      .off { opacity: 0; }
      .glow { position: absolute; border-radius: 50%; opacity: 0;
              background: radial-gradient(circle, rgba(255,240,150,0.85) 0%, rgba(255,230,120,0.35) 38%, rgba(255,230,120,0) 70%); }
      .spark { position: absolute; width: 34px; height: 34px; opacity: 0; }
      .spark::before, .spark::after { content: ""; position: absolute; left: 15px; top: 0; width: 4px; height: 34px; border-radius: 2px; background: #fff6c2; }
      .spark::after { transform: rotate(90deg); }
      .actor { position: absolute; transform-origin: 50% 87.5%; opacity: 0; }
      .fly { position: absolute; width: 14px; height: 14px; border-radius: 50%; opacity: 0;
             background: radial-gradient(circle, #fffbd0 0%, #f6e35a 45%, rgba(246,227,90,0) 72%); }
      #cloud { position: absolute; left: 0; top: 0; width: 200px; height: 80px; opacity: 0; }
      #cloud i { position: absolute; background: #f3f1ff; border-radius: 50%; box-shadow: 0 0 6px #c9c6e8; }
      #starwipe { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; overflow: visible; pointer-events: none; }
      #dim { position: absolute; inset: 0; background: #0d1640; opacity: 0; }
      .cap { position: absolute; font-family: "InkHand", cursive; opacity: 0; text-align: center; white-space: nowrap; }
      #title { left: 0; top: 975px; width: 1080px; font-size: 86px; color: #39406e;
               text-shadow: 0 0 10px #fffaf0, 0 0 4px #fffaf0, 3px 3px 0 #fffaf0; }
      #sub { left: 0; top: 1080px; width: 1080px; font-size: 48px; color: #8a6d4a; text-shadow: 0 0 6px #fffaf0; }
      .lyric { left: 0; top: 1462px; width: 1080px; font-size: 70px; color: #fffaf0;
               text-shadow: 0 0 6px #5a3d1e, 2px 2px 0 #5a3d1e, -2px 2px 0 #5a3d1e, 2px -2px 0 #5a3d1e, -2px -2px 0 #5a3d1e; }
      #theend { left: 0; top: 1330px; width: 1080px; font-size: 140px; color: #fff6c2;
                text-shadow: 0 0 18px #2a2f6e, 4px 4px 0 #2a2f6e, -3px 3px 0 #2a2f6e; }
      #chan { left: 0; top: 1500px; width: 1080px; font-size: 50px; color: #fffaf0; text-shadow: 0 0 10px #2a2f6e, 2px 2px 0 #2a2f6e; }
      #fade { position: absolute; inset: 0; background: #1d2a5c; opacity: 0; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DURATION%" data-width="1080" data-height="1920">
      <!-- window -->
      <img id="bg-win" class="bg sc-win" src="assets/bg_window.png" alt="" />
      <div id="glow-win" class="glow sc-win" style="left:395px;top:390px;width:300px;height:300px"></div>
      <div id="sp1" class="spark sc-win" style="left:390px;top:420px"></div>
      <div id="sp2" class="spark sc-win" style="left:660px;top:440px"></div>
      <div id="sp3" class="spark sc-win" style="left:420px;top:650px"></div>
      <div id="sp4" class="spark sc-win" style="left:640px;top:640px"></div>
      <div id="cloud" class="sc-win"><i style="left:20px;top:28px;width:70px;height:46px"></i><i style="left:60px;top:8px;width:80px;height:62px"></i><i style="left:115px;top:26px;width:70px;height:46px"></i></div>
      <!-- bed -->
      <img id="bg-bed" class="bg sc-bed off" src="assets/bg_bed.png" alt="" />
      <div id="glow-lamp" class="glow sc-bed" style="left:690px;top:640px;width:300px;height:300px"></div>
      <div id="glow-wall" class="glow sc-bed" style="left:450px;top:440px;width:170px;height:170px"></div>
      <div id="bs1" class="spark sc-bed" style="left:590px;top:640px"></div>
      <div id="bs2" class="spark sc-bed" style="left:520px;top:690px"></div>
      <div id="bs3" class="spark sc-bed" style="left:680px;top:680px"></div>
      <!-- door -->
      <img id="bg-door" class="bg sc-door off" src="assets/bg_door.png" alt="" />
      <div id="glow-door" class="glow sc-door" style="left:150px;top:350px;width:420px;height:900px;border-radius:40%"></div>
      <!-- garden -->
      <img id="bg-garden" class="bg sc-garden off" src="assets/bg_garden.png" alt="" />
      <div id="glow-garden" class="glow sc-garden" style="left:380px;top:215px;width:340px;height:340px"></div>
      <div id="gs1" class="spark sc-garden" style="left:400px;top:260px"></div>
      <div id="gs2" class="spark sc-garden" style="left:670px;top:280px"></div>
      <div id="gs3" class="spark sc-garden" style="left:430px;top:480px"></div>
      <div id="gs4" class="spark sc-garden" style="left:650px;top:470px"></div>
%FLIES%
%VIDS%
      <!-- sleeping picture -->
      <img id="bg-sleep" class="bg sc-sleep off" src="assets/bg_sleeping.png" alt="" />
      <div id="glow-sleep" class="glow sc-sleep" style="left:470px;top:70px;width:240px;height:240px"></div>
      <div id="dim"></div>
      <svg id="starwipe" viewBox="-540 -960 1080 1920">
        <g id="sw">
          <path fill="#1d2a5c" fill-rule="evenodd" d="M-1000000 -1000000 H1000000 V1000000 H-1000000 Z %STAR%" />
          <path fill="none" stroke="#ffd84a" stroke-width="5" vector-effect="non-scaling-stroke" d="%STAR%" />
        </g>
      </svg>
      <div id="title" class="cap">Twinkle, Twinkle, Little Star</div>
      <div id="sub" class="cap">a starry bedtime sing-along</div>
%LYRICS%
      <div id="theend" class="cap">The End</div>
      <div id="chan" class="cap">Kids' Bedtime Picture Book Stories</div>
      <div id="fade"></div>
      <audio id="el-song" src="assets/song.mp3" data-start="0" data-duration="%DURATION%" data-track-index="1" data-volume="1"></audio>
    </div>

    <script>
      window.__timelines = window.__timelines || {};
      if (document.fonts && document.fonts.load) document.fonts.load("90px InkHand");
      var tl = gsap.timeline({ paused: true });
      var CUES = %CUES%;
      var T = %T%;
      var N = T.names;

      // ---------- helpers ----------
      function twinkle(glow, sparks, a, b) {
        var n = Math.max(1, Math.floor((b - a) / 2.2));
        tl.set(glow, { opacity: 0.7 }, a);
        tl.fromTo(glow, { scale: 0.85, opacity: 0.55 }, { scale: 1.12, opacity: 1, duration: 1.1, ease: "sine.inOut", repeat: n * 2 - 1, yoyo: true, immediateRender: a === 0 }, a);
        sparks.forEach(function (s, i) {
          var m = Math.max(1, Math.floor((b - a - 0.5 - i * 0.45) / 1.2));
          tl.fromTo(s, { scale: 0.2, opacity: 0, rotation: 0 }, { scale: 1, opacity: 1, rotation: 45, duration: 0.6, ease: "sine.inOut", repeat: m * 2 - 1, yoyo: true, immediateRender: false }, a + 0.3 + i * 0.45);
        });
      }
      function flare(glow, at) {
        tl.to(glow, { scale: 1.6, opacity: 1, duration: 0.5, ease: "power2.out" }, at);
        tl.to(glow, { scale: 1.0, opacity: 0.8, duration: 1.4, ease: "sine.inOut" }, at + 0.5);
      }
      function reveal(id, at) {
        tl.set(id, { opacity: 1 }, at);
        tl.fromTo(id, { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.9, ease: "power1.inOut", immediateRender: false }, at);
      }
      function show(id, at) { tl.set(id, { opacity: 1 }, at); }
      function burst(ids, at) {
        ids.forEach(function (s, i) {
          tl.fromTo(s, { scale: 0.2, opacity: 0, rotation: 0 }, { scale: 1.2, opacity: 1, rotation: 90, duration: 0.35, ease: "back.out(2)", immediateRender: false }, at + i * 0.08);
          tl.to(s, { opacity: 0, scale: 0.4, duration: 0.35 }, at + 0.5 + i * 0.08);
        });
      }
      // page-turn slide: the old scene slides off left over the yellow page, the new one slides in from the right
      function slideTo(from, to, t) {
        tl.to(".sc-" + from, { x: "-=1080", duration: 0.7, ease: "power2.in" }, t - 0.7);
        tl.set(".sc-" + from + ".bg", { opacity: 0 }, t);
        tl.set("#bg-" + to, { opacity: 1 }, t - 0.01);
        tl.fromTo(".sc-" + to, { x: 1080 }, { x: 0, duration: 0.7, ease: "power2.out", immediateRender: false }, t);
      }
      // star wipe: a star-shaped hole closes on the old scene and opens on the new one
      tl.set("#sw", { scale: 30, svgOrigin: "0 0" }, 0);
      function starTo(from, to, t) {
        tl.to("#sw", { scale: 0.003, duration: 0.9, ease: "power2.in" }, t - 0.9);
        tl.set(".sc-" + from, { opacity: 0 }, t);
        tl.set("#bg-" + to, { opacity: 1 }, t);
        tl.to("#sw", { scale: 30, duration: 1.0, ease: "power2.out" }, t + 0.15);
      }

      // ---------- window: verse 1 + verse 2 (Lily) ----------
      twinkle("#glow-win", ["#sp1", "#sp2", "#sp3", "#sp4"], 0, T.tr1 - 0.7);
      tl.fromTo("#title", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.8 }, 0.4);
      tl.fromTo("#sub", { opacity: 0 }, { opacity: 1, duration: 0.8 }, 1.0);
      tl.to(["#title", "#sub"], { opacity: 0, duration: 0.6 }, T.in_lily - 0.7);
      reveal(".v-win_lily", T.in_lily);
      reveal(".v-win_max", T.in_max);
      flare("#glow-win", T.v1[0] + 6.0);                       // 'like a diamond'
      // Lily tiptoes under the window on her verse, a cloud drifts past the glass
      tl.to(".v-win_lily", { x: 140, duration: 5.5, ease: "sine.inOut" }, T.v2[0] - 3.0);
      tl.set("#cloud", { x: 280, y: 280, opacity: 0 }, T.v2[0] + 9.0);
      tl.to("#cloud", { opacity: 0.95, duration: 0.8 }, T.v2[0] + 9.0);
      tl.to("#cloud", { x: 560, duration: 8, ease: "none" }, T.v2[0] + 9.0);
      tl.to("#cloud", { opacity: 0, duration: 0.8 }, T.v2[0] + 16.2);
      flare("#glow-win", N.lily);
      slideTo("win", "bed", T.tr1);

      // ---------- bed: verse 3 (Max + Bunny) ----------
      show(".v-bed_max", T.tr1 + 0.01);
      show(".v-bed_lily", T.tr1 + 0.01);
      tl.set(["#glow-lamp", "#glow-wall"], { opacity: 0.7 }, T.tr1);
      tl.to("#glow-lamp", { scale: 1.12, opacity: 1, duration: 1.4, ease: "sine.inOut", repeat: Math.floor((T.tr2 - T.tr1) / 1.4), yoyo: true }, T.tr1 + 0.5);
      reveal(".v-bed_bunny", N.bunny - 2.0);
      burst(["#bs1", "#bs2", "#bs3"], N.bunny + 1.4);
      burst(["#bs2", "#bs3", "#bs1"], N.bunny + 2.6);
      burst(["#bs3", "#bs1", "#bs2"], N.bunny + 3.8);
      flare("#glow-wall", N.bunny + 6.0);                       // 'shine a little light'
      slideTo("bed", "door", T.tr2);

      // ---------- door: verse 4 (Mommy) ----------
      [".v-door_lily", ".v-door_max", ".v-door_bunny"].forEach(function (id) { show(id, T.tr2 + 0.01); });
      tl.set("#glow-door", { opacity: 0.5 }, T.tr2);
      tl.to("#glow-door", { opacity: 0.85, duration: 1.2, ease: "sine.inOut", repeat: 3, yoyo: true }, N.mom - 7.5);
      tl.set(".v-door_mom", { x: -150 }, N.mom - 7.0);
      reveal(".v-door_mom", N.mom - 7.0);
      tl.to(".v-door_mom", { x: 0, duration: 3.0, ease: "sine.out" }, N.mom - 6.5);   // within the forward walk
      // everyone tiptoes out through the glowing door
      [".v-door_mom", ".v-door_lily", ".v-door_max", ".v-door_bunny"].forEach(function (id, i) {
        tl.to(id, { x: "-=" + (700 + 220 * i), duration: 3.2, ease: "power1.in" }, T.out + i * 0.25);   // forward tiptoe only
        tl.to(id, { opacity: 0, duration: 0.5 }, T.out + 2.8 + i * 0.25);
      });
      starTo("door", "garden", T.tr3);

      // ---------- garden: verse 5 (family) + verse 6 (goodnight) ----------
      twinkle("#glow-garden", ["#gs1", "#gs2", "#gs3", "#gs4"], T.tr3, T.tr4 - 1);
      for (var f = 0; f < 8; f++) {
        tl.fromTo("#ff" + f, { opacity: 0 }, { opacity: 1, duration: 0.7 + (f % 3) * 0.2, ease: "sine.inOut", repeat: 2 * Math.floor((T.tr4 - T.tr3) / (2 + f % 3)) - 1, yoyo: true, immediateRender: false }, T.tr3 + 0.5 + f * 0.6);
        tl.to("#ff" + f, { x: (f % 2 ? 60 : -50), y: (f % 3 ? -40 : 30), duration: 10, ease: "sine.inOut", repeat: 4, yoyo: true }, T.tr3 + 0.5 + f * 0.6);
      }
      [["mom", 0.0], ["lily", 0.4], ["max", 0.8], ["bunny", 1.2]].forEach(function (c, i) {
        var id = ".v-garden_" + c[0];
        tl.set(id, { x: -560 - 160 * i }, T.tr3 - 0.5);
        show(id, T.tr3 - 0.45);
        tl.to(id, { x: 0, duration: 3.0, ease: "sine.out" }, T.tr3 + 0.4 + c[1]);
        tl.to(id, { x: -900 - 160 * i, duration: 3.2, ease: "power1.in" }, T.home + c[1] * 0.5);
      });
      flare("#glow-garden", T.reach);                           // 'reaching up so very high'
      flare("#glow-garden", T.v6[0] + 5.5);                     // 'thank you for your little light'
      starTo("garden", "sleep", T.tr4);

      // ---------- sleeping picture + The End ----------
      tl.fromTo("#bg-sleep", { scale: 1.0 }, { scale: 1.07, duration: T.dur - T.tr4, ease: "none", immediateRender: false }, T.tr4);
      tl.to("#glow-sleep", { opacity: 0.8, duration: 1.2 }, T.tr4 + 0.6);
      tl.to("#glow-sleep", { scale: 1.18, opacity: 1, duration: 1.2, ease: "sine.inOut", repeat: 2 * Math.floor((T.dur - T.tr4) / 2.4) - 1, yoyo: true }, T.tr4 + 1.8);
      tl.to("#dim", { opacity: 0.25, duration: 3 }, T.end - 2.0);
      tl.fromTo("#theend", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 1.2 }, T.end);
      tl.fromTo("#chan", { opacity: 0 }, { opacity: 1, duration: 1.2 }, T.end + 1.8);
      tl.to("#fade", { opacity: 1, duration: 2.5 }, T.dur - 2.5);

      // ---------- lyrics ----------
      CUES.forEach(function (c, i) {
        tl.fromTo("#ly" + i, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.3 }, c[0]);
        tl.to("#ly" + i, { opacity: 0, duration: 0.25 }, Math.max(c[0] + 0.6, c[1] - 0.25));
      });
      tl.set({}, {}, T.dur);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

if __name__ == "__main__":
    build()
