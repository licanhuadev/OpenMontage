import json, re, sys
A = sys.argv[1]
script = json.load(open(A+"/script.json", encoding="utf-8"))
WPS = {"MOM": 2.1, "LILY": 2.4, "MAX": 2.4}; GAP = 0.45

IMG = {  # id: (description, framing, texture)
 "bed_wide": "Cozy candlelit bedroom; Mom sits on a big bed reading a picture book, daughter Lily (~6, curly brown hair) and son Max (~4, messy blond hair) snuggled under a quilt on each side", 
 "bed_mom_camera": "Mom in the bedroom, book open on her lap, smiling warmly straight at the viewer, kids softly blurred beside her",
 "bed_kids_excited": "Lily and Max sitting up in bed, hands raised, eyes bright, calling out an answer",
 "bed_kids_worried": "Lily and Max hugging the quilt up to their chins, wide-eyed, Mom's hand reassuring on Max's shoulder",
 "bed_sleepy": "Bedside lamp dimmed, Lily and Max asleep under the quilt, Mom closing the book and smiling, moonlight through the window",
 "s01": "Wide snowy castle in midwinter, big soft snowflakes falling",
 "s02": "Kind first queen sewing by a window with a shiny black ebony frame, snow outside",
 "s03": "Close-up of the windowsill: white snow, one red rose, the black window frame",
 "s04": "Baby Snow White in a wooden cradle, rosy cheeks, black hair, the kind queen smiling",
 "s05": "The new queen, elegant and proud (not frightening), standing before a tall golden mirror on the wall",
 "s06": "Close-up of the magic mirror glowing softly with a gentle face in the glass",
 "s07": "Grown Snow White (teen, kind smile, black bob, simple blue-and-yellow dress) feeding birds in the castle garden",
 "s08": "The queen at the mirror, arms crossed, comically grumpy pout",
 "s09": "Kind bearded huntsman in the forest gently pointing the way, telling Snow White to run to safety",
 "s10": "Snow White running through tall dark (but soft, not scary) forest trees, round-eyed owls watching",
 "s11": "Warm golden light glowing between the trees ahead of Snow White",
 "s12": "Tiny storybook cottage with a round wooden door, smoking chimney, snowy clearing",
 "s13": "Inside the cottage: a little table set with seven little plates, cups and chairs",
 "s14": "Upstairs: a neat row of SEVEN little beds with patchwork quilts, clearly countable, side by side",
 "s15": "Snow White fast asleep stretched across the little beds",
 "s16": "Seven little dwarfs marching home in a line at dusk, glowing lanterns, pickaxes on shoulders",
 "s17": "The seven dwarfs lined up smiling, each distinct (different hats, colors, beards), smallest one on the end",
 "s18": "Button, the smallest dwarf, gasping in surprise at sleeping Snow White",
 "s19": "Snow White sitting at the little table telling her story to the seven dwarfs",
 "s20": "Snow White stirring a pot of soup, dwarfs waving goodbye as they head to work",
 "s21": "Pip the dwarf at the cottage door wagging his finger in a friendly warning",
 "s22": "The queen asking the mirror again, eyebrows raised",
 "s23": "The queen putting on a shawl and scarf disguise in front of the mirror, shown openly so kids see it is her",
 "s24": "Cottage door firmly shut; Snow White leaning out of the round window as the disguised peddler lady holds up colorful ribbons",
 "s25": "Snow White sitting down, dizzy, a ribbon tied around her waist",
 "s26": "Dwarfs loosening the ribbon; Snow White breathing in relief",
 "s27": "Cottage door firmly shut; disguised peddler holding up a sparkly comb to Snow White peeking out of the window",
 "s28": "Snow White yawning and dozing at the table, sparkly comb in her hair",
 "s29": "Dwarfs pulling the comb out; Snow White waking up",
 "s30": "Close-up of the round cottage door with a hand knocking",
 "s31": "Cottage door firmly shut; disguised peddler holding a big shiny apple (one side white, one side red) up to Snow White at the window",
 "s32": "Close-up of the shiny apple, bright red side toward us",
 "s33": "Snow White peacefully asleep on a soft rug, bitten apple nearby, birds watching (calm, not scary)",
 "s34": "The queen in front of the mirror, not happy, sitting alone",
 "s35": "The seven dwarfs sad around sleeping Snow White",
 "s36": "Glass bed covered in flowers on a sunny hill, dwarfs keeping watch",
 "s37": "A kind prince riding up on a white horse, greeting the dwarfs",
 "s38": "A kind prince kneeling beside Snow White's flower-covered glass bed on the hill, dwarfs watching hopefully, white horse behind",
 "s38b": "The prince gently kissing sleeping Snow White on the forehead, little hearts and sparkles floating up, dwarfs smiling",
 "s39": "Snow White sitting up, stretching, waking; dwarfs cheering; birds flying up",
 "s40": "Far away, the magic mirror cracked, the small grumpy queen stomping off over the hills",
 "s41": "Big happy party: dwarfs dancing, Snow White and the prince, forest animals",
 "s42": "Castle at sunset, 'happily ever after' feeling",
}
CLIPS = {"s01": "snow falling", "s16": "dwarfs marching with lanterns", "s30": "door knocking",
         "s39": "Snow White waking and birds flying", "s41": "party dancing", "bed_wide": "candle flicker, gentle breathing"}

