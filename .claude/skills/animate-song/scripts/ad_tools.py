"""AnimatedDrawings helpers: rig a drawing once, then render it doing any mocap clip as a transparent WebM.

  python ad_tools.py rig    <name> <drawing.png>                       -> CHARS/<name>/ (char_cfg.yaml, texture, mask, joint overlay)
  python ad_tools.py render <name> <motion> <out.webm> [--start S] [--secs D] [--w 600 --h 800] [--cam y,z]
  python ad_tools.py sheet  <name> <out.png>                           -> contact sheet of the rig (joint overlay)

Motions: CMU clips in BVH_DIR (walk, march, twist, dance_spin, dance_glide, jump, sit, run, shuffle, wave),
resampled from 120 to 30 fps, retargeted with cmu_una.yaml (CMU 'una-dinosauria' joint names).
Rigging needs the TorchServe container:  docker run -d --name ad_torchserve -p 8080:8080 -p 8081:8081 docker_torchserve
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
SKILL = Path(__file__).resolve().parents[1]  # .claude/skills/animate-song
AD = REPO / ".tmp" / "AnimatedDrawings"
PY = AD / ".venv" / "Scripts" / "python.exe"
BVH_DIR = REPO / ".tmp" / "ad_bvh"
CHARS = Path(os.environ.get("AD_CHARS", SKILL / "assets" / "cast")).resolve()
WORK = REPO / ".tmp" / "ad_work"
FPS = 30


def resample(motion):
    """120 fps CMU BVH -> 30 fps copy (keeps every 4th frame)."""
    src = BVH_DIR / f"{motion}.bvh"
    dst = WORK / "bvh" / f"{motion}_30_inplace.bvh"
    if dst.exists():
        return dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    lines = src.read_text().splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith("Frame Time"))
    ft = float(lines[i].split(":")[1])
    step = max(1, round((1 / FPS) / ft))
    frames = [l for l in lines[i + 1:] if l.strip()][::step]
    # in place: lock the root's X/Z travel to the first frame (keep Y bounce); scenes slide characters themselves
    x0, z0 = (float(v) for v in frames[0].split()[0:3:2])
    locked = []
    for l in frames:
        v = l.split()
        v[0], v[2] = f"{x0:.4f}", f"{z0:.4f}"
        locked.append(" ".join(v))
    frames = locked
    head = lines[:i - 1] + [f"Frames: {len(frames)}", f"Frame Time: {ft * step:.7f}"]
    dst.write_text("\n".join(head + frames) + "\n")
    return dst


def load_clip(motion):
    """-> (header_lines up to MOTION, frames[[float]] at 30 fps with root X/Z zeroed)."""
    lines = (BVH_DIR / f"{motion}.bvh").read_text().splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith("Frame Time"))
    ft = float(lines[i].split(":")[1])
    step = max(1, round((1 / FPS) / ft))
    frames = [[float(v) for v in l.split()] for l in lines[i + 1:] if l.strip()][::step]
    for f in frames:
        f[0] = f[2] = 0.0
    return lines[:i - 1], frames


def _mix(A, B, k):
    """Blend two BVH frames: root position linearly, every joint rotation by quaternion slerp.
    (Per-channel Euler lerp briefly twisted limbs the long way round: one-frame pops while easing into a move.)"""
    if k <= 0:
        return A
    if k >= 1:
        return B
    from scipy.spatial.transform import Rotation as Rot
    out = [A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k, A[2] + (B[2] - A[2]) * k]
    ea = [A[i:i + 3] for i in range(3, len(A), 3)]
    eb = [B[i:i + 3] for i in range(3, len(B), 3)]
    qa = Rot.from_euler("ZYX", ea, degrees=True).as_quat()      # CHANNELS ... Zrotation Yrotation Xrotation
    qb = Rot.from_euler("ZYX", eb, degrees=True).as_quat()
    dot = (qa * qb).sum(1, keepdims=True)
    qb = qb * (dot >= 0) - qb * (dot < 0)                          # shortest arc
    dot = abs(dot).clip(-1, 1)
    th = __import__("numpy").arccos(dot)
    sn = __import__("numpy").sin(th)
    small = sn < 1e-6
    wa = __import__("numpy").where(small, 1 - k, __import__("numpy").sin((1 - k) * th) / __import__("numpy").where(small, 1, sn))
    wb = __import__("numpy").where(small, k, __import__("numpy").sin(k * th) / __import__("numpy").where(small, 1, sn))
    q = qa * wa + qb * wb
    for e in Rot.from_quat(q).as_euler("ZYX", degrees=True):
        out.extend(float(v) for v in e)
    return out


def _ss(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def perform(plan, duration):
    """plan = {"idle": [motion, sec], "segs": [{"c": motion, "a": start_s, "d": dur_s, "from": clip_s, "loop": bool,
    "hold": bool (freeze last frame), "bin": bool, "bout": bool}],
    "breathe": [motion, weight] (optional idle sway), "breathe_offset": sec} -> BVH path covering [0, duration).
    Idle = one held frame; each segment blends in/out over 0.3 s (like the ink kit's poseAt)."""
    header, _ = load_clip("walk")
    cache = {}

    def clip(m):
        if m not in cache:
            cache[m] = load_clip(m)[1]
        return cache[m]
    im, isec = plan.get("idle", ["wave", 2.45])  # neutral stand, arms relaxed (frame 0 of most clips is a T-pose)
    idle = clip(im)[min(len(clip(im)) - 1, int(isec * FPS))]
    segs = sorted(plan.get("segs", []), key=lambda s: s["a"])
    breathe = plan.get("breathe")  # e.g. ["dance_glide", 0.15]
    breathe_off = int(plan.get("breathe_offset", 0) * FPS)
    out = []
    for n in range(int(round(duration * FPS))):
        t = n / FPS
        S = None
        for s in segs:
            if s["a"] <= t < s["a"] + s["d"]:
                S = s
        if not S:
            if breathe:  # a faint slice of a slow clip keeps the idle alive instead of a frozen pose
                bf = clip(breathe[0])
                out.append(_mix(idle, bf[(n + breathe_off) % len(bf)], breathe[1]))
            else:
                out.append(idle)
            continue
        fr = clip(S["c"])
        k = int((t - S["a"] + S.get("from", 0.0)) * FPS)
        k = k % len(fr) if S.get("loop", True) else min(k, len(fr) - 1)
        w = 1.0
        if S.get("bin", True):
            w = min(w, _ss((t - S["a"]) / 0.3))
        if S.get("bout", True):
            w = min(w, _ss((S["a"] + S["d"] - t) / 0.3))
        out.append(_mix(idle, fr[k], w))
    WORK.mkdir(parents=True, exist_ok=True)
    key = abs(hash(json.dumps([plan, duration], sort_keys=True))) % 10**8
    dst = WORK / "bvh" / f"perf_{key}.bvh"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(header + [f"Frames: {len(out)}", f"Frame Time: {1 / FPS:.7f}"] +
                             [" ".join(f"{v:.4f}" for v in f) for f in out]) + "\n")
    return dst


