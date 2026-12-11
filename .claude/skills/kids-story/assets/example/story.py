"""The Pirate Lost His Parrot — the reference episode, rewritten as a story file.

A story file is the only file you write per episode. Every script in
.claude/skills/kids-story/scripts/ reads it (plus the project's artifacts), so
change the story here and re-run the scripts; never hand-edit their output.

Rules that matter (see references/story-file.md for the full guide):
- Line speakers: MOM, LILY, MAX, plus any keys in EXTRA_VOICES.
- A pause is ("PAUSE", seconds, "on-screen question"); Mom asks the question in
  the line before it, Lily and Max answer in the lines after it.
- PLAN covers every line of every chapter exactly once, in order:
  (first_line, last_line, picture, camera, particles, extras).
"""

# ---------------------------------------------------------------- identity
TITLE = "The Pirate Lost His Parrot"            # title card + YouTube
SCRIPT_TITLE = "Yo-Ho, Where Did Coco Go? The Pirate Lost His Parrot"
TARGET_MINUTES = 12

# Extra character voices. Mom voices them (as in Three Little Pigs), shifted
# in rate/pitch so children can tell them apart. Series voices are fixed in
# the scripts and never change.
EXTRA_VOICES = {
    "CAPTAIN": ("en-US-AvaNeural", "-10%", "-40Hz"),
    "COCO": ("en-US-AvaNeural", "+5%", "+40Hz"),
}
EXTRA_WPS = {"CAPTAIN": 2.0, "COCO": 2.3}      # words per second, for estimates
SPEAKER_DIRECTIONS = ("MOM warm, unhurried, smiling; LILY bright and confident; MAX excited, a little silly; "
                      "CAPTAIN jolly, low and kind; COCO chirpy and small. Before each PAUSE Mom looks at the camera.")
NAMES = {"captain": "Captain Barnaby", "parrot": "Coco", "ship": "the Jolly Jellybean", "island": "Palm Tree Island",
         "helpers": ["Sally the seagull", "Clicky the crab", "Tilly the sea turtle"]}
SOURCE = "Original story; lost-child safety per research_brief (stay put, call out, safe helper, tell your grown-up)"
ENERGY_CURVE = "cozy open, worried middle, joyful reunion, soft sleepy close"

# ---------------------------------------------------------------- music
# One ACE-Step track (comfy-gateway ace-step-music), looped under the story.
MUSIC = {"prompt": "gentle music-box and soft felt piano lullaby with a lilting sea-shanty melody, slow, calm, "
                   "warm, sleepy, instrumental, no drums, no vocals",
         "bpm": 72, "duration": 120}

# ---------------------------------------------------------------- pictures
# Character and place constants, pasted into every prompt so the look stays
# the same from picture to picture. Say "one" / "only one" for every animal.
S = "Soft watercolor children's picture-book illustration with gentle pencil linework, warm pastel colors, rounded friendly shapes. A wordless picture with no text."

CAP = 'Captain Barnaby, a round, cheerful, kind pirate with rosy cheeks, a big curly orange beard, a red-and-white striped shirt, a short blue coat and a big floppy brown hat with one long cream feather; he has two friendly eyes and no eyepatch'

COCO = 'Coco, one small parrot with a bright green body, a red head, and blue and yellow wing tips'

SHIP = 'the Jolly Jellybean, a small round wooden pirate ship with patched cream sails and a little striped flag'

SEA = 'a sparkly turquoise sea'

