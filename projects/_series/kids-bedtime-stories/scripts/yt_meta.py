import json
p='artifacts/publish_log.json'; log=json.load(open(p,encoding='utf-8'))
m=log['entries'][0]['metadata_used']
title="Snow White Story for Kids | Interactive Bedtime Story with Mom (Ages 4-6)"
chap="\n".join(f"{c['time']} {c['title']}" for c in m['chapters'])
tags=["#SnowWhite","#BedtimeStory","#KidsStories","#StoryTime","#InteractiveStory","#Kindergarten","#FairyTales"]
desc=f"""Snuggle up for story time! 🌙 Mom reads a gentle Snow White to Lily and Max, and stops 11 times so YOUR child can answer too.

✋ When you see "Your turn!", pause and answer together:
• What color is snow?
• Count the seven little beds
• "Mirror, mirror, on the..." (finish the rhyme!)
• What color is the apple?
• What should you do when a stranger knocks?

A soft, kindergarten-friendly retelling with watercolor pictures and a quiet music-box lullaby. No scary parts: the queen is grumpy, not frightening, Snow White keeps the door shut, and the prince wakes her with a gentle kiss on the forehead. It ends with a sleepy goodnight, perfect for bedtime. About 12 minutes, for ages 4-6.

Chapters:
{chap}

Parents: this video helps with listening, counting, colors, and stranger safety ("never take presents from strangers").

{' '.join(tags)}"""
for e in log['entries']:
    e['metadata_used'].update(title=title,description=desc,hashtags=tags,thumbnail="renders/thumbnail.png")
json.dump(log,open(p,'w',encoding='utf-8'),indent=1,ensure_ascii=False)
open('renders/description.txt','w',encoding='utf-8').write(title+"\n\n"+desc+"\n")
import jsonschema
jsonschema.validate(log,json.load(open('../../schemas/artifacts/publish_log.schema.json',encoding='utf-8')))
print(len(title),len(desc)); print(desc)
