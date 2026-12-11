# Pipeline: stage by stage

Run everything from the repo root. `S=.claude/skills/kids-story/scripts`, `ID=<story>-storytime`, and set `PYTHONIOENCODING=utf-8` on every run.

## Contents
1. Research and proposal
2. Script
3. Scene plan
4. Assets: voices, pictures, music, clips
5. Edit
6. Compose: render, check, fix
7. Publish

## 1. Research and proposal (gate)

1. Follow AGENT_GUIDE.md: read the pipeline and stage director skills it points to, and search at least 5 real sources. Good sources: the tale's history and gentle retellings; dialogic-reading guidance (PEER/CROWD); the safety or feelings topic you'll teach; read-aloud pacing.
2. Copy `assets/example/{research_brief,proposal_packet,decision_log}.json` into `projects/$ID/artifacts/` and rewrite their story-specific fields: topic, landscape, angles, sources, concepts, art direction, voice selection. Keep the production fields: animation pipeline, Remotion runtime, comfy-gateway, Edge TTS, ACE-Step, $0.
3. Write the research checkpoint, then the proposal one:
   ```
   python $S/checkpoint.py $ID research
   python $S/checkpoint.py $ID proposal --awaiting
   ```
4. Show the user the 3 concepts and your recommendation, then end your turn.
5. When they approve, set `proposal_packet.approval` to approved, put their words in `user_notes`, mark the decisions `user_approved`, and run `checkpoint.py $ID proposal --approved`.

## 2. Script (gate)

1. Create the project and write the story:
   ```
   python $S/new_episode.py $ID          # projects/$ID/ + bedroom set + story.py to rewrite
   python $S/build_script.py $ID         # artifacts/script.json, script.md
   python $S/checkpoint.py $ID script --awaiting
   ```
   Rewrite story.py's identity, voices and chapters before running `build_script.py`.
2. Show the user `script.md` (or a readable summary of it) with the words, pauses and estimated minutes.
3. Changes go into story.py; re-run `build_script.py` after each.

## 3. Scene plan (gate)

```
python $S/build_scenes.py $ID
python $S/checkpoint.py $ID scene_plan --awaiting
```
Show the user `scene_plan.md`: the scenes, new pictures, clips and pauses.

## 4. Assets (gate)

### Voices (start first: about 10 minutes)
```
python $S/gen_voices.py $ID > projects/$ID/assets/audio/gen_voices.log 2>&1     # run_in_background
```
- The run is done when the log's last line is `DONE <minutes>`. `grep -c FAIL` should be 0.
- To change a line: edit story.py, re-run `build_script.py`, delete that line's mp3, and run `gen_voices.py` again (existing lines are skipped).
- If the script changed after voices were made, the scene plan rows still index the same lines; re-run `build_scenes.py` too.

### Pictures, music and clips through comfy-gateway
1. Run `python $S/prompts.py $ID` to write `assets/images/prompts.json`. Each entry has the workflow and params to pass to `run_workflow`.
2. Read `describe_workflow` once for each of `flux2-klein-txt2img`, `ace-step-music` and `wan-i2v`.
3. Queue all pictures with `wait_s=0`, plus the 2 music takes. Keep a `key → job_id` list in `assets/images/map.txt`.
4. View each finished job with `get_job` and `return_image=true`, and **check every candidate** (SKILL.md, "Checking pictures"). Batch-4 jobs are the risky ones (counts, groups).
5. Record each pick as you decide: append `<key> <job_id> image_<n>` to `assets/images/picks.txt`.
6. For a picture that fails, choose how to fix it:
   - **One detail wrong:** edit the picture (see "Fixing a picture by editing" below).
   - **Whole picture wrong:** rewrite its prompt in story.py and queue it again at batch 4 with a new seed. Fix story.py rather than the JSON, so the record stays true.
7. Run `python $S/picks.py $ID copy`. It reports keys still missing, and jobs whose files aren't on disk yet: **files appear only after `get_job`**, so call `get_job` on those.
8. **Music:**
   - Copy both takes' flac files to `assets/music/` (paths come from `get_job`).
   - Measure them with `ffmpeg -af ebur128=peak=true`.
   - Pick the softer take with a peak below 0 dBFS. A take that clips is out.
   - Convert it: `ffmpeg -i <take>.flac -b:a 192k assets/music/lullaby.mp3`.
9. **Clips (after the pictures are picked):**
   1. Serve the pictures, run in the background: `cd projects/$ID/assets/images && python -m http.server 8765 --bind 127.0.0.1`. The gateway rejects local paths and its own file URLs.
   2. Run `wan-i2v` for each clip with `image: http://127.0.0.1:8765/<key>.png` and the params from `prompts.json`. Each takes about 4 minutes, and they run one at a time.
   3. Wait in the background until the jobs finish, then call `get_job` on each so the `video_1.mp4` files are written. Copy them to `assets/video/<key>.mp4`.
   4. Extract frames at 0.5, 2.5 and 4.6 s into one sheet and check them for morphing.
   5. Stop the http server.
10. Build the manifest and write the checkpoint:
    ```
    python $S/picks.py $ID sheet                        # review/picks_1.jpg, picks_2.jpg
    python $S/build_manifest.py $ID --music-job <job>   # re-run after clips land
    python $S/checkpoint.py $ID assets --awaiting
    ```
