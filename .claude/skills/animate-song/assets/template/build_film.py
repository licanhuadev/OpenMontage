"""Build film/index.html (HyperFrames) for a crayon-cast song episode.

Template = the Twinkle, Twinkle, Little Star film (300 s: bedroom 0-151, garden 150-263, bedtime picture 262-300).
Edit the CONFIG block, VIDS (who stands where in which block) and the JS in TEMPLATE (scenes, FX, transitions);
character moves live in plans.py (BLOCKS).

- lyric lines aligned to faster-whisper word timings (difflib over normalised words)
- each character = a chain of PRERENDERED library clips (.claude/skills/animate-song/assets/cast/<name>/library,
  idle -> move -> idle), scheduled from plans.py. No character rendering per film.

    python build_film.py
"""
import difflib
import json
import re
import shutil
import sys
from pathlib import Path

PD = Path(__file__).resolve().parents[1]           # projects/<id>
REPO = PD.parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plans import BLOCKS  # noqa: E402

CAST = REPO / ".claude" / "skills" / "animate-song" / "assets" / "cast"
FILM = PD / "film"
A = FILM / "assets"
MUS = PD / "assets" / "music"

# ====================== CONFIG (edit per episode) ======================
DURATION = 300
P2 = 150.0                                          # where song part 2 starts in the film
SONG = PD / "assets" / "music" / "song.mp3"         # the joined song (part 1 + part 2)
LYRICS = MUS / "lyrics.json"                        # {"p1": "...", "p2": "..."} as sent to ACE-Step
WORDS = [(MUS / "p1_words.json", 0.0, 0.0),         # (word-timing file, film offset, ignore words before s)
         (MUS / "p2_words.json", P2, 9.0)]          # 9.0: drop the whisper "thanks for watching" over the intro
BACKGROUNDS = ["bg_bedroom.png", "bg_garden.png", "bg_sleeping.png"]   # from assets/images/
FONT = REPO / "ink-theater" / "assets" / "patrickhand.ttf"
# =======================================================================

# ---------- lyrics -> timed lines ----------


def norm(w):
    return re.sub(r"[^a-z']", "", w.lower())


def timed_lines(lyrics, words, offset):
    lines = [l.strip() for l in lyrics.splitlines() if l.strip() and not l.strip().startswith("[")]
    lw, owner = [], []
    for i, l in enumerate(lines):
        for w in l.split():
            lw.append(norm(w))
            owner.append(i)
    tw = [norm(x["w"]) for x in words]
    sm = difflib.SequenceMatcher(None, lw, tw, autojunk=False)
    t_of = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            t_of[a + k] = words[b + k]["s"]
    starts = []
    for i in range(len(lines)):
        idx = [j for j, o in enumerate(owner) if o == i]
        hit = [(j, t_of[j]) for j in idx if j in t_of]
        if hit:
            j, t = hit[0]
            starts.append(max(0.0, t - 0.42 * (j - idx[0])))
        else:
            starts.append(None)
    # interpolate unmatched lines
    for i, s in enumerate(starts):
        if s is None:
            prev = next((starts[k] for k in range(i - 1, -1, -1) if starts[k] is not None), 0.0)
            nxt = next((starts[k] for k in range(i + 1, len(starts)) if starts[k] is not None), prev + 9)
            starts[i] = prev + (nxt - prev) / 2
    for i in range(1, len(starts)):  # keep monotonic
        starts[i] = max(starts[i], starts[i - 1] + 1.2)
    out = []
    for i, (l, s) in enumerate(zip(lines, starts)):
        end = starts[i + 1] if i + 1 < len(starts) else s + 6.0
        end = min(end, s + 7.0)
        out.append((round(s + offset - 0.15, 2), round(end + offset - 0.2, 2), l))
    return out


def lyric_cues():
    ly = json.loads(LYRICS.read_text(encoding="utf-8"))
    out = []
    for part, (path, offset, skip) in zip(("p1", "p2"), WORDS):
        w = json.loads(path.read_text(encoding="utf-8"))
        w = [x for x in w[list(w)[0]] if x["s"] > skip]
        out += timed_lines(ly[part], w, offset)
    return out


