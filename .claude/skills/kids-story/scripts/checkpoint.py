"""Write a pipeline checkpoint from an artifact file.

    python .claude/skills/kids-story/scripts/checkpoint.py <project-id> <stage> --awaiting
    python .claude/skills/kids-story/scripts/checkpoint.py <project-id> <stage> --approved
    python .claude/skills/kids-story/scripts/checkpoint.py <project-id> <stage>             # ungated stage, completed

Gated stages (proposal, script, scene_plan, assets, publish): write --awaiting, show the user,
end your turn, and write --approved only after the user says so in chat.
"""
import sys

from _story import ROOT, load, paths, project_id

sys.path.insert(0, str(ROOT))
from lib.checkpoint import write_checkpoint  # noqa: E402

ARTIFACT = {"research": "research_brief", "proposal": "proposal_packet", "script": "script", "scene_plan": "scene_plan",
            "assets": "asset_manifest", "edit": "edit_decisions", "compose": "render_report", "publish": "publish_log"}
GATED = {"proposal", "script", "scene_plan", "assets", "publish"}

pid = project_id()
stage = sys.argv[2]
P = paths(pid)
name = ARTIFACT[stage]
data = load(P["art"] / f"{name}.json")
kw = {"pipeline_type": "animation"}
if "--awaiting" in sys.argv:
    status = "awaiting_human"
    kw.update(human_approval_required=True, human_approved=False)
elif "--approved" in sys.argv:
    status = "completed"
    kw.update(human_approval_required=True, human_approved=True)
else:
    if stage in GATED:
        sys.exit(f"{stage} is gated: use --awaiting, then --approved after the user approves")
    status = "completed"
write_checkpoint(ROOT / "projects", pid, stage, status, {name: data}, **kw)
print(stage, status)
