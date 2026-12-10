import json, re, sys
OUT = sys.argv[1]
# (speaker, text) ; ("PAUSE", seconds, on_screen_prompt)
CH = [
("intro","Story time in the cozy bedroom",[
("MOM","Okay, my little ones. Pajamas on? Teeth brushed?"),
("LILY","Yes!"),
("MAX","Mine are super brushed!"),
("MOM","Then snuggle in close. Tonight I'm going to tell you a story about a kind princess named Snow White. And guess what? You get to help me tell it."),
("MOM","Whenever I ask a question, you can shout out the answer. And you too, my friend watching at home! You can answer with us. Ready?"),
("LILY","Ready!"),
("MAX","Ready, ready, ready!"),
]),
("ch1","The queen's wish",[
("MOM","Once upon a time, in the middle of winter, snowflakes were falling like feathers from the sky."),
("MOM","A kind queen sat by her window, sewing. The window had a frame made of shiny black wood."),
("MOM","She looked at the white snow, and she made a wish. I wish for a little girl with skin as white as snow, cheeks as rosy red as roses, and hair as black as this window frame."),
("MOM","Hmm. Let's see if you were listening. What color is snow?"),
("PAUSE",5,"What color is snow?"),
("LILY","White!"),
("MAX","White, like my socks!"),
("MOM","That's right! White, white snow. And her wish came true. A baby girl was born, and they named her Snow White."),
]),
("ch2","The magic mirror",[
("MOM","Now, after some time, a new queen came to live in the castle. She was very beautiful, but she was not very kind."),
("MOM","She had a magic mirror on the wall. And every day she asked it the very same question. Mirror, mirror, on the wall, who is the fairest one of all?"),
("MOM","Can you say it with me? Mirror, mirror, on the..."),
("PAUSE",5,"Mirror, mirror, on the ..."),
("LILY","Wall!"),
("MAX","Wall! Mirror, mirror, on the wall!"),
("MOM","Wonderful! And every day the mirror said, You, my queen, are the fairest of all. And the queen smiled a proud little smile."),
]),
("ch3","Into the forest",[
("MOM","But Snow White grew up kind and gentle, and she was lovely inside and out. One morning the mirror said something new. Snow White is the fairest of all."),
("MOM","Oh, the queen was grumpy. So, so grumpy! She called the castle huntsman and said, Take Snow White far away into the forest."),
("MAX","Uh oh. Is Snow White okay, Mommy?"),
("MOM","Don't worry, sweetheart. The huntsman had a kind heart. In the forest he whispered, Run, Snow White, run far away, where the queen can't find you. You'll be safe."),
("MOM","So Snow White ran through the tall dark trees. Owls hooted. Branches rustled. How do you think Snow White felt, all alone in the big forest?"),
("PAUSE",5,"How did Snow White feel?"),
("LILY","Scared. And lonely."),
("MAX","And kind of brave!"),
("MOM","Scared, and lonely, and brave, all at the same time. You're both right. And soon, through the trees, she saw a little light."),
]),
("ch4","The tiny cottage",[
("MOM","It was a tiny cottage with a round wooden door. Nobody was home. Snow White peeked inside."),
("MOM","Everything was so small! There was a little table with little plates, little cups, and little chairs. And upstairs, there was a row of little beds."),
("MOM","Let's count the little beds together. Ready? Point with your finger!"),
("PAUSE",8,"Count the little beds!"),
("LILY","One, two, three, four, five, six, seven!"),
("MAX","Seven beds!"),
("MOM","Seven little beds! Snow White was so tired that she lay down across them and fell fast asleep. Who do you think lives in this tiny house?"),
("PAUSE",5,"Who lives in the tiny house?"),
("MAX","Bears?"),
("LILY","Little people!"),
("MOM","Let's find out!"),
]),
("ch5","The seven dwarfs",[
("MOM","When the sun went down, seven little dwarfs came marching home. They worked all day in the mountain, digging for sparkly gems, and their lanterns twinkled like stars."),
("MOM","Their names were Pip, Bumble, Tock, Juniper, Moss, Clover, and Button."),
("MAX","Button! That's a funny name!"),
("MOM","Button was the smallest one. He found Snow White asleep and gasped. Who is this?"),
("MOM","Snow White woke up and told them her whole story. The dwarfs said, You can stay with us! And Snow White said, Thank you! I'll help you cook and sweep and sing."),
("MOM","So every day the dwarfs went off to work, and every day Snow White made yummy soup. They were the best of friends."),
]),
("ch6","The dwarfs' warning",[
("MOM","But before they left each morning, Pip wagged his finger and said, Snow White, the queen may come looking for you. Don't open the door to strangers!"),
("MOM","That's a good rule for all of us, isn't it? What do you do if a stranger knocks on the door?"),
("PAUSE",5,"What do you do if a stranger knocks?"),
("LILY","Don't open it! Get a grown-up!"),
("MAX","Go get Mommy or Daddy!"),
("MOM","Exactly right. Always get a grown-up. Good job, you two."),
]),
("ch7","Knock knock: the ribbon",[
("MOM","Back at the castle, the queen asked her mirror again. And the mirror said, Snow White, who lives with the seven dwarfs, is the fairest of all."),
("MOM","Hmph! said the queen. She put on a big disguise, a shawl and a scarf, and she looked like an old peddler lady."),
("LILY","I know it's her! It's the queen dressed up!"),
("MOM","That's right, Lily, it's just the queen in a costume. She walked to the cottage and, knock, knock, knock! Pretty ribbons for sale!"),
("MOM","Snow White loved the ribbons so much that she opened the door, just a crack. The queen tied a ribbon around her waist, tighter and tighter, until Snow White felt dizzy and sat down to rest."),
("MOM","But the dwarfs came home just in time. Bumble loosened the ribbon, and Snow White took a big breath. Phew! Remember, said Pip, don't open the door!"),
]),
("ch8","Knock knock: the comb",[
("MOM","The very next day, the queen dressed up again. Knock, knock, knock! This time she had a sparkly comb. Snow White peeked out. It was so pretty!"),
("MOM","But this was a sleepy comb. When the queen put it in Snow White's hair, Snow White yawned a great big yawn and fell asleep."),
("MOM","Luckily the dwarfs came home and pulled the comb right out. And Snow White woke right up."),
("MOM","Now, the queen is going to come one more time. Knock, knock, knock! What do you think she'll bring next?"),
("PAUSE",5,"What will she bring next?"),
("MAX","A cake!"),
("LILY","An apple! It's always the apple!"),
]),
("ch9","The shiny apple",[
("MOM","Lily guessed it. The queen brought a big, shiny apple. One side was white, and the other side was the brightest color you ever saw. What color is this side of the apple?"),
("PAUSE",5,"What color is the apple?"),
("MAX","Red!"),
("LILY","Bright red, like a fire truck!"),
("MOM","Red! But it was a sleepy apple. The queen said, Look, I'll take a bite of the white side, so you know it's safe. And she did."),
("MOM","So Snow White took one little bite of the red side. And oh! She closed her eyes and fell into a deep, deep sleep."),
("MAX","Oh no, Mommy!"),
("MOM","It's okay, Max. She's just sleeping. A very, very long nap. And the queen went back to her castle and asked her mirror, and the mirror finally said, You are the fairest of all. But the queen still didn't feel happy. Being mean never makes you happy."),
]),
("ch10","The bumpy wake-up",[
("MOM","The seven dwarfs came home and found Snow White sleeping. They tried and tried to wake her up, but she just kept sleeping. They were very sad."),
("MOM","They made a beautiful bed of glass and flowers for her on the hill, and they took turns watching over her, every day and every night."),
("MOM","One day, a kind prince came riding by. He saw Snow White and the seven sad dwarfs, and he said, Let me carry her to my castle, where the best doctors can help her."),
("MOM","So his helpers lifted the glass bed. But one of them tripped on a tree root. Bump! And the little piece of apple popped right out of Snow White's mouth. It went..."),
("PAUSE",5,"The apple went ..."),
("MAX","Pop!"),
("LILY","Pop! Pop! Pop!"),
("MOM","Pop! And Snow White opened her eyes, and stretched, and said, Where am I? And the dwarfs cheered so loudly that the birds flew up from the trees!"),
]),
("ch11","A happy ending",[
("MOM","As for the grumpy queen, her magic mirror cracked into a hundred pieces. She stomped far, far away and never bothered anyone again."),
("MOM","And Snow White and the prince had a big, happy party. Pip, Bumble, Tock, Juniper, Moss, Clover, and Button danced and danced. Even the forest animals came!"),
("MOM","If you had a party, who would you invite?"),
("PAUSE",6,"Who would you invite to your party?"),
("LILY","Grandma and my best friend Sophie!"),
("MAX","Everybody! And a dog!"),
("MOM","Everybody and a dog! What a party. And they all lived happily ever after."),
]),
("outro","Goodnight",[
("MOM","So, what do you think is the most important thing in this story?"),
("LILY","Being kind!"),
("MAX","And not opening the door to strangers!"),
("MOM","Yes! Being kind makes friends who will always help you, just like the seven dwarfs helped Snow White. And we never take food or open the door for strangers."),
("MOM","What was your favorite part of the story?"),
("PAUSE",6,"What was your favorite part?"),
("MAX","The pop!"),
("LILY","Counting the seven little beds!"),
("MOM","Mine too. Thank you for helping me tell the story. Goodnight, my loves. And goodnight to you too, my friend. Sweet dreams."),
]),
]
WPS = {"MOM": 2.1, "LILY": 2.4, "MAX": 2.4}  # Ava -8%, kids normal
GAP = 0.45
sections=[]; t=0.0; md=["# Snow White at Story Time — script draft\n","Mom: Ava · Lily (daughter): Ana · Max (son): Maisie-low\n"]
words=0; pauses=0
for cid,label,lines in CH:
    start=t; txt=[]; lines_meta=[]
    md.append(f"\n## {label}\n")
    for ln in lines:
        if ln[0]=="PAUSE":
            _,sec,prompt=ln; pauses+=1
            txt.append(f"[PAUSE {sec}s — on screen: \"{prompt}\"]")
            md.append(f"> ⏸️ **Your turn!** on screen: *{prompt}* ({sec}s countdown)\n")
            t+=sec+0.5
        else:
            sp,line=ln; n=len(line.split()); words+=n
            d=n/WPS[sp]+GAP; t+=d
            txt.append(f"{sp}: {line}")
            md.append(f"**{sp.title()}:** {line}  ")
    sections.append({"id":cid,"label":label,"text":"\n".join(txt),"start_seconds":round(start,1),"end_seconds":round(t,1),
      "speaker_directions":"MOM warm, unhurried, smiling; LILY bright and confident; MAX excited, a little silly. Before each PAUSE Mom looks at the camera.",
      "delivery_cues":{"pace":"measured","energy":"warm, cozy","pause_after_seconds":0.8}})
    t+=1.0  # page-turn hold between chapters