# ---------- layout ----------
SIZE = {"mom": (720, 960), "lily": (570, 760), "max": (480, 640), "bunny": (372, 496)}
FEET = 0.875  # feet sit at 87.5% of the clip height


def place(cid, cx, feet_y):
    w, h = SIZE[cid]
    return int(cx - w / 2), int(feet_y - FEET * h), w, h


# (id, character, start, duration, cx, feet_y)
VIDS = [
    ("bed_mom", "mom", 113.5, 36.5, 330, 995),
    ("bed_lily", "lily", 4.0, 146.0, 830, 985),
    ("bed_max", "max", 11.5, 138.5, 1040, 990),
    ("bed_bunny", "bunny", 83.5, 66.5, 1270, 690),
    ("garden_mom", "mom", P2, 113.0, 560, 1000),
    ("garden_lily", "lily", P2, 113.0, 830, 1000),
    ("garden_max", "max", P2, 113.0, 1070, 1005),
    ("garden_bunny", "bunny", P2, 113.0, 1290, 1008),
]


def schedule(block):
    """Plan segments (global seconds) -> [(clip, start, dur)] covering the block, using library clip lengths."""
    ch, t0, t1, _, segs = BLOCKS[block]
    L = json.loads((CAST / ch / "library" / "library.json").read_text())["clips"]
    out, cur = [], t0

    def idle_fill(a, b):
        t = a
        while b - t >= L["idle_breathe"]:
            out.append(("idle_breathe", t, L["idle_breathe"]))
            t += L["idle_breathe"]
        while b - t > 1 / 30:
            d = min(L["idle_static"], b - t)
            out.append(("idle_static", t, d))
            t += d

    for sg in sorted(segs, key=lambda x: x["a"]):
        a = max(sg["a"], cur)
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
    return ch, [(c, round(a, 3), round(d, 3)) for c, a, d in out]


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

    vids_html, track, sched = [], 2, {}
    for vid, cid, st, du, cx, fy in VIDS:
        l, t, w, h = place(cid, cx, fy)
        ch, pieces = schedule(vid)
        sched[vid] = pieces
        for clip, a, d in pieces:
            vids_html.append(
                f'      <video id="c{track}" class="actor v-{vid}" src="assets/lib/{ch}/{clip}.webm" muted playsinline '
                f'data-start="{a}" data-duration="{d}" data-track-index="{track}" '
                f'style="left:{l}px;top:{t}px;width:{w}px;height:{h}px"></video>')
            track += 1
    (PD / "artifacts" / "library_schedule.json").write_text(json.dumps(sched, indent=1), encoding="utf-8")
    lyr_html = [f'      <div id="ly{i}" class="cap lyric">{txt}</div>' for i, (_, _, txt) in enumerate(cues)]
    flies = "\n".join(f'      <div id="ff{i}" class="fly" style="left:{x}px;top:{y}px"></div>'
                      for i, (x, y) in enumerate([(420, 720), (610, 640), (900, 700), (1180, 650), (1420, 720),
                                                  (1650, 660), (1500, 560), (760, 560)]))

    clip_lens = json.loads((CAST / "lily" / "library" / "library.json").read_text())["clips"]   # same for every character
    html = TEMPLATE.replace("%VIDS%", "\n".join(vids_html)).replace("%LYRICS%", "\n".join(lyr_html)) \
        .replace("%FLIES%", flies).replace("%FWD%", json.dumps(clip_lens)) \
        .replace("%CUES%", json.dumps([[a, b] for a, b, _ in cues])).replace("%DURATION%", f"{DURATION:g}")
    (FILM / "index.html").write_text(html, encoding="utf-8")
    print("film written:", len(cues), "lyric lines,", track - 2, "library clips")