# ---------------------------------------------------------------- the story
# (speaker, text) lines and ("PAUSE", seconds, "question") pauses. intro and outro are in the bedroom.
CHAPTERS = [
('intro', 'Story time in the cozy bedroom', [
    ('MOM', 'Okay, my little ones. Pajamas on? Teeth brushed?'),
    ('LILY', 'Yes!'),
    ('MAX', 'I brushed them like a pirate! Arrr!'),
    ('MOM', "Like a pirate! Well, that's perfect, because tonight's story has a pirate in it. A very kind pirate, a little wooden ship, and a parrot who goes missing."),
    ('LILY', 'Oh no! A missing parrot?'),
    ('MOM', "Don't worry. We're going to help the pirate find her. Whenever I ask a question, you can shout out the answer. And you too, my friend watching at home! Ready, crew?"),
    ('LILY', 'Ready!'),
    ('MAX', 'Aye aye, Captain Mom!'),
]),
('ch1', 'Captain Barnaby and Coco', [
    ('MOM', 'Once upon a time, on a sparkly blue sea, there sailed a little round ship called the Jolly Jellybean.'),
    ('MOM', "Her captain was Captain Barnaby. He had a curly orange beard, a stripy shirt, and a big floppy hat with a feather on top. He wasn't a scary pirate at all. He was the friendliest pirate on the whole sea."),
    ('MOM', "And Captain Barnaby's very best friend was a little parrot named Coco."),
    ('MOM', "Let's look closely at Coco. What colors can you see on her feathers?"),
    ('PAUSE', 6, 'What colors is Coco?'),
    ('LILY', 'Green! And a red head!'),
    ('MAX', 'And blue and yellow on her wings!'),
    ('MOM', 'Wow, great looking! Green, red, blue, and yellow. Coco is a rainbow parrot.'),
]),
('ch2', "The captain's rule", [
    ('MOM', 'Every morning, Coco woke the captain up with their special song.'),
    ('COCO', 'Yo-ho, yo-ho, a-sailing we go!'),
    ('CAPTAIN', 'Good morning, Coco, my feathery friend!'),
    ('MOM', 'And every night, before bed, Captain Barnaby told Coco his most important rule.'),
    ('CAPTAIN', 'Coco, if you ever get lost, stay right where you are, and sing our song as loud as you can. Then I will follow your song and find you.'),
    ('MOM', "Let's remember that rule. It's going to be very important later. If you get lost, stay right where you are, and call out."),
    ('MAX', 'Stay where you are!'),
    ('LILY', 'And call out!'),
]),
('ch3', "Where's Coco?", [
    ('MOM', 'But one morning, the sun came up, and the waves went swish, swish... and there was no song.'),
    ('MOM', 'Captain Barnaby opened one sleepy eye. Coco? Her perch was empty!'),
    ('MOM', "He looked under his floppy hat. No Coco. He looked inside the apple barrel. No Coco. He climbed all the way up to the crow's nest, at the very top of the mast. No Coco anywhere!"),
    ('MOM', "So Captain Barnaby cupped his hands and called out over the sea. Let's call with him. Say it with me: Yo-ho, yo-ho, where did Coco go?"),
    ('PAUSE', 6, 'Yo-ho, yo-ho, where did Coco go?'),
    ('LILY', 'Yo-ho, yo-ho, where did Coco go?'),
    ('MAX', 'Yo-ho, yo-ho, where did Coco GO?'),
    ('MOM', 'What a loud crew! But the only answer was the swish, swish of the waves.'),
]),
('ch4', 'A worried captain', [
    ('MOM', 'Captain Barnaby sat down on the deck. His shoulders drooped, and his beard drooped, and even the feather on his hat drooped.'),
    ('MOM', 'How do you think Captain Barnaby feels right now?'),
    ('PAUSE', 6, 'How does the captain feel?'),
    ('LILY', 'Worried. And sad.'),
    ('MAX', 'I would be scared if I lost my bunny.'),
    ('MOM', "You're right. He feels worried and sad, just like you would if you lost your bunny, Max. And do you know what helps when we feel worried? A big, slow breath. Let's do one together. Breathe in... and out."),
    ('MOM', 'Captain Barnaby took a big, slow breath too. Then he stood up tall.'),
    ('CAPTAIN', "I won't give up. I'm going to find my Coco!"),
]),
('ch5', 'Sally the seagull', [
    ('MOM', 'Just then, a seagull landed on the railing with a flap and a flutter. Her name was Sally.'),
    ('CAPTAIN', 'Sally! Have you seen a little parrot? Green, with a red head?'),
    ('MOM', 'Sally nodded. I saw a little green bird early this morning, she said. She was flying toward Palm Tree Island.'),
    ('MOM', "Hmm. Why do you think Coco flew all the way to the island? What do you think she's doing there?"),
    ('PAUSE', 6, 'Why did Coco fly away?'),
    ('MAX', 'She wanted to play on the beach!'),
    ('LILY', "Maybe she's looking for something."),
    ('MOM', "Ooh, good guesses! Let's keep reading and find out. Captain Barnaby pulled up the anchor, and the Jolly Jellybean sailed off toward Palm Tree Island."),
]),
('ch6', 'Feathers in the sand', [
    ('MOM', 'The little ship bumped softly onto the sandy beach. Captain Barnaby hopped out, and right there in the sand, he saw something.'),
    ('MOM', "Feathers! Coco's feathers! One red feather, one blue feather, and one yellow feather, all in a line."),
    ('MOM', "Let's count the feathers together. Point with your finger. Ready?"),
    ('PAUSE', 6, 'How many feathers?'),
    ('LILY', 'One, two, three!'),
    ('MAX', 'Three feathers! Red, blue, yellow!'),
    ('MOM', 'Three feathers! And they made a trail, all the way up the beach, toward the palm trees.'),
    ('CAPTAIN', 'A feather trail! Coco went this way!'),
]),
('ch7', 'Clicky the crab', [
    ('MOM', 'At the end of the beach, a little orange crab was sitting on a rock. Click, click, went his claws. His name was Clicky.'),
    ('CAPTAIN', 'Excuse me, Clicky. Have you seen my parrot?'),
    ('MOM', 'Clicky pointed one claw up the twisty path into the green jungle. She went that way, click, click, he said.'),
    ('MOM', "Captain Barnaby walked into the jungle. The trees were tall, and the leaves were big, and it was very quiet. Let's help him call again. Ready?"),
    ('PAUSE', 6, 'Yo-ho, yo-ho, where did Coco go?'),
    ('LILY', 'Yo-ho, yo-ho, where did Coco go?'),
    ('MAX', 'Coco! Where are you?'),
    ('MOM', "The captain listened, and listened. But the jungle was very big, and he couldn't hear anything yet."),
]),
('ch8', 'Meanwhile, Coco...', [
    ('MOM', "Now, let's find out what happened to Coco. Early that morning, while the captain was still snoring, Coco had a secret plan."),
    ('COCO', "Today is Captain Barnaby's birthday! I will find him the shiniest shell on Palm Tree Island!"),
    ('MOM', 'So she flew to the island, and on the beach she found it. A shiny pink shell, swirly and sparkly, the most beautiful shell she had ever seen.'),
    ('MOM', 'But then, a yellow butterfly fluttered past her beak. Flitter, flutter! Coco chased it, into the jungle, around the trees, deeper and deeper...'),
    ('MOM', 'Until the butterfly flew away, and Coco looked around. Big trees. Big leaves. Which way was the beach? Coco was lost!'),
    ('MOM', "Oh dear. Coco is lost. What should Coco do? Remember the captain's rule?"),
    ('PAUSE', 7, "What should Coco do if she's lost?"),
    ('LILY', 'Stay right where she is!'),
    ('MAX', 'And sing the song really loud!'),
    ('MOM', "Yes! You remembered! When you're lost, don't run around looking. Stay right where you are, call out, and if you see a safe helper, like a police officer or a mommy with kids, you can ask them for help."),
]),
('ch9', 'Coco sings', [
    ('MOM', 'Coco sat very still on a branch. She held her shiny shell tight. She took a big, slow breath. And she sang, as loud as she could.'),
    ('COCO', 'Yo-ho, yo-ho, a-sailing we go!'),
    ('MOM', 'A big, gentle sea turtle was resting under the tree. Her name was Tilly.'),
    ('MOM', 'Are you lost, little bird? asked Tilly. Then I will stay right here with you until your captain comes.'),
    ('MOM', 'And far away, in the jungle, Captain Barnaby stopped. He heard something. A tiny little song.'),
    ('MOM', 'Which way should he go? Follow the...'),
    ('PAUSE', 5, 'Follow the ...'),
    ('LILY', 'Song!'),
    ('MAX', 'Follow the song!'),
    ('MOM', 'Follow the song! Louder and louder it got, until Captain Barnaby pushed aside a great big leaf, and there she was.'),
    ('CAPTAIN', 'Coco!'),
    ('COCO', 'Captain!'),
    ('MOM', 'Coco flew straight into his arms, and he gave her the biggest, gentlest hug in the whole wide world.'),
]),
('ch10', 'A birthday surprise', [
    ('CAPTAIN', 'Coco, why did you fly away?'),
    ('MOM', 'Coco held out the shiny pink shell.'),
    ('COCO', 'Happy birthday, Captain!'),
    ('MOM', "Captain Barnaby's eyes got very wide. My birthday? I forgot it was my birthday!"),
    ('MOM', "What do we say to someone on their birthday? Let's say it to Captain Barnaby. Ready?"),
    ('PAUSE', 5, 'What do we say on a birthday?'),
    ('LILY', 'Happy birthday, Captain Barnaby!'),
    ('MAX', 'Happy birthday! Arrr!'),
    ('MOM', 'Happy birthday! The captain put the shiny shell right on his floppy hat, next to his feather.'),
    ('CAPTAIN', "Coco, this is the best present ever. But next time, please tell me before you fly away, so I don't worry."),
    ('COCO', 'I promise, Captain.'),
]),
('ch11', 'Sailing home', [
    ('MOM', 'Then Tilly the turtle, and Clicky the crab, and Sally the seagull all came to the beach for a birthday picnic, with coconut cake and pineapple juice.'),
    ('MOM', 'And when the sun turned orange and pink, Captain Barnaby and Coco sailed home on the Jolly Jellybean, singing their song all the way.'),
    ('COCO', 'Yo-ho, yo-ho, a-sailing we go!'),
    ('MOM', 'That night, Coco curled up on her perch, and the captain tucked a tiny blanket around her. Goodnight, Coco. Goodnight, Captain. And the waves went swish, swish, all night long.'),
]),
('outro', 'Goodnight', [
    ('MOM', 'So, what did Coco do when she was lost?'),
    ('LILY', 'She stayed where she was, and she sang!'),
    ('MAX', 'And the turtle stayed with her!'),
    ('MOM', "That's right. If you ever get lost, stay where you are, call out, and find a safe helper. And always tell your grown-up before you go somewhere."),
    ('MOM', 'What was your favorite part of the story?'),
    ('PAUSE', 6, 'What was your favorite part?'),
    ('MAX', 'The feathers! And the crab! Click, click!'),
    ('LILY', 'When Coco gave him the shiny shell.'),
    ('MOM', 'Mine too. Thank you for helping Captain Barnaby find Coco. Goodnight, my loves. And goodnight to you too, my friend. Sweet dreams.'),
]),
]