11. Send the user the picks sheets and the clip-frame sheet, and give the real total minutes. Say which pictures you redid and why, and any compromise (e.g. "p20 has no shell; the narration there doesn't mention it").

### Fixing a picture by editing

Use `flux2-klein-9b-edit` (read its `describe_workflow` once). Its params are `prompt`, `image_1`…`image_6`, `seed` and `steps` (4).

1. The gateway rejects local paths, so serve the candidate over http: put a copy in a folder, run `python -m http.server 8765 --bind 127.0.0.1` there in the background, and pass `image_1: http://127.0.0.1:8765/<file>.png`.
2. Write one change per edit as plain sentences. First the change, then what stays the same:
   > In image 1, change only the Gingerbread Man's buttons: give him exactly three small round red candy buttons in a straight vertical line down the middle of his tummy, one near his neck, one in the middle of his tummy and one just above his legs, and paint over the two red buttons on his hips with plain golden-brown cookie. Keep everything else in image 1 exactly the same: his face, pose and icing, the grandmother and grandfather in the doorway, the cottage, the pumpkins, the soft watercolor and pencil style, the colours and the sunny light.
3. Run 2 seeds. One may leave a smudge where something was painted over, so compare each result with the original at full size.
4. Record the pick as `<key> <job_id> image_1` in `picks.txt`. The edit comes out about 1360×768, and `picks.py copy` scales it to 1536×864; at that size it looked as sharp as the original.
5. Add a note in story.py beside the picture's prompt saying the pick is an edited redraw, so a later regeneration knows to re-apply the edit.

**Character references for a new picture.** Pass approved pictures as image 1 and image 2 and describe the new scene in full ("The orange fox from image 1 … The Gingerbread Man from image 2 …"). In a test, the fox kept its face, ears, tail and black legs from p16 far more closely than a text-only redraw does. Two caveats:
- The result borrows image 1's background, so describe the new setting in detail.
- Counts still aren't guaranteed: the Gingerbread Man showed two buttons. Check the candidate like any other.

## 5. Edit

```
python $S/checkpoint.py $ID assets --approved      # after the user approves
python $S/build_edit.py $ID
python $S/checkpoint.py $ID edit
```
Check the mix: `ffmpeg -i projects/$ID/assets/audio/mix.m4a -af ebur128=peak=true -f null -`. It should read about -16 LUFS with the peak below -1 dBFS.

## 6. Compose: render, check, fix

Render in the background (roughly 25 min for a 12-minute episode with --gl=angle):
```
cd remotion-composer && mkdir -p /d/tmp/remotion && TEMP='D:\tmp\remotion' TMP='D:\tmp\remotion' \
  npx remotion render src/index.tsx Explainer ../projects/$ID/renders/<id_with_underscores>.mp4 \
  --props=public/demo-props/$ID.json --concurrency=28 --gl=angle --log=error > ../projects/$ID/renders/render.log 2>&1
```
- Export the 1080p master only; no 720p copy.
- While it runs, the only progress sign is the growing `D:/tmp/remotion/react-motion-render*/pre-encode.mp4`.

When it finishes:
```
python $S/check_render.py $ID
```
Look at `review/render_frames.jpg` and `review/pauses.jpg`. Typical problems are:
- count badges off their objects or touching the question pill;
- a question wrapping awkwardly;
- the title or The End card covering a face.

**Fixing one stretch without re-rendering everything:**
1. Fix story.py (e.g. `COUNT_BADGES`) and re-run `build_edit.py`.
2. Find the overlay's `in_seconds` and `out_seconds` in the props. Frames = seconds × 30.
3. Render only that stretch, with a little margin, from `remotion-composer`:
   ```
   npx remotion render src/index.tsx Explainer D:/tmp/remotion/fix.mp4 --props=public/demo-props/$ID.json --concurrency=28 --frames=<a>-<b> --gl=angle --muted
   ```
4. Splice it in, re-encoding the video and copying the audio unchanged:
   ```
   ffmpeg -i master_old.mp4 -itsoffset <a/30> -i fix.mp4 -filter_complex "[0:v][1:v]overlay=eof_action=pass:enable='between(t,<a/30>,<b/30>)'[v]" -map "[v]" -map 0:a -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a copy -movflags +faststart <master>.mp4
   ```
5. Check frames just before, inside and after the splice.
6. Tell the user where the old master is so they can delete it.

## 7. Publish (gate)

```
python $S/thumbs.py $ID                       # review/thumb/options.jpg + renders/thumbnail.png
python $S/build_publish.py $ID ["warning" ...] # SRT, description.txt, render_report, final_review, publish_log
python $S/checkpoint.py $ID compose
python $S/checkpoint.py $ID publish --awaiting
```
1. Look at `options.jpg` yourself. Make sure the title pill doesn't hide a face; if it does, change `pick` and run `thumbs.py` again.
2. Send the user `options.jpg` and `description.txt`, and list the renders folder (master, thumbnail, SRT, description).
3. When the user approves, run `checkpoint.py $ID publish --approved`.
4. **Never upload.** The user uploads a private draft, marked "Made for Kids", with the SRT added as captions.
