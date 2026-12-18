# Channel notes (feedback so far)

Read this before starting a new Short for this channel.

## Look
- English narration, English-friendly character names. Cast: Nara (mascot, purple hoodie, gold), Bix, Rook, Juno, Moss.
- House style `hood` (presets.py): dark plain head, big white eyes, white brows, hoodie, trouser legs, white sneakers,
  sleeves and round dark fists. Never stick legs or stick arms. Each character has its own neon edge glow (cheek slot).
- Must not look like the original NoCodeHack characters, nor copy another channel's mascot.

## Motion (the viewer must never see a frozen frame)
- Dialogue lines need lip sync: pose(talk=, speaking=) from lipsync(words, who, t); words.json carries "who".
- Faces change on key words (squint, surprised, smile, sad); hood faces blink on their own.
- Gestures on key words: hands_for("point" | "shrug" | "hips" | "chin" | "wave").
- Characters walk in and out with stroll()/arrival() instead of standing on one spot. Pick stories with action.
- Reference (motion): busy backgrounds with people moving, props popping in on the word, cuts every 1-2 s.

## Checks after each change
- Look for limbs or heads poking into close-ups from off-screen characters; hide them or move their paths.
- Night props must stay readable (blankets, hoses, spray).
