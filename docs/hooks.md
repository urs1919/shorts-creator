# Hook, story and call-to-action rules (every video)

`[auto]` = `./sk check` tests it. Everything else is your judgment while writing.

## 1. Hook (0–3.5 s)
Viewers decide in about a second whether to swipe. All three parts start at frame 0:
- **Picture:** already moving, something strange, huge or contradictory. No fade-in, logo or empty set.
- **Voice:** ≤ 14 words and ≤ 3.5 s `[auto]`. No "Hallo", no "Wusstest du…".
- **Headline:** `k.title` (default `anim="slam"`), 2–5 words, understandable without sound.

**For the first 4 s something big and clear fills the frame.** The subject may shrink, sink or fly off only if something else takes over
the frame at the same time (e.g. the ground rushing closer while the hero falls away). Never leave an empty landscape behind.

## 2. Story
1. **One open question** carries the video, and only the payoff answers it. A myth hook may say "Falsch": then the open question is *why*.
2. **Story or journey, not a lecture.** Someone is in danger, something keeps getting bigger, or a decision has to be made. Reframe "how X works" ideas that way.
3. **First surprise by second 8** `[auto]`: a new fact or twist with a new image, in the segment with id `surprise`. No background info before it.
4. **Every sentence raises the stakes** or changes the situation. Otherwise cut it.
5. **Re-hook in the middle:** a second twist or a new set, right before or after the subscribe line.
6. **Payoff**, then straight into the **loop line** `[auto: segment id loop]`. The last line flows back into the first ("…Außer mit diesem Bleistift." → "Mit diesem Bleistift ziehst du…").

**Title:** names the mystery and never the answer; not a copy of the hook; the video keeps its promise.
Bad: "Honig verdirbt nie, weil er kaum Wasser enthält". Good: "Das älteste Essen, das noch schmeckt".

**Length:** 20–35 s, as short as the story allows (`./sk check` warns above 40 s `[auto]`).

## 3. Subscribe line
One line in the segment with id `cta`, at ~40–60% of the video (`./sk check` warns outside 35–65% `[auto]`), while the question is still open.
- One sentence, ≤ 8 words, tied to the story: "Abonnier, bevor der Bleistift leer ist." Fallback: "Abonnier, wenn du das noch nicht wusstest."
- The shot stays in the story's set (e.g. the hero points at the camera). Optional small `k.title("ABONNIEREN")`, no fake buttons.
- Never a share line ("Schick das jemandem, der…"): viewers leave as soon as it starts.

## 4. In script.yaml
Note as comments at the top: the open question, 3 hook variants (mark the pick) and 2 subscribe variants.

## Hook types (`hook_type:` label, so analytics can compare them)
| hook_type | pattern | example |
|---|---|---|
| `contradiction` | common belief → "falsch" | "Goldfische vergessen alles nach drei Sekunden? Falsch." |
| `impossible-visual` | show the absurd result first | "Mit diesem Bleistift ziehst du eine 50 Kilometer lange Linie." |
| `question` | concrete why/how question | "Warum verdirbt Honig *nie*?" |
| `number-shock` | one surprising number, shown as a thing | "In deinem Körper sind {37.000.000.000.000|37 Billionen} Zellen." |
| `challenge` | challenge the viewer | "99 % lösen das falsch. Du auch?" |
| `stakes` | consequence for the viewer | "Dieser Fehler macht deinen Handy-Akku kaputt." |
| `wrong-answer` | break the intuitive answer | "Nein, im Kamelhöcker ist *kein* Wasser." |
| `story-cold-open` | drop into the middle of a moment | "1962. Ein Komma kostet die NASA 18 Millionen Dollar." |
