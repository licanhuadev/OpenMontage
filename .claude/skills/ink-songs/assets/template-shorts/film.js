/*
 * EPISODE: Rain, Rain, Go Away — YouTube Shorts edition (1080x1920 portrait, 2:43).
 * Its own continuous ACE-Step take (seed 7, 112 bpm), choreographed directly to it.
 *   1. SCENERY      — world coords; room set x 0..1920, garden set x 1920..3840, ground y=900
 *   2. PLANS        — per character: draw-in time, mocap segments, x position keyframes
 *   3. LYRICS       — [start, end, text] from the take's word timings
 *   4. CAMERA       — portrait camera; jumps only hidden inside transitions
 *   5. TRANSITIONS  — page slide / star wipe in the song's instrumental breaks
 *
 * Song map (vocals):  Lily 9-26 | Max 31-48 | Mommy 53-70 | Family 75-91 |
 *                     Bridge 96-113 | Chorus 118-135 | instrumental celebration 135-160
 */
(function () {
  "use strict";
  window.buildFilm = function () {
    var K = window.InkFamily, C = K.C, M = K.moves, seg = M.seg;
    var DUR = 163;
    var f = K.film({ duration: DUR, ground: 900 }), G = f.ground;
    var $ = function (id) { return document.getElementById(id); };
    var world = $("world"), room = $("room"), outside = $("outside"), garden = $("garden");
    var roomInk = K.el("g", { filter: "url(#boil)" }, room), gardenInk = K.el("g", { filter: "url(#boil)" }, garden);

    // transition times (seconds): [time, type]. Camera/positions may jump exactly at these.
    var SLIDE1 = 28.0, SLIDE2 = 49.5, SLIDE3 = 71.5, STAR = 115.0;
    var TRANS = [[SLIDE1, "slide"], [SLIDE2, "slide"], [SLIDE3, "slide"], [STAR, "star"]];
    var J = 0.001; // "instant" keyframe step

    // ======================= 1. SCENERY =======================
    // --- set A: the room ---
    f.ink([[60, G + 2], [960, G + 6], [1900, G]], 3, "#b9b2a4", roomInk, 0.1, 1.0, 3, 1.4);          // floor
    K.windowFrame(f, roomInk, { x: 160, y: 170, w: 600, h: 474, at: 0.2 });
    var BENCH_TOP = G - K.SIT_HIP * K.DESIGN.lily.scale + 6;                                          // Lily's window bench
    [[[880, BENCH_TOP], [1060, BENCH_TOP]], [[880, BENCH_TOP], [880, G]], [[1060, BENCH_TOP], [1060, G]], [[880, BENCH_TOP + 30], [1060, BENCH_TOP + 30]]]
      .forEach(function (s, i) { f.ink(s, i ? 4 : 5, C.INK, roomInk, 1.0 + i * 0.2, 0.45, 40 + i, 1.1); });
    var benchFill = K.el("rect", { x: 882, y: BENCH_TOP, width: 176, height: G - BENCH_TOP, fill: "#efe3d0", opacity: 0 }); room.insertBefore(benchFill, roomInk);
    f.tl.to(benchFill, { opacity: 0.85, duration: 0.6 }, 1.6);
    f.fadeIn(K.el("path", { d: "M 890 " + (BENCH_TOP - 2) + " Q 970 " + (BENCH_TOP - 26) + " 1050 " + (BENCH_TOP - 2), fill: "#f2d7dc", stroke: C.INK, "stroke-width": 4, opacity: 0 }, roomInk), 2.0, 0.5);
    [[[1700, G], [1700, 400]], [[1700, 400], [1860, 400]], [[1860, 400], [1860, G]]].forEach(function (s, i) { f.ink(s, 5, C.INK, roomInk, 1.2 + i * 0.2, 0.5, 60 + i, 1.2); }); // door
    f.fadeIn(K.el("circle", { cx: 1835, cy: 660, r: 8, fill: C.INK, opacity: 0 }, roomInk), 1.9, 0.3);
    f.ink([[1080, 250], [1260, 250], [1260, 380], [1080, 380], [1080, 250]], 4, C.INK, roomInk, 9.0, 0.8, 70, 1.0);   // picture frame (after the title)
    f.drawOn(K.stroke("M 1130 345 L 1170 300 L 1200 330 L 1220 310 L 1240 345", 3, C.GREY, roomInk), 9.6, 0.6);

    // --- outside the window (clipped by #winClip): rain -> storm -> sun + rainbow in the bridge ---
    var skyGlow = K.el("rect", { x: 160, y: 170, width: 600, height: 474, fill: "#fff6d8", opacity: 0 }, outside);
    f.onRender(function (t) { skyGlow.setAttribute("opacity", K.ss(99, 107, t)); });
    K.sun(f, outside, { cx: 640, cy: 260, r: 52, appear: 104.5 });
    K.rainbow(f, outside, { cx: 460, cy: 720, r: 360, band: 24, at: 108.4 });
    K.clouds(f, outside, [[300, 240, 1.15], [540, 220, 1.35], [700, 262, 1.0], [420, 300, 0.8]], { appear: 0.6, leaveAt: 100.5, shakeAt: 79.0 });
    K.lightning(f, outside, { x: 160, y: 170, w: 600, h: 474, at: 79.0 });
    K.rain(f, outside, { x: 160, y: 170, w: 600, h: 474, level: [[0.8, 0], [4, 0.55], [30, 0.6], [34, 1], [86, 1], [92, 0.5], [97, 0.25], [99.5, 0.08], [101, 0]] });

    // --- set B: the garden (revealed by the star wipe) ---
    f.ink([[1880, G + 2], [2880, G + 7], [3860, G]], 4, C.GRASS, gardenInk, null, 0, 90, 1.6);
    K.sun(f, gardenInk, { cx: 3250, cy: -230, r: 80 });
    K.rainbow(f, garden, { cx: 2880, cy: 905, r: 860, band: 26, at: 116.0 });
    K.tree(f, gardenInk, 3800);
    var PUD = { mom: 2560, lily: 2880, max: 3200 };
    K.puddles(gardenInk, G, [[2560, 130], [2880, 130], [3200, 130], [2250, 80]]);
    K.flowers(f, gardenInk, [2400, 2460, 2720, 2770, 3040, 3090, 3370, 3440, 2300], 137.5);
    K.birds(f, $("fx"), { start: 139, dur: 15, x0: 1960, x1: 3840, y: 230 });

    // ======================= 2. PLANS (mocap only) =======================
    var JU = M.jumps, W = M.waves;
    var cast = K.cast(f, $("cast"), {
      lily: {                                  // hero: waves on "Little Lily" (18)
        draw: 2.2,
        segs: [M.sitDown(6.6), M.sitHold(9.0, 15.4), M.sitUp(15.4), seg("wave", 18.0, 2.5), M.sitDown(21.0), M.sitHold(23.4, 72.4), M.sitUp(72.4),
          seg("march", 75, 16), seg("walk", 92, 4), seg("wave", 100, 2.5), seg("wave", 108.5, 2.5),
          seg("wave", 121.6, 2.5)].concat(JU([127.2, 131.6, 136.2, 140.2]), [seg("dance_spin", 144, 6.5)], W([151, 155.5])),
        x: [[0, 970], [92, 970], [96, 830], [STAR - J, 830], [STAR, PUD.lily]],
      },
      max: {                                   // hero: waves on "Little Max" (40), Bunny droops on "come again"
        draw: 28.4,
        bunnyDroop: [[34.4, 38.6]],
        segs: [seg("march", 31.2, 6), seg("wave", 39.9, 2.5)].concat(JU([43.4]),
          [seg("twist", 55.8, 4.7), seg("wave", 66.0, 2.5), seg("march", 75, 16), seg("twist", 96, 4.77)], JU([104.2, 108.6]),
          [seg("wave", 122.0, 2.5)], JU([127.4, 131.8]), [seg("kick", 136, 6, { loop: false })], JU([142.4]), [seg("twist", 146, 4.7)], W([151.4, 155.8])),
        x: [[0, 1340], [31.2, 1340], [37, 1240], [STAR - J, 1240], [STAR, PUD.max]],
      },
      mom: {                                   // hero: dance_glide on "Mommy wants to play" (61.5)
        draw: 49.7,
        segs: [seg("walk", 53.0, 5), seg("dance_glide", 61.4, 8.6), seg("march", 75, 16), seg("dance_spin", 96, 8), seg("wave", 108.6, 2.5),
          seg("wave", 121.6, 2.5)].concat(JU([127.6, 131.9, 137.0]), [seg("dance_glide", 141, 8.5)], W([151.2, 155.6])),
        x: [[0, 1620], [53, 1620], [58, 1520], [STAR - J, 1520], [STAR, PUD.mom]],
      },
    });
    K.splashes(f, $("fx"), cast.events("jump", STAR).concat(cast.events("kick", STAR).map(function (e) { e.x += 30; return e; })));

    // ======================= 3. LYRICS =======================
    var LY = [
      [9.0, 13.0, "Rain, rain, go away"], [13.0, 17.6, "Come again another day"], [17.8, 21.2, "Little Lily wants to play"], [21.2, 26.0, "Rain, rain, go away"],
      [31.0, 34.2, "Rain, rain, go away"], [34.2, 39.7, "Come again another day"], [39.8, 43.0, "Little Max wants to play"], [43.0, 47.5, "Rain, rain, go away"],
      [53.0, 56.0, "Rain, rain, go away"], [56.0, 61.3, "Come again another day"], [61.4, 65.3, "Mommy wants to play"], [65.3, 69.8, "Rain, rain, go away"],
      [75.0, 79.0, "Rain, rain, go away"], [79.0, 83.3, "Come again another day"], [83.4, 87.6, "All the family wants to play"], [87.6, 91.4, "Rain, rain, go away"],
      [96.4, 99.7, "Pitter, patter, drip and drop"], [99.7, 103.9, "Listen, now the raindrops stop"], [103.9, 108.3, "Peek outside, the clouds go by"], [108.3, 113.0, "Look! A rainbow in the sky!"],
      [117.9, 121.5, "Rain, rain, went away"], [121.5, 127.2, "Sunshine came out to play"], [127.2, 131.7, "Now we all can jump and play"], [131.7, 135.4, "Hooray, hooray, hooray!"],
    ];
    K.lyrics(f, $("lyrics"), LY);
    K.chant(f, $("lyrics"), "Hooray!", [[136.0, 139.6], [140.0, 143.6], [144.0, 147.6]]);
    K.bookends(f, { titleOut: 8.3, endAt: 151.0 });

    // ======================= 4. CAMERA (portrait) =======================
    // screen = (world - [cx, cy]) * s + [540, 960]; smoothstep between keys
    var CAM = [
      [0, 700, 560, 1.0], [SLIDE1 - J, 700, 560, 1.0],          // window + Lily
      [SLIDE1, 1000, 560, 1.0], [SLIDE2 - J, 1000, 560, 1.0],   // Lily + Max
      [SLIDE2, 1300, 560, 1.0], [SLIDE3 - J, 1300, 560, 1.0],   // Mom by the door
      [SLIDE3, 1000, 475, 0.8], [91, 1000, 475, 0.8],           // the whole family + lightning
      [95, 945, 428, 0.72], [STAR - J, 945, 428, 0.72],          // window: rain stops, sun, rainbow
      [STAR, 2880, 522, 0.9], [DUR, 2880, 522, 0.9],            // garden
    ];
    f.onRender(function (t) {
      var i = 1; while (i < CAM.length - 1 && t > CAM[i][0]) i++;
      var a = CAM[i - 1], b = CAM[i], k = K.ss(a[0], b[0], t);
      world.setAttribute("transform", "translate(540,960) scale(" + K.lerp(a[3], b[3], k) + ") translate(" + (-K.lerp(a[1], b[1], k)) + "," + (-K.lerp(a[2], b[2], k)) + ")");
    });

    // ======================= 5. TRANSITIONS =======================
    // slide: scene slides off left over sunny yellow, next scene slides in from the right
    // star:  picture closes into a star, the next scene opens out of a star
    var scene = $("scene"), HALF = 0.8;
    function starPoly(R) {
      var pts = [];
      for (var i = 0; i < 10; i++) { var r = i % 2 ? R * 0.5 : R, a = -Math.PI / 2 + i * Math.PI / 5; pts.push((540 + Math.cos(a) * r).toFixed(1) + "px " + (1100 + Math.sin(a) * r).toFixed(1) + "px"); }
      return "polygon(" + pts.join(",") + ")";
    }
    f.onRender(function (t) {
      var tx = 0, clip = "none";
      TRANS.forEach(function (tr) {
        var c = tr[0];
        if (t < c - HALF || t > c + HALF) return;
        var out = t < c, u = out ? (t - (c - HALF)) / HALF : (t - c) / HALF;
        if (tr[1] === "slide") tx = out ? -1080 * u * u * u : 1080 * Math.pow(1 - u, 3);
        else { var e = u * u * (3 - 2 * u); clip = starPoly(2500 * (out ? 1 - e : e)); }
      });
      scene.style.transform = tx ? "translateX(" + tx.toFixed(1) + "px)" : "none";
      scene.style.clipPath = clip;
    });

    return f.finish();
  };
})();