# per chapter: list of (first_line, last_line, asset, camera, particles, extra)
P = {
 "intro":[(0,2,"bed_wide","zoom-in","fireflies",{"overlay":"Title: Snow White at Story Time"}),(3,4,"bed_mom_camera","static","fireflies",{}),(5,6,"bed_kids_excited","ken-burns","sparkles",{})],
 "ch1":[(0,0,"s01","drift-down","mist",{}),(1,1,"s02","pan-right","mist",{}),(2,2,"s03","zoom-in","sparkles",{}),(3,3,"bed_mom_camera","static","fireflies",{}),(4,4,"s01","zoom-out","mist",{"pause":1}),(5,6,"bed_kids_excited","ken-burns","sparkles",{}),(7,7,"s04","zoom-in","sparkles",{})],
 "ch2":[(0,0,"s05","pan-left","light-rays",{}),(1,1,"s06","zoom-in","sparkles",{}),(2,2,"bed_mom_camera","static","fireflies",{}),(3,3,"s06","zoom-out","sparkles",{"pause":1}),(4,5,"bed_kids_excited","ken-burns","sparkles",{}),(6,6,"s05","drift-up","light-rays",{})],
 "ch3":[(0,0,"s07","pan-right","petals",{}),(1,1,"s08","zoom-in","sparkles",{}),(2,2,"bed_kids_worried","static","fireflies",{}),(3,3,"s09","pan-left","mist",{}),(4,4,"s10","pan-right","mist",{}),(5,5,"s10","zoom-out","mist",{"pause":1}),(6,7,"bed_wide","ken-burns","fireflies",{}),(8,8,"s11","zoom-in","light-rays",{})],
 "ch4":[(0,0,"s12","zoom-in","mist",{}),(1,1,"s13","pan-right","fireflies",{}),(2,2,"bed_mom_camera","static","fireflies",{}),(3,3,"s14","static","fireflies",{"pause":1,"count":7}),(4,5,"bed_kids_excited","ken-burns","sparkles",{}),(6,6,"s15","drift-down","fireflies",{}),(7,7,"s12","zoom-out","mist",{"pause":1}),(8,10,"bed_wide","static","fireflies",{})],
 "ch5":[(0,0,"s16","pan-left","fireflies",{"clip":1}),(1,1,"s17","pan-right","sparkles",{"overlay":"name labels under each dwarf"}),(2,2,"bed_kids_excited","static","sparkles",{}),(3,3,"s18","zoom-in","fireflies",{}),(4,4,"s19","ken-burns","fireflies",{}),(5,5,"s20","pan-left","petals",{})],
 "ch6":[(0,0,"s21","zoom-in","petals",{}),(1,1,"bed_mom_camera","static","fireflies",{}),(2,2,"s21","zoom-out","petals",{"pause":1}),(3,4,"bed_kids_excited","ken-burns","sparkles",{}),(5,5,"bed_wide","static","fireflies",{})],
 "ch7":[(0,0,"s22","zoom-in","sparkles",{}),(1,1,"s23","pan-right","sparkles",{}),(2,2,"bed_kids_excited","static","sparkles",{}),(3,3,"s24","zoom-in","petals",{}),(4,4,"s25","drift-down","petals",{}),(5,5,"s26","ken-burns","light-rays",{})],
 "ch8":[(0,0,"s27","zoom-in","sparkles",{}),(1,1,"s28","drift-down","fireflies",{}),(2,2,"s29","ken-burns","light-rays",{}),(3,3,"s30","static","none",{"clip":1}),(4,4,"s30","zoom-out","none",{"pause":1}),(5,6,"bed_kids_excited","ken-burns","sparkles",{})],
 "ch9":[(0,0,"s31","zoom-in","sparkles",{}),(1,1,"s32","static","sparkles",{"pause":1}),(2,3,"bed_kids_excited","ken-burns","sparkles",{}),(4,4,"s31","pan-left","sparkles",{}),(5,5,"s33","drift-down","petals",{}),(6,6,"bed_kids_worried","static","fireflies",{}),(7,7,"s34","zoom-out","mist",{})],
 "ch10":[(0,0,"s35","pan-right","mist",{}),(1,1,"s36","drift-up","petals",{}),(2,2,"s37","pan-left","light-rays",{}),(3,3,"s38","zoom-in","petals",{}),(4,4,"s38","zoom-out","petals",{"pause":1}),(5,6,"bed_kids_excited","ken-burns","sparkles",{}),(7,7,"s38b","zoom-in","sparkles",{}),(8,8,"s39","static","light-rays",{"clip":1})],
 "ch11":[(0,0,"s40","pan-right","mist",{}),(1,1,"s41","static","sparkles",{"clip":1}),(2,2,"bed_mom_camera","static","fireflies",{}),(3,3,"s41","zoom-out","sparkles",{"pause":1}),(4,5,"bed_kids_excited","ken-burns","sparkles",{}),(6,6,"s42","drift-up","light-rays",{})],
 "outro":[(0,2,"bed_wide","zoom-in","fireflies",{}),(3,3,"bed_mom_camera","static","fireflies",{}),(4,4,"bed_wide","static","fireflies",{}),(5,5,"s41","ken-burns","sparkles",{"pause":1}),(6,7,"bed_kids_excited","ken-burns","sparkles",{}),(8,8,"bed_sleepy","zoom-out","fireflies",{"overlay":"The End"})],
}
scenes=[]; t=0.0; n=0; used=set()
for sec in script["sections"]:
    lines = sec["text"].split("\n")
    durs=[]
    for ln in lines:
        m = re.match(r"\[PAUSE (\d+)s", ln)
        if m: durs.append(int(m.group(1))+0.5); continue
        sp, txt = ln.split(": ",1); durs.append(len(txt.split())/WPS[sp]+GAP)
    plan = P[sec["id"]]
    covered = sorted(i for a,b,*_ in plan for i in range(a,b+1))
    assert covered == list(range(len(lines))), (sec["id"], covered, len(lines))
    for a,b,asset,cam,part,extra in plan:
        n+=1; d=sum(durs[a:b+1]); txt=" / ".join(lines[a:b+1])
        is_bed = asset.startswith("bed_"); used.add(asset)
        overlays=[]
        if extra.get("pause"):
            q = re.search(r'on screen: "(.*)"', lines[a]).group(1)
            overlays.append(f"countdown overlay: '{q}' with a ring timer and 'Your turn!' badge")
        if extra.get("overlay"): overlays.append(extra["overlay"])
        if extra.get("count"): overlays.append("numbers 1-7 pop above each bed in sync with the kids counting in the next scene")
        sc={"id":f"sc{n:02d}","type":"generated","description":IMG[asset]+(" [viewer pause]" if extra.get("pause") else ""),
            "start_seconds":round(t,1),"end_seconds":round(t+d+(1.0 if (a,b)==plan[-1][:2] else 0),1),
            "script_section_id":sec["id"],
            "framing":"wide establishing" if asset in ("s01","s12","s16","s36","s41","s42","bed_wide") else "medium",
            "movement":("Wan i2v clip: "+CLIPS[asset]) if extra.get("clip") else f"Remotion anime_scene camera: {cam}; particles: {part}",
            "transition_in":"crossfade" if not is_bed else "page-turn fade",
            "transition_out":"crossfade",
            "overlay_notes":"; ".join(overlays) or "captions only",
            "narrative_role":"call_to_action" if extra.get("pause") else ("emotional_beat" if is_bed else "deliver_payload"),
            "hero_moment":bool(extra.get("clip") or extra.get("pause")),
            "required_assets":[asset+(".mp4" if extra.get("clip") else ".png")],
            "texture_keywords":["soft watercolor","pencil linework","picture book","warm" if is_bed else "pastel"],
            "shot_intent":txt[:300]}
        t = sc["end_seconds"]; scenes.append(sc)