# key: (one-line caption for the scene plan, full FLUX prompt). Keys p01, p02, ... in story order.
PICTURES = {
    'p01': ('Wide sparkly blue sea in morning sun; the Jolly Jellybean, a small round wooden ship with patched cream sails, bobbing on gentle waves',
            f'{S} A wide view of {SEA} on a sunny morning, with {SHIP} bobbing on gentle waves, puffy clouds and a few seagulls far away. Peaceful, wide establishing shot.'),
    'p02': ('Captain Barnaby (round, kind, curly orange beard, red-and-white striped shirt, short blue coat, big floppy brown hat with one feather; no eyepatch, no sword) on deck, smiling, Coco on his shoulder',
            f'{S} {CAP} stands on the wooden deck of his little ship, smiling warmly, with {COCO} perched on his shoulder. Ropes, barrels and a blue sea behind. Sunny, medium shot.'),
    'p03': ('Close-up of Coco the parrot (bright green body, red head, blue and yellow wing tips) on a wooden perch, colors clearly visible',
            f"{S} A close-up of {COCO}, perched on a little wooden perch on a ship's deck, wings slightly open so the blue and yellow wing tips show, bright friendly eyes. Blue sea and sky behind, soft light, close-up."),
    'p04': ("Morning on deck: Coco perched on the brim of the captain's hat singing, music notes; the captain stretching and yawning in his hammock",
            f'{S} Morning on the deck of a little wooden ship: {CAP} yawns and stretches in a rope hammock, while {COCO} perches on the brim of his floppy hat, beak open, singing, little music notes floating in the air. Golden sunrise light, medium shot.'),
    'p05': ('Night on deck under stars and a lantern: the captain sits on a barrel gently telling Coco (on his finger) his important rule',
            f'{S} Night on the deck of a little wooden ship under a sky full of twinkling stars and a crescent moon: {CAP} sits on a barrel beside a glowing lantern, gently talking to {COCO}, who sits on his finger and listens. Calm, cozy, medium shot.'),
    'p06': ("Morning: the captain in his hammock opening one eye, Coco's little wooden perch beside him empty",
            f'{S} Morning on the deck of a little wooden ship: {CAP} lies in a rope hammock with one sleepy eye open, looking at a small empty wooden perch beside him. Only the empty perch, no bird anywhere. Soft morning light, medium shot.'),
    'p07': ('The captain peeking into an apple barrel on deck, his hat tipped, looking for Coco',
            f'{S} {CAP} bends over and peeks into a big wooden barrel full of red apples on the deck of his little ship, his floppy hat tipping forward, searching. No bird in the picture. Funny, sunny, medium shot.'),
    'p08': ("The captain high in the crow's nest at the top of the mast, hands cupped around his mouth, calling out over the wide sea",
            f"{S} {CAP} stands in the round crow's nest at the very top of a tall wooden mast, hands cupped around his mouth, calling out over a wide sparkly sea. No bird in the picture. Blue sky, view from below, wide shot."),
    'p09': ('The captain sitting sadly on the deck, shoulders, beard and hat feather drooping, the empty perch beside him',
            f'{S} {CAP} sits sadly on the wooden deck of his little ship, shoulders slumped, beard and hat feather drooping, looking at a small empty wooden perch beside him. No bird in the picture. Soft muted light, gentle sad mood, medium shot.'),
    'p10': ('The captain standing up tall and determined on deck, one fist raised, sunny sky',
            f'{S} {CAP} stands up tall and determined on the deck of his little ship, one fist raised bravely, his hat feather standing straight up, the sea sparkling behind him. No bird in the picture. Bright, hopeful, medium shot.'),
    'p11': ("Sally the seagull (white and grey, friendly) perched on the ship's railing, talking to the captain and pointing a wing toward the horizon",
            f'{S} Only one seagull: a friendly white and grey seagull named Sally perches on the wooden railing of a little ship and points one wing toward the horizon, talking to {CAP}, who leans in to listen. No parrot in the picture. Sunny, medium shot.'),
    'p12': ('The Jolly Jellybean sailing toward a small round island with tall palm trees and a green jungle hill',
            f'{S} {SHIP} sails across {SEA} toward a small round island with tall leaning palm trees, a golden sandy beach and a green jungle hill. Bright sunny day, wide shot.'),
    'p13': ('The little ship resting on a sandy beach, the captain hopping out onto the sand, palm trees',
            f'{S} A small round wooden pirate ship with patched cream sails rests on a golden sandy beach. {CAP} hops down from the ship onto the sand. Tall palm trees, gentle waves. No bird in the picture. Sunny, wide shot.'),
    'p14': ('Close-up of the sand: exactly three feathers in a straight row, one red on the left, one blue in the middle, one yellow on the right, clearly countable',
            f'{S} A close-up of smooth golden sand on a beach with exactly three single bird feathers lying in a straight horizontal row with space between them: one red feather on the left, one blue feather in the middle, and one yellow feather on the right. Nothing else on the sand. Soft sunlight, close-up from above.'),
    'p15': ('Clicky, a small orange crab on a rock, pointing one claw up a twisty path into a green jungle; the captain kneeling to listen',
            f'{S} Only one crab: a small friendly orange crab named Clicky sits on a grey rock at the edge of a beach, pointing one claw up a twisty sandy path that leads into a green jungle. {CAP} kneels on the sand to listen. No bird in the picture. Sunny, medium shot.'),
    'p16': ('The captain walking into a big leafy green jungle with tall trees, calling with cupped hands, sun dappling through leaves',
            f'{S} {CAP} walks along a path into a big leafy green jungle with tall trees and huge leaves, hands cupped around his mouth, calling out. Sunbeams dapple through the leaves. No bird in the picture. Gentle, wide shot.'),
    'p17': ('Dawn: Coco flying away from the anchored ship with a determined little smile, the captain snoring in his hammock',
            f'{S} Pale pink dawn over a calm sea: {COCO} flies away from {SHIP} with a determined little smile, while {CAP} sleeps in a hammock on the deck. Soft dawn light, wide shot.'),
    'p18': ('Coco on the beach holding a shiny swirly pink seashell in her beak, sparkles around it',
            f'{S} {COCO} stands on a golden sandy beach holding one shiny swirly pink seashell in her beak, little sparkles around the shell, proud happy eyes. Close medium shot, bright sunshine.'),
    'p19': ('Coco happily chasing a yellow butterfly through big jungle leaves',
            f'{S} {COCO} flies happily through big green jungle leaves, chasing one small yellow butterfly just ahead of her beak. Playful, sunbeams, medium shot.'),
    'p20': ('Coco alone on a branch among big jungle leaves, looking around a little worried, holding the pink shell (gentle, bright, not scary)',
            f'{S} {COCO} sits alone on a branch among big green jungle leaves, holding a shiny pink seashell, looking around a little worried and unsure. Gentle bright daylight, soft friendly mood, medium shot.'),
    'p21': ('Coco singing on a low branch with music notes; Tilly, a big gentle green sea turtle with a kind smile, resting under the tree',
            f'{S} {COCO} sits on a low branch singing with her beak open, little music notes floating up. Under the tree rests Tilly, one big gentle green sea turtle with a kind smile and a patterned shell. Jungle clearing, sunbeams, medium-wide shot.'),
    'p22': ('The captain in the jungle with a hand cupped to his ear, listening, tiny music notes floating toward him through the leaves',
            f'{S} {CAP} stands in a leafy green jungle with one hand cupped to his ear, listening hopefully, as tiny musical notes float toward him through the leaves. No bird in the picture. Dappled sunlight, medium shot.'),
    'p23': ('Joyful reunion: the captain hugging Coco gently to his cheek in the jungle, Tilly the turtle smiling nearby',
            f'{S} A joyful reunion in a jungle clearing: {CAP} gently hugs {COCO} against his cheek with both hands, eyes closed with happiness. A big gentle green sea turtle smiles nearby. Warm sunlight, tender, medium shot.'),
    'p24': ('Coco holding out the shiny pink shell to the captain, his eyes wide with happy surprise',
            f'{S} {COCO} holds out one shiny swirly pink seashell to {CAP}, whose eyes are wide with happy surprise. Jungle edge near the beach, bright sunlight, medium close shot.'),
    'p25': ('The captain beaming with the pink shell tucked into his floppy hat next to the feather, Coco on his shoulder',
            f'{S} {CAP} beams with joy, a shiny pink seashell tucked into the band of his floppy hat next to the feather, with {COCO} perched on his shoulder. Sandy beach and palm trees behind. Cheerful, medium shot.'),
    'p26': ('Beach birthday picnic on a checkered blanket: the captain, Coco, Sally the seagull, Clicky the crab and Tilly the turtle, a coconut cake and pineapple juice',
            f'{S} A birthday picnic on a red checkered blanket on a sandy beach under palm trees: {CAP} sits in the middle with {COCO} on his shoulder; on the left one white and grey seagull; on the right one small orange crab; behind them one big green sea turtle. A round coconut cake and cups of pineapple juice on the blanket. Joyful, wide shot.'),
    'p27': ('The Jolly Jellybean sailing home across a calm sea at an orange and pink sunset',
            f'{S} {SHIP} sails home across a calm sea at sunset, orange and pink sky reflecting on gentle waves, a tiny silhouette of the captain at the wheel. Peaceful, wide shot.'),
    'p28': ('Cozy ship cabin at night lit by a lantern: the captain gently tucking a tiny blanket over Coco asleep on her perch',
            f"{S} A cozy little ship's cabin at night lit by a warm hanging lantern, a round porthole showing the moon: {CAP} gently tucks a tiny patchwork blanket over {COCO}, who sleeps on her wooden perch with eyes closed. Tender, sleepy, medium shot."),
}

