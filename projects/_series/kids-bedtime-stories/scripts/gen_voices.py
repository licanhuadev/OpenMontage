import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, ".")
from tools.tool_registry import registry
registry.discover()
sel = registry._tools["tts_selector"]
P = Path("projects/snow-white-storytime"); out = P/"assets/audio/lines"; out.mkdir(parents=True, exist_ok=True)
VOICE = {"MOM": ("en-US-AvaNeural","-8%","+0Hz"), "LILY": ("en-US-AnaNeural","+0%","+0Hz"), "MAX": ("en-GB-MaisieNeural","-5%","-30Hz")}
script = json.load(open(P/"artifacts/script.json", encoding="utf-8"))
manifest=[]
for sec in script["sections"]:
    for i, ln in enumerate(sec["text"].split("\n")):
        lid=f"{sec['id']}_{i:02d}"
        m = re.match(r"\[PAUSE (\d+)s", ln)
        if m:
            manifest.append({"id":lid,"section":sec["id"],"line":i,"speaker":"PAUSE","seconds":int(m.group(1))+0.5}); continue
        sp, txt = ln.split(": ",1); v,r,p = VOICE[sp]
        f = out/f"{lid}_{sp.lower()}.mp3"
        if not f.exists() or f.stat().st_size==0:
            for attempt in range(3):
                res = sel.execute({"text":txt,"preferred_provider":"edge","voice":v,"rate":r,"pitch":p,"output_path":str(f),"word_timings_path":str(f.with_suffix(".json"))})
                if res.success: break
            if not res.success: print("FAIL", lid, res.error, flush=True); continue
        d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(f)],capture_output=True,text=True).stdout)
        manifest.append({"id":lid,"section":sec["id"],"line":i,"speaker":sp,"text":txt,"file":str(f).replace("\\","/"),"seconds":round(d,3),"voice":v,"rate":r,"pitch":p})
        print(lid, sp, round(d,2), flush=True)
json.dump(manifest, open(P/"assets/audio/lines/lines_manifest.json","w",encoding="utf-8"), indent=1, ensure_ascii=False)
print("DONE", sum(x["seconds"] for x in manifest)/60, "min")