plan={"version":"1.0","scenes":scenes,"metadata":{
 "animation_mode":"image_animation","render_runtime":"remotion","composition_mode":"templated",
 "transition_rules":"Crossfade inside the story; soft page-turn fade when cutting to/from the bedroom. No other transitions.",
 "hold_rules":"Viewer pauses hold the story image still with a countdown; 1s hold at chapter ends.",
 "reusable_motifs":["bedroom frame (5 reusable shots)","countdown 'Your turn!' overlay","mirror glow","round cottage door"],
 "unique_images":len([u for u in used]),"motion_clips":sorted(CLIPS.keys() & {s["required_assets"][0].split('.')[0] for s in scenes if s["required_assets"][0].endswith('.mp4')}),
 "image_catalog":IMG,
 "style_anchor":"soft watercolor children's picture book, gentle pencil linework, warm candlelight in bedroom, pastel snowy palette in story, rounded friendly faces, no scary imagery",
 "timing_note":"Durations are estimates from word counts; re-timed to real TTS durations at the asset stage."}}
json.dump(plan,open(A+"/scene_plan.json","w",encoding="utf-8"),indent=1,ensure_ascii=False)
print(len(scenes),"scenes",round(t/60,2),"min",len(used),"unique images", sum(1 for s in scenes if s["required_assets"][0].endswith('.mp4')),"clips", sum(1 for s in scenes if s["narrative_role"]=="call_to_action"),"pauses")
