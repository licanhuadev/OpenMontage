# The crayon cast

Child's crayon drawings of the family (Mom, Lily, Max, Bunny), rigged with Meta AnimatedDrawings and moved only by
real CMU motion capture. Rigs, cut-outs and the prerendered clip library live in `assets/cast/<name>/`.
`assets/style_examples/cast_sheet.png` shows them side by side.

| Character | Look | On-screen size (w x h px, feet at 87.5% of h) |
|---|---|---|
| **Mom** | shoulder-length wavy chestnut hair, lavender cardigan, light-blue pajamas, brown slippers | 720 x 960 (tallest) |
| **Lily (~6)** | curly brown hair in two round puffs, pink pajamas with little yellow stars, bare feet | 570 x 760 |
| **Max (~4)** | messy spiky straw-blond hair, light-blue pajamas with a green dinosaur, bare feet, big round head | 480 x 640 |
| **Bunny** | white toy bunny with long pink-lined ears, blue bow, pink nose; rigged as a little person | 372 x 496 |

AnimatedDrawings normalises every character to the same height, so relative size is set by these element sizes.
The family appear on **Kids' Bedtime Picture Book Stories** (the same Mom/Lily/Max as the watercolor storytime
kit); keep their looks consistent with it when drawing scenes that show them (e.g. a sleeping picture).

## Moves (library clips, `assets/cast/<name>/library/`)

Each clip starts and ends on the same relaxed standing pose, so any chain idle -> move -> idle is seamless.

| Clip | Seconds | Reads as | Notes |
|---|---|---|---|
| `idle_static` | 3.0 | standing still | constant: can be cut anywhere |
| `idle_breathe` | 6.83 | standing, gentle sway | use for longer waits |
| `wave` | 3.0 | one big wave | greeting, "goodnight", reaching up to a star |
| `jump` | 3.4 | one jump | hops, counting ("one, two, three" = 2 clips + sparkles) |
| `walk` | 5.74 | walking in place | slide the character for travel |
| `run` | 3.8 | running in place | slide faster |
| `twist` | 5.0 | twisting dance / sway | kids' happy dance; quiet sway at low tempo |
| `dance_spin` | 5.0 | spin | fast spins can squash an arm (paper-puppet warp) |
| `dance_glide` | 6.8 | gliding dance | Mom's signature move |
| `march` | 6.0 | marching | parades |
| `shuffle` | 6.0 | tiptoe | sneaking, peeking, tiptoeing out |

Not available: sitting (the `sit` clip bends the legs badly), lying down, touching or holding hands (each
character is a separate clip). Show those with a painted still (e.g. the Twinkle sleeping picture) instead.

## Look of the scenes

Backgrounds are crayon drawings from comfy-gateway `flux2-klein-txt2img` (1920x1088, 4 steps). Prompt pattern:
"A child's crayon drawing on paper of <place>, wide landscape view. <layout: where the window/door/bed is,
an empty floor or lawn in the bottom third so characters can stand there>. Bold waxy crayon outlines and
scribbly crayon colouring, naive kid art style, soft paper texture, <mood>, no people, no text."
Keep the bottom ~third empty floor (feet land around y 985-1010). Generate 2 and pick.

## Adding a character or redrawing one

Read `references/library.md` (rig with the TorchServe container, fix the mask, render its library).
