# Cinematic style (sample, waiting for the owner's approval)

Reference the owner chose on 25 Dec 2026: https://www.instagram.com/reel/DhSuc-LNaNg/ (44 s, square, made by its
creator with the Seedance 2.5 video generator). Match the feel only: never reuse its footage, characters, track or voices.

What the reel does
- Art: sculpted, painted-looking figures; orange lamplight against teal moonlight; blurred backgrounds; dark stone temple;
  golden dawn at the end. 17 or more cuts in 44 s: faces, hands, feet, objects, then one wide shot.
- Story: shown, not told. No narrator, only a few short spoken lines. No host, title card, emoji or on-screen labels.
- Captions: small, white, lower case, spoken words only, in the lower third.
- Sound: a slow devotional score centred on D that swells and drops (loudness range about 10 LU), one held melody line,
  echo, quiet effects (steps, breath), calm low voices.

How we make it for free
- `tools/kathaverse/cinematic_art.py`: figures, temple, lamps; `lit()` shades flat SVG parts with two coloured lights.
- `tools/kathaverse/cinematic_sample.py`: shots, camera, flames, captions, original score, edge-tts voices.
- Limit: figures blink, speak and breathe, but do not walk or gesture. That needs an AI video generator (paid).
