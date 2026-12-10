/*
 * EPISODE: Rain, Rain, Go Away (reference episode for the Kids' Ink Sing-Along series)
 * Copy this file for a new song and edit only the EPISODE sections:
 *   1. SCENERY   — what is drawn and when (world coords; 1920x1080 per "set", ground y=900)
 *   2. PLANS     — per character: draw-in time, mocap segments, x position keyframes
 *   3. LYRICS    — [start, end, text] from the song's word timings (song_words.py)
 *   4. CAMERA    — push-ins / pans
 * Everything reusable (cast, mocap engine, rain, sun, rainbow, splashes...) is in kit/ink-family.js.
 */
(function () {
  "use strict";
  window.buildFilm = function () {
    var K = window.InkFamily, C = K.C, M = K.moves, seg = M.seg;
    var f = K.film({ duration: 300, ground: 900 }), G = f.ground, T = f.T;
    var $ = function (id) { return document.getElementById(id); };
    var world = $("world"), room = $("room"), outside = $("outside"), garden = $("garden");
    var roomInk = K.el("g", { filter: "url(#boil)" }, room), gardenInk = K.el("g", { filter: "url(#boil)" }, garden);

    // ======================= 1. SCENERY =======================
    // --- set A: the room (world x 0..1920) ---
    f.ink([[60, G + 2], [960, G + 6], [1900, G]], 3, "#b9b2a4", roomInk, 0.1, 1.0, 3, 1.4);          // floor
    K.windowFrame(f, roomInk, { x: 160, y: 170, w: 600, h: 474, at: 0.2 });
    var BENCH_TOP = G - K.SIT_HIP * K.DESIGN.lily.scale + 6;                                          // Lily's window bench = her sitting hip height
    [[[880, BENCH_TOP], [1060, BENCH_TOP]], [[880, BENCH_TOP], [880, G]], [[1060, BENCH_TOP], [1060, G]], [[880, BENCH_TOP + 30], [1060, BENCH_TOP + 30]]]
      .forEach(function (s, i) { f.ink(s, i ? 4 : 5, C.INK, roomInk, 12.0 + i * 0.25, 0.5, 40 + i, 1.1); });
    var benchFill = K.el("rect", { x: 882, y: BENCH_TOP, width: 176, height: G - BENCH_TOP, fill: "#efe3d0", opacity: 0 }); room.insertBefore(benchFill, roomInk);
    f.tl.to(benchFill, { opacity: 0.85, duration: 0.8 }, 12.6);
    f.fadeIn(K.el("path", { d: "M 890 " + (BENCH_TOP - 2) + " Q 970 " + (BENCH_TOP - 26) + " 1050 " + (BENCH_TOP - 2), fill: "#f2d7dc", stroke: C.INK, "stroke-width": 4, opacity: 0 }, roomInk), 13.2, 0.6);
    [[[1700, G], [1700, 400]], [[1700, 400], [1860, 400]], [[1860, 400], [1860, G]]].forEach(function (s, i) { f.ink(s, 5, C.INK, roomInk, 1.2 + i * 0.2, 0.5, 60 + i, 1.2); }); // door
    f.fadeIn(K.el("circle", { cx: 1835, cy: 660, r: 8, fill: C.INK, opacity: 0 }, roomInk), 1.9, 0.3);
    f.ink([[1280, 250], [1460, 250], [1460, 380], [1280, 380], [1280, 250]], 4, C.INK, roomInk, 19.6, 0.8, 70, 1.0);   // picture frame (after title fades)
    f.drawOn(K.stroke("M 1330 345 L 1370 300 L 1400 330 L 1420 310 L 1440 345", 3, C.GREY, roomInk), 20.2, 0.6);

    // --- outside the window (clipped by #winClip) ---
    var skyGlow = K.el("rect", { x: 160, y: 170, width: 600, height: 474, fill: "#fff6d8", opacity: 0 }, outside);
    f.onRender(function (t) { skyGlow.setAttribute("opacity", K.ss(186, 200, t)); });
    K.sun(f, outside, { cx: 640, cy: 260, r: 52, appear: 199 });
    K.rainbow(f, outside, { cx: 460, cy: 720, r: 360, band: 24, at: 205.3 });
    K.clouds(f, outside, [[300, 240, 1.15], [540, 220, 1.35], [700, 262, 1.0], [420, 300, 0.8]], { appear: 0.6, leaveAt: 193, shakeAt: 127.6 });
    K.lightning(f, outside, { x: 160, y: 170, w: 600, h: 474, at: 127.6 });
    K.rain(f, outside, { x: 160, y: 170, w: 600, h: 474, level: [[0.8, 0], [4, 0.55], [60, 0.6], [64, 1], [136, 1], [146, 0.5], [165, 0.25], [190, 0.15], [197, 0.05], [199, 0]] });

    // --- set B: the garden (world x 1920..3840) ---
    f.ink([[1880, G + 2], [2880, G + 7], [3860, G]], 4, C.GRASS, gardenInk, null, 0, 90, 1.6);
    K.sun(f, gardenInk, { cx: 3620, cy: 190, r: 70 });
    K.rainbow(f, garden, { cx: 2880, cy: 905, r: 860, band: 26, at: 205.3 });
    K.tree(f, gardenInk, 3800);
    var PUD = { mom: 2560, lily: 2880, max: 3200 };
    K.puddles(gardenInk, G, [[2560, 130], [2880, 130], [3200, 130], [2250, 80]]);
    K.flowers(f, gardenInk, [2400, 2460, 2720, 2770, 3040, 3090, 3370, 3440, 2300], 268);
    K.birds(f, $("fx"), { start: 249, dur: 15, x0: 1960, x1: 3840, y: 230 });

    // ======================= 2. PLANS (mocap only) =======================
    var J = M.jumps, W = M.waves;
    var cast = K.cast(f, $("cast"), {
      mom: {
        draw: 68.0,
        segs: [seg("walk", 70.5, 5), seg("dance_glide", 76, 10), seg("walk", 86, 11), seg("march", 124, 22), seg("dance_spin", 171, 18), seg("wave", 205.5, 2.5), seg("run", 210, 12)]
          .concat(J([232, 238, 243]), [seg("dance_glide", 248.5, 18.5)], W([268, 274.5, 281.5])),
        x: [[0, 1620], [70.5, 1620], [75.5, 1520], [86, 1520], [91.5, 1660], [97, 1520], [210, 1520], [222, PUD.mom]],
      },
      lily: {
        draw: 15.0,
        segs: [M.sitDown(21.0), M.sitHold(23.4, 26.0), M.sitUp(26.0), seg("wave", 28.4, 2.5), M.sitDown(32.0), M.sitHold(34.4, 76.0), M.sitUp(76.0), seg("wave", 78.4, 2.5),
          seg("twist", 86, 9.5), seg("march", 124, 22), seg("walk", 150, 4), seg("wave", 154, 2.5), seg("wave", 159, 2.5),
          seg("dance_spin", 171, 18), seg("wave", 198, 2.5), seg("wave", 205.5, 2.5), seg("run", 210, 12)]
          .concat(J([227, 235, 240, 244]), [seg("run", 231, 3.5), seg("dance_spin", 248.5, 18.5)], W([268, 275, 281])),
        x: [[0, 970], [150, 970], [154, 830], [210, 830], [222, PUD.lily]],
      },
      max: {
        draw: 44.0,
        bunnyDroop: [[108.8, 112.0]],
        segs: [seg("march", 46.3, 6), seg("wave", 52.6, 2.5), seg("march", 55.5, 6)].concat(J([62]),
          [seg("twist", 78, 4.7), seg("shuffle", 86, 12), seg("wave", 103, 2.5)], J([112, 117]),
          [seg("march", 124, 22), seg("twist", 171, 18)], J([201, 206]), [seg("run", 210, 12)], J([226]),
          [seg("kick", 230, 6, { loop: false })], J([237, 241.5]), [seg("twist", 248.5, 18.5)], W([268.5, 276, 282])),
        x: [[0, 1340], [46.3, 1340], [51.5, 1240], [86, 1240], [92, 1420], [98, 1240], [210, 1240], [222, PUD.max]],
      },
    });
    K.splashes(f, $("fx"), cast.events("jump", 222).concat(cast.events("kick", 222).map(function (e) { e.x += 30; return e; })));

    // ======================= 3. LYRICS =======================
    var LY = [
      [19.8, 23.4, "Rain, rain, go away"], [23.4, 27.3, "Come again another day"], [27.3, 31.8, "Little Lily wants to play"], [31.8, 36.0, "Rain, rain, go away"],
      [44.0, 47.7, "Rain, rain, go away"], [47.7, 51.7, "Come again another day"], [51.7, 55.8, "Little Max wants to play"], [55.8, 60.0, "Rain, rain, go away"],
      [67.2, 70.8, "Rain, rain, go away"], [70.8, 75.8, "Come again another day"], [75.8, 79.8, "Mommy wants to play"], [79.8, 84.0, "Rain, rain, go away"],
      [99.8, 103.8, "Rain, rain, go away"], [103.8, 108.7, "Come again another day"], [108.7, 113.3, "Bunny wants to play"], [113.3, 118.0, "Rain, rain, go away"],
      [123.8, 127.8, "Rain, rain, go away"], [127.8, 132.7, "Come again another day"], [132.7, 137.5, "All the family wants to play"], [137.5, 142.5, "Rain, rain, go away"],
      [171.0, 176.5, "Rain, rain, go away"], [176.5, 180.8, "Come again another day"], [180.8, 185.6, "We will dance inside today"], [185.6, 190.0, "Rain, rain, go away"],
      [190.0, 195.4, "Pitter, patter, drip and drop"], [195.4, 201.0, "Listen, now the raindrops stop"], [201.0, 205.6, "Peek outside, the clouds go by"], [205.6, 210.0, "Look! A rainbow in the sky!"],
      [210.0, 213.9, "Rain, rain, went away"], [213.9, 219.3, "Sunshine came out to play"], [219.3, 224.0, "Now we all can jump and play"], [224.0, 229.5, "Hooray, hooray, hooray!"],
      [248.0, 252.9, "Rain, rain, went away"], [252.9, 257.7, "Sunshine came out to play"], [257.7, 262.4, "Now we all can jump and play"], [262.4, 267.5, "Hooray, hooray, hooray!"],
      [267.7, 272.2, "Rain, rain, come again"], [272.2, 277.0, "Water all the flowers then"], [277.0, 281.5, "But today we laugh and play"], [281.5, 287.0, "Thank you, sun, hooray!"],
    ];
    K.lyrics(f, $("lyrics"), LY);
    K.chant(f, $("lyrics"), "Hooray!", [[230.6, 234.6], [235.0, 239.0], [239.4, 243.4], [243.6, 247.4]]);
    K.bookends(f, { titleOut: 18.8, endAt: 288 });

    // ======================= 4. CAMERA =======================
    K.camera(f, world, [
      { from: 100.5, to: 124, cx: 1240, cy: 690, s: 1.45 },   // push in on Max + Bunny
      { from: 212, ease: 8, cx: 2880 },                          // pan out of the door into the garden
    ]);

    return f.finish();
  };
})();
