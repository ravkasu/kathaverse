# Cinematic style (approved by the owner, 25 Dec 2026: the free version)

Reference the owner chose on 25 Dec 2026: https://www.instagram.com/reel/DhSuc-LNaNg/ (44 s, square, made by its
creator with the Seedance 2.5 video generator). Match the feel only: never reuse its footage, characters, track or voices.

What the reel does
- Art: sculpted, painted-looking figures; orange lamplight against teal moonlight; blurred backgrounds; dark stone temple;
  golden dawn at the end. 17 or more cuts in 44 s: faces, hands, feet, objects, then one wide shot.
- Story: shown, not told. No narrator, only a few short spoken lines. No host, title card, emoji or on-screen labels.
- Captions: small, white, lower case, spoken words only, in the lower third.
- Sound: a slow devotional score centred on D that swells and drops (loudness range about 10 LU), one held melody line,
  echo, quiet effects (steps, breath), calm low voices.

How to make an episode in it
- Put `"look": "cinematic"` at the top of the episode JSON and `"music_file": "kathaverse-original-lamplight.mp3"`.
  The renderer does the lighting, soft backgrounds, cuts, bloom, quiet captions and voice echo, for the long video,
  the Shorts and the thumbnail. A small working example: `docs/cinematic-example.json`.
- Each scene: `"mood"` = lamp, moon, dawn, day or divine. Go from lamp or moon to dawn or divine as the story turns.
- Cuts are automatic (wide, then whoever speaks). To direct them: `"shots": [{"at": 0, "zoom": 1}, {"at": 3, "on": "c-shiva", "zoom": 2.1}]`.
- Main characters: the grown-up `c-` figures (c-shiva, c-parvati, c-annapurna, c-vishnu, c-king, c-queen, c-priest, c-sage,
  c-man, c-woman, c-boy, c-girl, c-beggar, c-carpenter). Add new ones as one entry in `tools/kathaverse/cinematic_cast.py`.
  `c-shiva` speaks as speaker `shiva`. Animals, props and backgrounds from the old art are relit automatically.
- Writing: no Kavi, title card, portal, on_screen_text or emoji. Few, short spoken lines; narration only where the story
  would be unclear, one short sentence at a time. Leave 2 to 3 s of silence in the big moments (use a longer `duration`).
- Voices: slow and low. Narrator en-IN-NeerjaNeural rate -18% pitch -4Hz; men en-IN-PrabhatNeural -22% / -6Hz;
  gods en-IN-PrabhatNeural -26% / -26Hz; women en-IN-NeerjaNeural -20% / -8Hz.
- Shorts: open on the strongest spoken line or image (no hook text is drawn), 25 to 40 s.
- Full examples: Ep 33 and 34 (`tools/kathaverse/build_episodes_33_34.py`, `make_art_33_34.py`). Set shot times from the real voice
  timings, not by guess. Shots of a background or building: keep zoom at 1.36 or less, because above 1.45 the background goes soft.
- A shape group with more than 40 children is lit as one object (used for heaps of rice).
- Speed: about 0.11 s of work per frame plus sprite set-up; check with `--preview --scenes s01,s02` first.
- Animals: `c-nandini` (speaks), `c-nandini-tied`, `c-calf`. Set `focus_dx` in the manifest when a figure's face is not in the middle.
- Sounds: `veena` (one string), `veena phrase`, `water drop`. `"music_fade_in": 45` lets the score rise slowly from silence.
- Never let a cut crop a deity's head. For props at their feet, zoom in close (2.6 or more) so the frame holds only the feet and the props.
- The voice service sometimes drops male lines at random; retry the same line every few seconds, finished lines are cached.

Limit: figures blink, speak and breathe, but do not walk or gesture. That needs an AI video generator (paid).
The first sample is `tools/kathaverse/cinematic_sample.py` with `cinematic_art.py`.
