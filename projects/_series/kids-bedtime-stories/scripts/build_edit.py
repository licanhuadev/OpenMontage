import json, os, re, shutil, subprocess, numpy as np
ROOT = "D:/videos/OpenMontage"; R = ROOT+"/projects/snow-white-storytime"; PUB = ROOT+"/remotion-composer/public/snow-white-storytime"
os.makedirs(PUB, exist_ok=True)
man = json.load(open(R+"/artifacts/asset_manifest.json", encoding="utf-8")); tl = man["metadata"]["timeline"]
script = json.load(open(R+"/artifacts/script.json", encoding="utf-8"))
sec_lines = {s["id"]: s["text"].split("\n") for s in script["sections"]}
lm = {e["id"]: e for e in json.load(open(R+"/assets/audio/lines/lines_manifest.json", encoding="utf-8"))}
beds = man["metadata"]["s14_count_overlay"]
TOTAL = tl[-1]["end"]; SR = 48000; XF = 0.5

def dec(path):
    raw = subprocess.run(["ffmpeg","-v","error","-i",path,"-f","f32le","-ac","1","-ar",str(SR),"-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

# ---------- audio ----------
n = int((TOTAL-0.05)*SR); voice = np.zeros(n, np.float32); active = np.zeros(n, bool); chime = np.zeros(n, np.float32)
segments = []; pauses = []
for sc in tl:
    for l in sc["lines"]:
        if "pause_at" in l:
            pauses.append((sc, l)); t0 = int(l["pause_at"]*SR)
            tt = np.arange(int(1.6*SR))/SR
            bell = sum(a*np.sin(2*np.pi*f*tt) for f, a in ((1318.5,.5),(1568,.35),(2637,.12))) * np.exp(-tt*3.2)
            bell2 = np.zeros_like(bell); d = int(.18*SR); bell2[d:] = (sum(a*np.sin(2*np.pi*f*tt) for f,a in ((1568,.5),(2093,.3)))*np.exp(-tt*3.2))[:-d]
            chime[t0:t0+len(bell)] += 0.10*(bell+bell2)
            continue
        e = lm[l["id"]]; a = dec(ROOT+"/"+e["file"]); t0 = int(l["at"]*SR)
        voice[t0:t0+len(a)] += a[:n-t0]; active[t0:t0+len(a)] = True
        segments.append({"asset_id": "vo_"+l["id"], "start_seconds": l["at"], "end_seconds": round(l["at"]+e["seconds"],3)})
mus = dec(R+"/assets/music/lullaby_a.mp3"); reps = int(np.ceil(n/len(mus)))+1
xf = int(3*SR); loop = mus.copy()
music = np.zeros(n+len(mus), np.float32); pos = 0; L = len(mus)
while pos < n:  # crossfaded loop
    seg = mus.copy()
    if pos > 0: seg[:xf] *= np.linspace(0,1,xf); music[pos:pos+xf] *= 1  # previous tail already faded
    seg[-xf:] *= np.linspace(1,0,xf); music[pos:pos+L] += seg; pos += L - xf
music = music[:n]
# ducking envelope: 0.14 under voice, 0.36 in gaps/pauses, smooth attack 150ms release 600ms
target = np.where(active, 0.14, 0.36).astype(np.float32)
step = SR//100; tgt = target[::step]; env = np.empty_like(tgt); g = tgt[0]
for i, v in enumerate(tgt):
    k = 1-np.exp(-0.01/(0.15 if v < g else 0.6)); g += (v-g)*k; env[i] = g
env = np.repeat(env, step)[:n]; env = np.pad(env, (0, n-len(env)), mode="edge")
fade = np.ones(n, np.float32); fi = int(3*SR); fo = int(5*SR); fade[:fi] = np.linspace(0,1,fi); fade[-fo:] = np.linspace(1,0,fo)
mix = voice + music*env*fade + chime
mix = np.clip(mix / max(1.0, np.abs(mix).max()/0.95), -1, 1)
wav = PUB+"/mix_raw.wav"
subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-ac","2",wav], input=mix.astype(np.float32).tobytes(), check=True)
subprocess.run(["ffmpeg","-v","error","-y","-i",wav,"-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar","48000","-c:a","aac","-b:a","192k",PUB+"/mix.m4a"], check=True)
os.remove(wav); shutil.copy(PUB+"/mix.m4a", R+"/assets/audio/mix.m4a")

# ---------- clips ----------
CLIP = {"s16": (0, 3.5, 0.7), "s30": (0, 5.0, 0.85), "s39": (0, 5.0, 0.85), "s41": (0, 5.0, 0.85)}
for c, (ss, dur, sp) in CLIP.items():
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(ss),"-t",str(dur),"-i",f"{R}/assets/video/{c}.mp4","-an",
        "-vf",f"setpts=PTS/{sp},fps=30,scale=1964:1080:flags=lanczos,crop=1920:1080","-c:v","libx264","-crf","16","-pix_fmt","yuv420p",f"{PUB}/{c}.mp4"], check=True)