def rig(name, img):
    out = CHARS / name
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(PY), "image_to_annotations.py", str(Path(img).resolve()), str(out.resolve())], cwd=AD / "examples", check=True)
    print("rigged ->", out)


def render(name, motion, out, start=0.0, secs=None, w=600, h=800, cam=None, bvh=None):
    bvh = bvh or resample(motion)
    nframes = sum(1 for l in bvh.read_text().splitlines()[1:] if l[:1] in "-0123456789") - 0
    f0 = int(start * FPS)
    f1 = nframes if secs is None else min(nframes, f0 + int(secs * FPS))  # end index is exclusive
    tag = f"{name}_{motion}_{f0}_{f1}"
    WORK.mkdir(parents=True, exist_ok=True)
    mcfg = WORK / f"{tag}_motion.yaml"
    mcfg.write_text(
        f"filepath: {bvh.as_posix()}\nstart_frame_idx: {f0}\nend_frame_idx: {f1}\ngroundplane_joint: LeftFoot\n"
        "forward_perp_joint_vectors:\n  - - LeftArm\n    - RightArm\n  - - LeftUpLeg\n    - RightUpLeg\nscale: 0.025\nup: +y\n")
    frames_dir = WORK / f"{tag}.frames"
    cy, cz = cam or (0.7, 1.7)  # feet land at ~y 700 of 800 at idle
    vcfg = WORK / f"{tag}_mvc.yaml"
    vcfg.write_text(
        "scene:\n  ANIMATED_CHARACTERS:\n"
        f"    - character_cfg: {(CHARS / name / 'char_cfg.yaml').as_posix()}\n"
        f"      motion_cfg: {mcfg.as_posix()}\n"
        f"      retarget_cfg: {(AD / 'examples/config/retarget' / os.environ.get('AD_RETARGET', 'cmu_una_front.yaml')).as_posix()}\n"
        f"view:\n  CLEAR_COLOR: [1.0, 1.0, 1.0, 0.0]\n  WINDOW_DIMENSIONS: [{w}, {h}]\n  CAMERA_POS: [0.0, {cy}, {cz}]\n  CAMERA_FWD: [0.0, 0.5, 2.0]\n"
        f"controller:\n  MODE: video_render\n  OUTPUT_VIDEO_PATH: {frames_dir.as_posix()}\n")
    subprocess.run([str(PY), "-c", f"from animated_drawings import render; render.start(r'{vcfg}')"], cwd=AD, check=True,
                   stdout=subprocess.DEVNULL)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", str(frames_dir / "f_%05d.png"),
                    "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1", "-auto-alt-ref", "0", str(out)], check=True)
    print("rendered ->", out, f"({(f1 - f0 + 1) / FPS:.2f}s)")