# ---------------------------------------------------------------- motion clips
# About 3 story pictures become 5 s wan-i2v clips (bed_wide.mp4 is already in the
# series set). Pick calm establishing or joyful moments; avoid hands and crowds,
# which morph. key: (caption, motion prompt — describe only what moves next).
CLIPS = {
    "p01": ("ship gently rocking on sparkling waves, sails fluttering",
            "Soft watercolor picture-book animation. The little ship bobs gently up and down on the slow waves, its striped flag flutters "
            "softly in the breeze, the water sparkles and the clouds drift slowly to the right. Static shot, calm and peaceful."),
    "p19": ("butterfly fluttering, Coco flapping after it, leaves swaying",
            "Soft watercolor picture-book animation. The parrot flaps her wings gently and glides forward after the little yellow butterfly, "
            "which flutters ahead; the big jungle leaves sway softly and sunbeams shimmer. Slow pan following the parrot, playful and gentle."),
    "p27": ("ship gliding home, waves shimmering in sunset light",
            "Soft watercolor picture-book animation. The little ship sails slowly forward across the calm sea, its sail gently filling with wind, "
            "the sunset light shimmers on the small waves and the pink clouds drift slowly. Slow gentle dolly in, peaceful and sleepy."),
}

# Keep only the clean start of a clip that morphs late: key: (start s, seconds, speed). Default (0, 5.0, 0.85).
CLIP_TRIM = {}