script={"version":"1.0","title":"Snow White at Story Time: Mom Asks, You Answer","total_duration_seconds":round(t,1),
 "voice_performance":{"performance_intent":"A loving mom reading a bedtime story; kids answer eagerly","pacing_profile":"conversational","energy_curve":"cozy open, playful middle, soft sleepy close","pause_policy":"5-8s viewer countdown before kids answer; 1s page-turn between chapters","sample_section_id":"ch2",
   "provider_notes":{"edge_tts":"MOM en-US-AvaNeural rate -8%; LILY en-US-AnaNeural; MAX en-GB-MaisieNeural rate -5% pitch -30Hz"}},
 "sections":sections,
 "metadata":{"characters":{"MOM":"narrator and mother","LILY":"daughter, ~6","MAX":"son, ~4"},"interactive_pauses":pauses,"spoken_words":words,"dwarf_names":["Pip","Bumble","Tock","Juniper","Moss","Clover","Button"],"source":"Grimm KHM 53 (public domain), softened for ages 4-6"}}
json.dump(script,open(OUT+"/script.json","w",encoding="utf-8"),indent=1,ensure_ascii=False)
md.insert(2,f"\n*{words} spoken words · {pauses} interactive pauses · estimated {t/60:.1f} min*\n")
open(OUT+"/script.md","w",encoding="utf-8").write("\n".join(md))
print(words,pauses,round(t/60,2))