# ---------------- prerendered clip library ----------------
# Round-trip clips: <move>.webm eases from the exact idle pose into the move (RAMP s) and stops mid-move;
# <move>_rev.webm is the same frames played backwards, so it returns frame by frame to the idle pose at the same
# spot. Films always play <move> then <move>_rev, so there is no snap between actions (the old 0.3 s blend back
# to idle read as a jump).
LIB = {  # move: (forward clip seconds, loop inside the clip, start in the mocap s = the frame closest to standing)
    "wave": (1.8, True, 2.43), "jump": (2.5, False, 0.87), "walk": (3.0, True, 2.2), "run": (2.0, True, 0.03),
    "twist": (2.5, True, 0.3), "dance_spin": (2.5, True, 5.77), "dance_glide": (3.4, True, 5.8),
    "march": (3.0, True, 2.63), "shuffle": (3.0, True, 17.23),
}
RAMP = 0.9   # ease from the idle pose into the move
IDLE_STATIC_S = 3.0   # constant idle pose: cut anywhere
BREATHE = ("dance_glide", 0.14)  # idle_breathe = one glide cycle at 14%, ramped in/out so it starts/ends on idle


def _write_bvh(header, frames, key):
    dst = WORK / "bvh" / f"{key}.bvh"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(header + [f"Frames: {len(frames)}", f"Frame Time: {1 / FPS:.7f}"] +
                             [" ".join(f"{v:.4f}" for v in f) for f in frames]) + "\n")
    return dst


def library_bvhs():
    header, _ = load_clip("walk")
    wv = load_clip("wave")[1]
    idle = wv[min(len(wv) - 1, int(2.45 * FPS))]
    out = {"idle_static": _write_bvh(header, [idle] * int(IDLE_STATIC_S * FPS), "lib_idle_static")}
    bf = load_clip(BREATHE[0])[1]
    L = len(bf)
    out["idle_breathe"] = _write_bvh(header, [_mix(idle, bf[n], BREATHE[1] * min(_ss(n / FPS / 0.6), _ss((L - n) / FPS / 0.6)))
                                              for n in range(L)], "lib_idle_breathe")
    for m, (secs, loop, off) in LIB.items():
        fr = load_clip(m)[1]
        o = int(round(off * FPS))
        N = int(round(secs * FPS))
        frames = []
        for n in range(N):
            # frame 0 of every CMU clip is a T-pose reference frame: never play it, also not when looping
            k = 1 + (o - 1 + n) % (len(fr) - 1) if loop else min(max(o + n, 1), len(fr) - 1)
            frames.append(_mix(idle, fr[k], _ss(n / FPS / RAMP)))   # ease in, no ease out: _rev brings it home
        out[m] = _write_bvh(header, frames, f"lib_{m}")
    return out


def reverse_clip(src, dst):
    """Exact frame reverse of a VP9-alpha clip (decoded with libvpx so the alpha survives)."""
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", str(src), "-vf", "reverse",
                    "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "24", "-row-mt", "1",
                    "-auto-alt-ref", "0", str(dst)], check=True)


def library(name, out_dir, only=None):
    """Render every library clip for one character -> out_dir/<clip>.webm and out_dir/library.json (clip lengths)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    lens = {}
    for clip, bvh in library_bvhs().items():
        n = sum(1 for l in bvh.read_text().splitlines() if l[:1] in "-0123456789")
        lens[clip] = round(n / FPS, 3)
        if only and clip not in only:
            continue
        render(name, f"lib_{clip}", out_dir / f"{clip}.webm", bvh=bvh)
    for m in LIB:
        lens[m + "_rev"] = lens[m]
        if not only or m in only:
            reverse_clip(out_dir / f"{m}.webm", out_dir / f"{m}_rev.webm")
    (out_dir / "library.json").write_text(json.dumps({"fps": FPS, "clips": lens}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["rig", "render", "perform", "library"])
    ap.add_argument("args", nargs="+")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--secs", type=float)
    ap.add_argument("--w", type=int, default=600)
    ap.add_argument("--h", type=int, default=800)
    ap.add_argument("--cam")
    a = ap.parse_args()
    if a.cmd == "rig":
        rig(*a.args)
    elif a.cmd == "library":  # library <name> <out_dir> [clip ...]
        library(a.args[0], a.args[1], a.args[2:] or None)
    elif a.cmd == "perform":  # perform <name> <plan.json> <duration_s> <out.webm>
        plan = json.loads(Path(a.args[1]).read_text())
        b = perform(plan, float(a.args[2]))
        render(a.args[0], "perf", a.args[3], 0.0, None, a.w, a.h, cam=tuple(float(v) for v in a.cam.split(",")) if a.cam else None, bvh=b)
    else:
        cam = tuple(float(v) for v in a.cam.split(",")) if a.cam else None
        render(a.args[0], a.args[1], a.args[2], a.start, a.secs, a.w, a.h, cam)
    sys.exit(0)