TEMPLATE = r"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      @font-face { font-family: "InkHand"; src: url("assets/patrickhand.ttf") format("truetype"); font-display: block; }
      html, body { width: 1920px; height: 1080px; overflow: hidden; background: #1d2a5c; }
      #root { position: relative; width: 1920px; height: 1080px; overflow: hidden; background: #1d2a5c; }
      .bg { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; transform-origin: 50% 50%; }
      .glow { position: absolute; border-radius: 50%;
              background: radial-gradient(circle, rgba(255,240,150,0.85) 0%, rgba(255,230,120,0.35) 38%, rgba(255,230,120,0) 70%); }
      .spark { position: absolute; width: 34px; height: 34px; opacity: 0; }
      .spark::before, .spark::after { content: ""; position: absolute; left: 15px; top: 0; width: 4px; height: 34px; border-radius: 2px; background: #fff6c2; }
      .spark::after { transform: rotate(90deg); }
      .actor { position: absolute; transform-origin: 50% 87.5%; opacity: 0; }
      .fly { position: absolute; width: 14px; height: 14px; border-radius: 50%; opacity: 0;
             background: radial-gradient(circle, #fffbd0 0%, #f6e35a 45%, rgba(246,227,90,0) 72%); }
      #cloud { position: absolute; left: 0; top: 0; width: 200px; height: 80px; opacity: 0; }
      #cloud i { position: absolute; background: #f3f1ff; border-radius: 50%; box-shadow: 0 0 6px #c9c6e8; }
      #shoot { position: absolute; left: 0; top: 0; width: 260px; height: 5px; border-radius: 3px; opacity: 0;
               background: linear-gradient(90deg, rgba(255,250,200,0), #fffbe0); transform-origin: 100% 50%; }
      #dim { position: absolute; inset: 0; background: #0d1640; opacity: 0; }
      .cap { position: absolute; font-family: "InkHand", cursive; opacity: 0; text-align: center; white-space: nowrap; }
      #title { left: 900px; top: 74px; width: 1000px; font-size: 88px; color: #39406e;
               text-shadow: 0 0 10px #fffaf0, 0 0 4px #fffaf0, 3px 3px 0 #fffaf0; }
      #sub { left: 900px; top: 180px; width: 1000px; font-size: 44px; color: #8a6d4a; text-shadow: 0 0 6px #fffaf0; }
      .lyric { left: 160px; top: 990px; width: 1600px; font-size: 72px; color: #fffaf0;
               text-shadow: 0 0 6px #5a3d1e, 2px 2px 0 #5a3d1e, -2px 2px 0 #5a3d1e, 2px -2px 0 #5a3d1e, -2px -2px 0 #5a3d1e; }
      #theend { left: 0; top: 380px; width: 1920px; font-size: 150px; color: #fff6c2;
                text-shadow: 0 0 18px #2a2f6e, 4px 4px 0 #2a2f6e, -3px 3px 0 #2a2f6e; }
      #chan { left: 0; top: 590px; width: 1920px; font-size: 56px; color: #fffaf0; text-shadow: 0 0 10px #2a2f6e, 2px 2px 0 #2a2f6e; }
      #fade { position: absolute; inset: 0; background: #1d2a5c; opacity: 0; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%DURATION%" data-width="1920" data-height="1080">
      <img id="bg-bed" class="bg" src="assets/bg_bedroom.png" alt="" />
      <div id="glow-bed" class="glow" style="left:300px;top:110px;width:260px;height:260px"></div>
      <div id="sp1" class="spark" style="left:285px;top:150px"></div>
      <div id="sp2" class="spark" style="left:540px;top:175px"></div>
      <div id="sp3" class="spark" style="left:330px;top:330px"></div>
      <div id="sp4" class="spark" style="left:510px;top:300px"></div>
      <div id="cloud"><i style="left:20px;top:28px;width:70px;height:46px"></i><i style="left:60px;top:8px;width:80px;height:62px"></i><i style="left:115px;top:26px;width:70px;height:46px"></i></div>
      <div id="bs1" class="spark" style="left:1253px;top:230px"></div>
      <div id="bs2" class="spark" style="left:1200px;top:260px"></div>
      <div id="bs3" class="spark" style="left:1310px;top:255px"></div>
      <img id="bg-garden" class="bg" src="assets/bg_garden.png" alt="" style="clip-path: inset(0 0 0 100%)" />
      <div id="glow-garden" class="glow" style="left:820px;top:60px;width:320px;height:320px;opacity:0"></div>
      <div id="gs1" class="spark" style="left:830px;top:110px"></div>
      <div id="gs2" class="spark" style="left:1100px;top:140px"></div>
      <div id="gs3" class="spark" style="left:880px;top:320px"></div>
      <div id="gs4" class="spark" style="left:1080px;top:300px"></div>
      <div id="shoot"></div>
%FLIES%
%VIDS%
      <img id="bg-sleep" class="bg" src="assets/bg_sleeping.png" alt="" style="opacity:0" />
      <div id="glow-sleep" class="glow" style="left:360px;top:120px;width:230px;height:230px;opacity:0"></div>
      <div id="dim"></div>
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
      var CLIP = %FWD%;   // library clip lengths: <move> (forward half) and <move>_rev

      // ---------- helpers ----------
      function twinkle(glow, sparks, a, b) {
        var n = Math.max(1, Math.floor((b - a) / 2.2));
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
        tl.fromTo(id, { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.9, ease: "power1.inOut" }, at);
      }
      function show(id, at) { tl.set(id, { opacity: 1 }, at); }
      function slide(id, at, dur, x, ease) { tl.to(id, { x: x, duration: dur, ease: ease || "none" }, at); }
      // travel on a round-trip move: slide only while the forward half plays (the reversed half steps backwards),
      // `trips` round trips from `at` (= the move's start in plans.py); full=true slides through both halves
      // (hops look the same reversed).
      function travel(id, at, move, dx, trips, full) {
        var f = CLIP[move], r = CLIP[move + "_rev"] || 0, per = dx / trips;
        for (var k = 0; k < trips; k++) {
          tl.to(id, { x: (per >= 0 ? "+=" : "-=") + Math.abs(per), duration: full ? f + r : f, ease: "sine.inOut" }, at + k * (f + r));
        }
      }
      function burst(ids, at) {
        ids.forEach(function (s, i) {
          tl.fromTo(s, { scale: 0.2, opacity: 0, rotation: 0 }, { scale: 1.2, opacity: 1, rotation: 90, duration: 0.35, ease: "back.out(2)", immediateRender: false }, at + i * 0.08);
          tl.to(s, { opacity: 0, scale: 0.4, duration: 0.35 }, at + 0.5 + i * 0.08);
        });
      }

      // ---------- bedroom 0-151 ----------
      twinkle("#glow-bed", ["#sp1", "#sp2", "#sp3", "#sp4"], 0, 150);
      tl.fromTo("#title", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.8 }, 0.4);
      tl.fromTo("#sub", { opacity: 0 }, { opacity: 1, duration: 0.8 }, 1.0);
      tl.to(["#title", "#sub"], { opacity: 0, duration: 0.6 }, 9.0);
      reveal(".v-bed_lily", 4.4);
      reveal(".v-bed_max", 11.6);
      // Lily tiptoes to the window (verse 2)
      travel(".v-bed_lily", 40.0, "shuffle", -380, 1);
      travel(".v-bed_lily", 73.5, "shuffle", -180, 1);
      // a crayon cloud drifts across the window glass ('clouds go past')
      tl.set("#cloud", { x: 80, y: 150, opacity: 0 }, 49.0);
      tl.to("#cloud", { opacity: 0.95, duration: 0.8 }, 49.0);
      tl.to("#cloud", { x: 420, duration: 9, ease: "none" }, 49.0);
      tl.to("#cloud", { opacity: 0, duration: 0.8 }, 57.2);
      // Bunny colours in on the bed and hops one, two, three
      reveal(".v-bed_bunny", 83.6);
      burst(["#bs1", "#bs2", "#bs3"], 85.6);
      burst(["#bs2", "#bs3", "#bs1"], 87.8);
      burst(["#bs3", "#bs1", "#bs2"], 90.0);
      // Bunny hops down from the bed before the tiptoe out
      tl.to(".v-bed_bunny", { x: -200, duration: 1.0, ease: "none" }, 131.0);
      tl.to(".v-bed_bunny", { y: 295, duration: 1.0, ease: "power2.in" }, 131.0);
      // Mom colours in at the left and walks in
      tl.set(".v-bed_mom", { x: -700 }, 113.5);
      show(".v-bed_mom", 113.55);
      travel(".v-bed_mom", 113.6, "walk", 700, 1);
      // everyone tiptoes out to the left
      [".v-bed_mom", ".v-bed_lily", ".v-bed_max", ".v-bed_bunny"].forEach(function (id) {
        travel(id, 136.0, "shuffle", -1500, 2);
      });

      // ---------- crayon wipe to the garden 149.4-151 ----------
      tl.to("#bg-garden", { clipPath: "inset(0 0 0 0%)", duration: 1.6, ease: "power1.inOut" }, 149.4);
      twinkle("#glow-garden", ["#gs1", "#gs2", "#gs3", "#gs4"], 150.5, 262);
      tl.set("#glow-garden", { opacity: 0.8 }, 150.5);
      // fireflies blink
      for (var f = 0; f < 8; f++) {
        tl.fromTo("#ff" + f, { opacity: 0 }, { opacity: 1, duration: 0.7 + (f % 3) * 0.2, ease: "sine.inOut", repeat: 2 * Math.floor(100 / (2 + f % 3)) - 1, yoyo: true }, 151 + f * 0.6);
        tl.to("#ff" + f, { x: (f % 2 ? 60 : -50), y: (f % 3 ? -40 : 30), duration: 12, ease: "sine.inOut", repeat: 8, yoyo: true }, 151 + f * 0.6);
      }
      // the family comes out of the glowing door (left) onto the lawn
      [[".v-garden_mom", -480, 150.5, "walk"], [".v-garden_lily", -700, 151.0, "walk"], [".v-garden_max", -900, 151.5, "run"], [".v-garden_bunny", -1100, 152.0, "jump"]].forEach(function (c) {
        tl.set(c[0], { x: c[1] }, 150);
        show(c[0], 150.2);
        travel(c[0], c[2], c[3], -c[1], 1, c[3] === "jump");
      });
      flare("#glow-garden", 177.6);
      // shooting star + parade (instrumental)
      tl.set("#shoot", { x: 1500, y: 120, rotation: 160, opacity: 0 }, 195.5);
      tl.to("#shoot", { opacity: 1, duration: 0.2 }, 195.5);
      tl.to("#shoot", { x: 700, y: 380, duration: 1.4, ease: "power1.in" }, 195.5);
      tl.to("#shoot", { opacity: 0, duration: 0.4 }, 196.6);
      [".v-garden_mom", ".v-garden_lily", ".v-garden_max", ".v-garden_bunny"].forEach(function (id) {
        tl.to(id, { x: 260, duration: 10, ease: "sine.inOut" }, 195.0);
        tl.to(id, { x: 0, duration: 4, ease: "sine.inOut" }, 206.0);
      });
      // quiet stanza: slow push toward the star, star brightens on 'twinkle'
      tl.to("#root", { duration: 0.01 }, 205);
      flare("#glow-garden", 223.8);
      flare("#glow-garden", 230.1);
      // goodnight, back inside through the door
      [".v-garden_mom", ".v-garden_lily", ".v-garden_max", ".v-garden_bunny"].forEach(function (id) {
        travel(id, 250.0, "walk", -1500, 2);
      });

      // ---------- bedtime picture 262-300 ----------
      tl.to("#bg-sleep", { opacity: 1, duration: 2.0, ease: "sine.inOut" }, 261.5);
      tl.fromTo("#bg-sleep", { scale: 1.0 }, { scale: 1.08, duration: 38, ease: "none" }, 262);
      tl.to("#glow-sleep", { opacity: 0.7, duration: 1.5 }, 263);
      tl.to("#glow-sleep", { scale: 1.18, opacity: 1, duration: 1.2, ease: "sine.inOut", repeat: 4, yoyo: true }, 264.5);
      flare("#glow-sleep", 271.0);
      tl.to("#glow-sleep", { scale: 1.18, opacity: 1, duration: 1.2, ease: "sine.inOut", repeat: 19, yoyo: true }, 273.0);
      tl.to("#dim", { opacity: 0.32, duration: 4 }, 279);
      tl.fromTo("#theend", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 1.2 }, 283.5);
      tl.fromTo("#chan", { opacity: 0 }, { opacity: 1, duration: 1.2 }, 286.5);
      tl.to("#fade", { opacity: 1, duration: 3 }, 297);

      // ---------- lyrics ----------
      CUES.forEach(function (c, i) {
        tl.fromTo("#ly" + i, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.3 }, c[0]);
        tl.to("#ly" + i, { opacity: 0, duration: 0.25 }, Math.max(c[0] + 0.6, c[1] - 0.25));
      });
      tl.set({}, {}, %DURATION%);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

if __name__ == "__main__":
    build()