# ---------- cuts ----------
PC = {"fireflies": "#FFE082", "sparkles": "#FFF6D5", "petals": "#F8C8DC", "mist": "#FFFFFF", "light-rays": "#FFF3C4", "none": None}
cuts = []; ed_cuts = []
def add(cid, src, a, b, cam, part, bed, kind):
    a = max(0, a)
    if kind == "video":
        c = {"id": cid, "source": f"snow-white-storytime/{src}", "in_seconds": round(a,3), "out_seconds": round(b,3),
             "transition_in": "fade", "transition_out": "fade", "transition_duration": 0.5, "backgroundColor": "#2A2030"}
    else:
        c = {"id": cid, "source": "", "type": "anime_scene", "in_seconds": round(a,3), "out_seconds": round(b,3),
             "images": [f"snow-white-storytime/{src}"], "animation": cam, "vignette": True, "backgroundColor": "#2A2030"}
        if part and part != "none":
            c.update({"particles": part, "particleColor": PC[part], "particleCount": 18, "particleIntensity": 0.45})
        if bed: c.update({"lightingFrom": "rgba(255,190,120,0.10)", "lightingTo": "transparent"})
    cuts.append(c)
    ed_cuts.append({"id": cid, "source": src, "in_seconds": round(a,3), "out_seconds": round(b,3), "layer": "primary",
        "transform": {"animation": cam if kind != "video" else "clip"}, "transition_in": "crossfade" if a > 0 else "fade",
        "transition_out": "crossfade", "transition_duration": XF, "backgroundColor": "#2A2030",
        "reason": "i2v motion clip" if kind == "video" else f"still with {cam} camera, {part} particles"})
for i, sc in enumerate(tl):
    a = sc["start"] - (XF if i else 0); b = sc["end"]
    name = os.path.basename(sc["asset"]); stem = name.rsplit(".",1)[0]
    png = f"{stem}.png"; shutil.copy(f"{R}/assets/images/{png}", f"{PUB}/{png}")
    bed = stem.startswith("bed_")
    if name.endswith(".mp4"):
        ss, dur, sp = CLIP[stem]; vlen = dur/sp
        add(sc["scene_id"]+"_clip", f"{stem}.mp4", a, sc["start"]+vlen, None, None, bed, "video")
        add(sc["scene_id"]+"_hold", png, sc["start"]+vlen-XF, b, "zoom-in", "sparkles", bed, "still")
    else:
        add(sc["scene_id"], png, a, b, sc["camera"], sc["particles"], bed, "still")

# ---------- overlays ----------
ov = []; ed_ov = []
def overlay(o, asset_id, x=0.5, y=0.5):
    ov.append(o); ed_ov.append({"asset_id": asset_id, "start_seconds": o["in_seconds"], "end_seconds": o["out_seconds"], "position": {"x": x, "y": y}, "animation": o["type"]})
overlay({"type": "story_title", "in_seconds": 1.0, "out_seconds": 7.0, "text": "Snow White", "subtitle": "Story Time with Mom"}, "overlay:title")
for sc, l in pauses:
    sec, k = l["id"].rsplit("_",1); txt = re.search(r'on screen: "(.*)"', sec_lines[sec][int(k)]).group(1)
    overlay({"type": "countdown", "in_seconds": round(l["pause_at"],3), "out_seconds": round(l["pause_at"]+l["seconds"],3), "text": txt, "accentColor": "#F08FA8"}, "overlay:countdown", 0.5, 0.1)
    if sc.get("count"):
        iv = (l["seconds"]-1.6)/7
        overlay({"type": "count_badges", "in_seconds": round(l["pause_at"],3), "out_seconds": round(sc["end"],3), "xs": beds["s14_bed_centers_norm_x"], "y": beds["bed_top_norm_y"], "startDelaySeconds": 0.8, "intervalSeconds": round(iv,2)}, "overlay:count_badges", 0.5, beds["bed_top_norm_y"])
for sc in tl:
    if sc["overlay"] and "name labels" in sc["overlay"]:
        overlay({"type": "name_row", "in_seconds": sc["start"]+0.3, "out_seconds": sc["end"]-0.3, "names": script["metadata"]["dwarf_names"], "intervalSeconds": 0.45}, "overlay:name_row", 0.5, 0.92)
    if sc["overlay"] == "The End":
        overlay({"type": "story_title", "in_seconds": sc["start"]+2.5, "out_seconds": sc["end"]-0.3, "text": "The End", "subtitle": "Sweet dreams! 🌙"}, "overlay:the_end")

props = {"cuts": cuts, "overlays": ov, "audio": {"narration": {"src": "snow-white-storytime/mix.m4a", "volume": 1}}}
json.dump(props, open(ROOT+"/remotion-composer/public/demo-props/snow-white-storytime.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)
ed = {"version": "1.0", "render_runtime": "remotion", "cuts": ed_cuts, "overlays": ed_ov,
      "audio": {"narration": {"segments": segments},
                "music": {"asset_id": "music_lullaby", "volume": 0.36, "fade_in_seconds": 3, "fade_out_seconds": 5,
                          "ducking": {"enabled": True, "reduction_db": -8.2, "attack_ms": 150, "release_ms": 600}}},
      "metadata": {"premixed_audio": "assets/audio/mix.m4a (voices + looped lullaby ducked + pause chimes, loudnorm -16 LUFS)",
                   "hold_windows": "every pause gets its full 5-8 s with countdown ring; chime marks the start",
                   "transition_map": "0.5 s crossfade overlap between all scenes; clips fade into a still of their last frame's source image",
                   "scene_timing_notes": "s16 clip trimmed to 3.5 s (dwarfs bunch up after) at 0.7x; other clips 0.85x",
                   "stagger_rules": "count badges 1-7 pop left to right; dwarf name tags pop one by one",
                   "composition_props": "remotion-composer/public/demo-props/snow-white-storytime.json",
                   "total_duration_seconds": TOTAL}}
json.dump(ed, open(R+"/artifacts/edit_decisions.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)
print("cuts", len(cuts), "overlays", len(ov), "pauses", len(pauses), "segments", len(segments), "total", TOTAL)
