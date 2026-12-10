"""Character moves for the film (template = Twinkle, Twinkle, Little Star).

BLOCKS[id] = (character, t0, t1, breathe_offset, segments)
  - one block = one character on screen in one location, from t0 to t1 (GLOBAL film seconds)
  - segments: S(move, start_s, wanted_duration_s). build_film.schedule() plays the library clip
    round(wanted / clip length) times from `start`, and fills the gaps with idle clips.
  - moves are round trips (<move> then <move>_rev, back to standing on the same spot), seconds per round trip:
    wave 3.6, jump 5.0 (two hops), walk 6.0, run 4.0, twist 5.0, dance_spin 5.0, dance_glide 6.8, march 6.0,
    shuffle 6.0 (tiptoe). Idle: idle_breathe 6.83, idle_static 3.0. A segment plays round(wanted / round trip) of them.
  - travel (walk in, tiptoe out) is travel() in build_film's JS: it slides the character only during the forward
    half of each round trip (the reversed half steps backwards); start it at the move's start time here.
  - breathe_offset is unused by the library path (kept for the old per-film perform path).
"""

G = 150.0  # garden block starts at 150 s


def S(c, a, d, **kw):
    return {"c": c, "a": a, "d": d, **kw}


# id: (character, t0, t1, breathe offset, segments in global seconds)
BLOCKS = {
    # ---------------- bedroom 0-150 ----------------
    "bed_lily": ("lily", 4.0, 150.0, 0, [
        S("wave", 5.0, 4.0), S("wave", 20.0, 4.0), S("shuffle", 40.0, 6.5), S("wave", 48.0, 5.0),
        S("twist", 65.5, 6.0), S("shuffle", 73.5, 6.0), S("wave", 79.5, 3.0), S("twist", 92.0, 5.0), S("wave", 115.5, 3.0),
        S("dance_spin", 126.0, 5.0), S("shuffle", 136.0, 12.0)]),
    "bed_max": ("max", 11.5, 150.0, 7, [
        S("jump", 12.2, 3.4), S("wave", 30.0, 3.0), S("wave", 52.0, 3.0), S("wave", 60.5, 3.0),
        S("wave", 79.5, 4.5), S("march", 90.0, 8.0), S("wave", 102.4, 4.0), S("twist", 126.0, 5.0),
        S("shuffle", 136.0, 12.0)]),
    "bed_bunny": ("bunny", 83.5, 150.0, 3, [
        S("jump", 84.4, 6.8), S("twist", 96.0, 5.0), S("wave", 118.0, 3.0), S("twist", 126.0, 5.0),
        S("shuffle", 136.0, 12.0)]),
    "bed_mom": ("mom", 113.5, 150.0, 11, [
        S("walk", 113.6, 6.0), S("wave", 119.6, 3.5), S("dance_glide", 125.0, 10.0), S("shuffle", 136.0, 12.0)]),
    # ---------------- garden 150-263 ----------------
    "garden_mom": ("mom", G, 263.0, 11, [
        S("walk", G + 0.5, 6.5), S("wave", G + 17.8, 4.0), S("dance_spin", G + 22.0, 5.0), S("wave", G + 27.6, 5.0),
        S("dance_glide", G + 33.0, 7.5), S("march", G + 45.0, 10.0), S("dance_glide", G + 62.0, 8.0),
        S("dance_glide", G + 78.0, 8.0), S("wave", G + 94.5, 5.0), S("walk", G + 100.0, 12.0)]),
    "garden_lily": ("lily", G, 263.0, 0, [
        S("walk", G + 1.0, 6.0), S("wave", G + 17.8, 4.0), S("dance_spin", G + 22.0, 5.0), S("wave", G + 27.6, 5.0),
        S("twist", G + 34.0, 6.0), S("march", G + 45.0, 10.0), S("twist", G + 58.0, 8.0), S("twist", G + 74.0, 6.0),
        S("wave", G + 94.5, 5.0), S("walk", G + 100.0, 12.0)]),
    "garden_max": ("max", G, 263.0, 7, [
        S("run", G + 1.5, 4.0), S("jump", G + 17.8, 5.0), S("twist", G + 23.0, 5.0), S("wave", G + 27.6, 5.0),
        S("jump", G + 35.0, 3.4), S("march", G + 45.0, 10.0), S("wave", G + 73.5, 3.0), S("wave", G + 80.0, 3.0),
        S("wave", G + 94.5, 5.0), S("walk", G + 100.0, 12.0)]),
    "garden_bunny": ("bunny", G, 263.0, 3, [
        S("jump", G + 2.0, 5.0), S("jump", G + 17.8, 5.0), S("twist", G + 23.0, 5.0),
        S("jump", G + 27.6, 3.4), S("twist", G + 35.0, 5.0), S("march", G + 45.0, 10.0),
        S("twist", G + 65.0, 4.0), S("wave", G + 94.5, 5.0), S("walk", G + 100.0, 12.0)]),
}
