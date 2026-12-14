# Hooks — every video, no exceptions

Viewers decide in **under 1 second** whether to swipe. The hook is three things at once, all at frame 0:
1. **Visual hook:** frame 0 is already MOVING and shows something strange, huge or contradictory (3D). Never fade in from an empty set. Never open on a logo or a title card.
2. **Spoken hook:** ≤ 14 words, ≤ 3.5 s (enforced by `./sk check`). It starts at 0.0 s with no "Hallo", no "Wusstest du…" warm-up.
3. **Text hook:** a 3D headline (2–5 words, `k.slam`) that works **without sound**.

The hook opens a loop (a question in the viewer's head) that the video only closes at the payoff. Do not resolve it in the first 50%.

## Hook types (use the `hook_type:` label so analytics can compare them)
| hook_type | pattern (German) | example |
|---|---|---|
| `contradiction` | Common belief → "falsch" | "Goldfische vergessen alles nach drei Sekunden? Falsch." |
| `impossible-visual` | Show the absurd result first | "Mit diesem Bleistift ziehst du eine 50 Kilometer lange Linie." |
| `question` | Specific, concrete why/how question | "Warum verdirbt Honig *nie*?" |
| `number-shock` | One precise, surprising number | "In deinem Körper sind {37.000.000.000.000|37 Billionen} Zellen." |
| `challenge` | Viewer is challenged | "99 % lösen das falsch. Du auch?" |
| `stakes` | Consequence for the viewer | "Dieser Fehler macht deinen Handy-Akku kaputt." |
| `wrong-answer` | Show an obviously wrong / intuitive answer, then break it | "Nein, im Kamelhöcker ist *kein* Wasser." |
| `story-cold-open` | Drop into the middle of a moment | "1962. Ein Komma kostet die NASA 18 Millionen Dollar." |

## Rules
- Concrete beats abstract: "ein Bleistift" beats "eine Menge Graphit".
- Promise a payoff the video actually delivers (no clickbait lie, because retention punishes it).
- The title (meta.title) ≠ a copy of the hook; it complements it.
- **Loop ending:** the last line should flow back grammatically or visually into the first line (e.g. "…Außer mit diesem Bleistift." → "Mit diesem Bleistift ziehst du…"). Rewatches are a strong signal.
- Re-hook at ~40% of the video ("Aber es wird noch seltsamer…" or a visual twist) to stop the mid-video swipe.

## Share / subscribe call-to-action
Shares are the strongest signal for Shorts. So most videos get **one** short, *relatable* share line, but only where it fits naturally.
- **Relatable, not generic.** Not "Teile das Video!", but name a specific person the viewer instantly thinks of, tied to the topic:
  - "Schick das dem Freund, der immer alles vergisst." (Goldfisch)
  - "Schick das jemandem, der immer sagt: Mathe braucht man nie." (Mathe)
  - "Schick das der Person, die immer zu spät kommt." (Zeit/Physik)
  - "Schick das an jemanden, der das garantiert noch nicht wusste." (fallback, the weakest)
  The best ones tease a friend ("…der dich an X erinnert", "…der immer Y behauptet"): people share to make a point or a joke.
- **Placement:** right after the payoff, typically as the start of the loop segment, so the loop line still flows into the hook
  (e.g. "Schick das dem, der immer alles vergisst. Denn: …" → "Goldfische vergessen…"). Never in the hook, never before the payoff.
- **Short:** one sentence, ≤ 10 words, ≤ ~2.5 s extra. If it would break the flow, drag the ending out or feel forced → **leave it out** (`cta: none`).
- **Visual:** the CTA shot still moves (e.g. the character points at the camera / turns to a friend). Optional small `k.title` ("SCHICK'S WEITER"), no fake UI buttons.
- **Subscribe** only rarely (series, "Teil 2"), max every ~3rd video, never together with a share line in the same video.
- Label it in script.yaml: `cta: share | subscribe | none`, so analytics can compare shares with vs. without a CTA.
- Write 2–3 CTA variants next to the hook variants (comment in script.yaml) and pick the most relatable one.
- Write 3 hook variants for each video, pick the strongest, and note the others in a comment in script.yaml.