# ---------------------------------------------------------------- scene plan
# chapter: [(first_line, last_line, picture, camera, particles, extras)]
# extras: pause=1 (row starts on a PAUSE line), clip=1 (use the CLIPS motion clip),
#         count=N (count badges, see COUNT_BADGES), overlay='Title: ...' / 'The End'.
PLAN = {
  'intro': [
    (0, 2, 'bed_wide', 'zoom-in', 'fireflies', {'overlay': 'Title: The Pirate Lost His Parrot', 'clip': 1}),
    (3, 3, 'bed_mom_camera', 'static', 'fireflies', {}),
    (4, 4, 'bed_kids_worried', 'ken-burns', 'fireflies', {}),
    (5, 5, 'bed_mom_camera', 'zoom-in', 'fireflies', {}),
    (6, 7, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
  ],
  'ch1': [
    (0, 0, 'p01', 'pan-right', 'sparkles', {'clip': 1}),
    (1, 1, 'p02', 'zoom-in', 'sparkles', {}),
    (2, 2, 'p03', 'ken-burns', 'petals', {}),
    (3, 3, 'bed_mom_camera', 'static', 'fireflies', {}),
    (4, 4, 'p03', 'zoom-in', 'sparkles', {'pause': 1}),
    (5, 7, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
  ],
  'ch2': [
    (0, 2, 'p04', 'pan-left', 'light-rays', {}),
    (3, 4, 'p05', 'zoom-in', 'fireflies', {}),
    (5, 5, 'bed_mom_camera', 'static', 'fireflies', {}),
    (6, 7, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
  ],
  'ch3': [
    (0, 1, 'p06', 'zoom-in', 'light-rays', {}),
    (2, 2, 'p07', 'pan-right', 'sparkles', {}),
    (3, 3, 'p08', 'drift-up', 'light-rays', {}),
    (4, 4, 'p08', 'zoom-out', 'sparkles', {'pause': 1}),
    (5, 6, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
    (7, 7, 'p01', 'pan-left', 'mist', {}),
  ],
  'ch4': [
    (0, 0, 'p09', 'zoom-in', 'mist', {}),
    (1, 1, 'bed_mom_camera', 'static', 'fireflies', {}),
    (2, 2, 'p09', 'zoom-out', 'mist', {'pause': 1}),
    (3, 4, 'bed_kids_worried', 'ken-burns', 'fireflies', {}),
    (5, 5, 'bed_wide', 'static', 'fireflies', {}),
    (6, 7, 'p10', 'drift-up', 'light-rays', {}),
  ],
  'ch5': [
    (0, 2, 'p11', 'pan-right', 'sparkles', {}),
    (3, 3, 'bed_mom_camera', 'static', 'fireflies', {}),
    (4, 4, 'p11', 'zoom-in', 'sparkles', {'pause': 1}),
    (5, 6, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
    (7, 7, 'p12', 'pan-left', 'light-rays', {}),
  ],
  'ch6': [
    (0, 0, 'p13', 'zoom-in', 'sparkles', {}),
    (1, 1, 'p14', 'pan-right', 'sparkles', {}),
    (2, 2, 'bed_mom_camera', 'zoom-in', 'fireflies', {}),
    (3, 3, 'p14', 'static', 'sparkles', {'pause': 1, 'count': 3}),
    (4, 5, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
    (6, 7, 'p13', 'pan-right', 'petals', {}),
  ],
  'ch7': [
    (0, 2, 'p15', 'zoom-in', 'sparkles', {}),
    (3, 3, 'p16', 'pan-right', 'mist', {}),
    (4, 4, 'p16', 'zoom-out', 'mist', {'pause': 1}),
    (5, 6, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
    (7, 7, 'p16', 'drift-up', 'light-rays', {}),
  ],
  'ch8': [
    (0, 1, 'p17', 'pan-left', 'light-rays', {}),
    (2, 2, 'p18', 'zoom-in', 'sparkles', {}),
    (3, 3, 'p19', 'pan-right', 'petals', {'clip': 1}),
    (4, 4, 'p20', 'zoom-out', 'mist', {}),
    (5, 5, 'bed_mom_camera', 'static', 'fireflies', {}),
    (6, 6, 'p20', 'zoom-in', 'mist', {'pause': 1}),
    (7, 8, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
    (9, 9, 'bed_mom_camera', 'static', 'fireflies', {}),
  ],
  'ch9': [
    (0, 1, 'p21', 'zoom-in', 'sparkles', {}),
    (2, 3, 'p21', 'pan-right', 'fireflies', {}),
    (4, 4, 'p22', 'drift-up', 'sparkles', {}),
    (5, 5, 'bed_mom_camera', 'static', 'fireflies', {}),
    (6, 6, 'p22', 'zoom-in', 'sparkles', {'pause': 1}),
    (7, 8, 'bed_kids_excited', 'ken-burns', 'sparkles', {}),
    (9, 9, 'p22', 'pan-left', 'sparkles', {}),
    (10, 12, 'p23', 'ken-burns', 'sparkles', {}),
  ],
  'ch10': [
    (0, 2, 'p24', 'zoom-in', 'sparkles', {}),
    (3, 3, 'p24', 'pan-right', 'sparkles', {}),
    (4, 4, 'bed_mom_camera', 'static', 'fireflies', {}),
    (5, 5, 'p25', 'zoom-in', 'sparkles', {'pause': 1}),
    (6, 7, 'bed_kids_laugh', 'ken-burns', 'sparkles', {}),
    (8, 10, 'p25', 'zoom-out', 'petals', {}),
  ],
  'ch11': [
    (0, 0, 'p26', 'pan-right', 'sparkles', {}),
    (1, 2, 'p27', 'static', 'light-rays', {'clip': 1}),
    (3, 3, 'p28', 'zoom-out', 'fireflies', {}),
  ],
  'outro': [
    (0, 2, 'bed_wide', 'zoom-in', 'fireflies', {}),
    (3, 3, 'bed_mom_camera', 'static', 'fireflies', {}),
    (4, 4, 'bed_wide', 'static', 'fireflies', {}),
    (5, 5, 'p23', 'ken-burns', 'sparkles', {'pause': 1}),
    (6, 7, 'bed_kids_laugh', 'ken-burns', 'sparkles', {}),
    (8, 8, 'bed_sleepy', 'zoom-out', 'fireflies', {'overlay': 'The End'}),
  ],
}

# ---------------------------------------------------------------- overlays
# Count badges for a counting pause (extras {"count": N} in PLAN). xs are the
# object centres as fractions of the frame width, y is where the badges sit
# (above the objects, below the question pill at the top). Measure them on a
# rendered frame, not on the source picture: the camera move crops it.
COUNT_BADGES = {"p14": {"xs": [0.28, 0.51, 0.73], "y": 0.27}}

# ---------------------------------------------------------------- publish
THUMBNAIL = {"text": "LOST PARROT!",                       # short, fits a 1280-wide pill at ~104 px
             "options": ["p25", "p23", "p24"],              # pictures to try; main character clearly visible
             "pick": "p23"}                                  # the one copied to renders/thumbnail.png
YOUTUBE = {
    "title": "The Pirate Lost His Parrot | Interactive Bedtime Story for Kids with Mom (Ages 4-6)",
    "hook": "Snuggle up for story time! 🌙 Mom reads a gentle pirate story to Lily and Max, and stops {pauses} times so YOUR child can join in too.",
    "summary": ("Kind Captain Barnaby wakes up and his parrot Coco is gone! He sails to Palm Tree Island and asks Sally the seagull, "
                "Clicky the crab and Tilly the turtle for help. Meanwhile, Coco is lost in the jungle... and she remembers the captain's most important rule."),
    "questions": ["What colors is Coco?", 'Sing it: "Yo-ho, yo-ho, where did Coco go?"', "How does the captain feel?",
                  "Count the feathers in the sand", "What should Coco do if she's lost?", "Follow the... (finish it!)",
                  "What do we say on a birthday?"],
    "gentle_note": ("A soft, kindergarten-friendly story with watercolor pictures and a music-box sea-shanty lullaby. Nobody is ever in danger: "
                    "Coco flew off to find a birthday present, and it ends with a hug, a beach picnic and a sleepy goodnight."),
    "parents": ("Parents: this story gently teaches a real safety rule: if you get lost, stay right where you are and call out. "
                "It also practices colors, counting, naming feelings, and telling grown-ups before you go somewhere."),
    "hashtags": ["#PirateStory", "#BedtimeStory", "#KidsStories", "#StoryTime", "#InteractiveStory", "#Kindergarten", "#Parrot"],
}
