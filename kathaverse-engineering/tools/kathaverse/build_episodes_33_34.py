"""Episode JSONs for Episodes 33-34, the first two in the cinematic look (docs/CINEMATIC_STYLE.md). Run from channels/kathaverse.
No Kavi, title card, labels or emoji on screen: few short spoken lines, silence in the big moments.
Shorts: 2 per episode, opening on the strongest spoken line, a question as the hook, a third idea under extra_shorts."""
import json
from pathlib import Path

MUSIC_FILE = "kathaverse-original-lamplight.mp3"
CREDIT = "Music: original score by Kathaverse Studio (made for this channel, free of third-party rights)"
PRABHAT, NEERJA = "en-IN-PrabhatNeural", "en-IN-NeerjaNeural"


def voice(name, rate, pitch):
    return {"engine": "edge-tts", "voice": name, "rate": f"{rate:+d}%", "pitch": f"{pitch:+d}Hz"}


NARRATOR, GOD = voice(NEERJA, -18, -4), voice(PRABHAT, -26, -26)


def ch(cid, x, motion="idle", **kw):
    return {"id": cid, "x": x, "motion": motion, **kw}


def shot(at, on=None, zoom=1.0, **kw):
    return {"at": at, **({"on": on} if on else {}), "zoom": zoom, **kw}


def scene(sid, dur, bg, mood, chars, says=(), narr=None, after=False, shots=None, particles=None, light=None, sounds=()):
    """says: [(speaker, text)]. narr: narration lines, before the dialogue unless after=True."""
    s = {"id": sid, "duration": dur, "background": bg, "mood": mood, "characters": chars}
    if narr:
        s["narration"] = narr
        if after:
            s["narration_after"] = True
    if says:
        s["dialogue"] = [{"speaker": a, "text": t} for a, t in says]
    if shots:
        s["shots"] = shots
    if particles:
        s["particles"] = particles
    if light:
        s["light"] = light
    s["sfx"] = [{"name": n, "at": t} for n, t in sounds]
    return s


def short(sid, parts, hook, title, desc, tags, no, hashtags):
    return {"id": sid, "parts": [{"scene": s, "lines": l} for s, l in parts], "hook": hook, "title": title,
            "description": f"{desc}\n\n▶ Full story: Kathaverse Episode {no} on our channel.\n🎵 {CREDIT}\n\n{hashtags} #Shorts",
            "tags": tags + ["kathaverse", "shorts"]}


def episode(no, slug, topic, angle, moral, voices, scenes, chapters, shorts, extra, title, thumb, question, summary, lesson, place, note, hashtags, tags, sources, reviewer):
    desc = (f"{question}\n\n{summary}\n\n💛 {lesson}\n\n📍 {place}\n\n⏱️ Chapters\n0:00 {chapters[0][1]}\n\n{note}\n\n🎵 {CREDIT}\n\n"
            f"🔔 Subscribe for a new animated story from Kathaverse.\n💬 Which story should we tell next?\n\n{hashtags}")
    return {"id": f"ep{no:02d}-{slug}", "series": "Kathaverse", "episode": no, "look": "cinematic", "format": "long", "aspect": "16:9", "language": "en-IN",
            "status": "draft", "created_at": "2026-12-28", "topic": topic, "angle": angle, "moral": moral, "voice": True,
            "voices": {"narrator": NARRATOR, **voices}, "music_mood": "slow, devotional", "music_file": MUSIC_FILE, "music_credit": CREDIT,
            "characters": sorted({c["id"] for s in scenes for c in s["characters"]}), "scenes": scenes,
            "chapters": [{"scene": s, "title": t} for s, t in chapters], "shorts": shorts, "title": title, "thumbnail_text": thumb["text"], "thumbnail": thumb,
            "description": desc, "tags": ["kathaverse"] + tags, "made_for_kids": False, "contains_synthetic_media": False,
            "sources": [{"claim": c, "url": u} for c, u in sources], "notes_for_reviewer": reviewer, "extra_shorts": extra}


EPS = []

# =====================================================================================  EPISODE 33
S = [
    scene("s01-hungry", 11, "kashi-kitchen", "lamp", [ch("c-annapurna", .34), ch("c-beggar", .68)],
          [("beggar", "Mother. I am hungry.")], ["This is Shiva, the lord of Kailash. And he has come to ask for food."], after=True, particles="dust",
          shots=[shot(0, "c-beggar", 2.2), shot(5.0), shot(9.6, "c-beggar", 1.6)], sounds=(("temple bell", .2),)),
    scene("s02-maya", 17, "kailash-day-snow-peaks", "dawn", [ch("c-shiva", .34), ch("c-parvati", .66)],
          [("shiva", "All of this is maya, Parvati. A dream."), ("parvati", "The mountains?"), ("shiva", "A dream."), ("parvati", "And food?"), ("shiva", "Food, too. Only a dream.")],
          ["One morning, on Mount Kailash."], particles="snow", sounds=(("wind", .3), ("wind", 9))),
    scene("s03-child", 13, "kailash-day-snow-peaks", "dawn", [ch("c-shiva", .34), ch("c-parvati", .66)],
          [("parvati", "Tell that to a hungry child."), ("parvati", "I cook. I feed. I keep the whole world alive. Let us see how the world lives without me.")],
          shots=[shot(0, "c-parvati", 2.0), shot(4.0, "c-shiva", 2.0), shot(5.8, "c-parvati", 1.7), shot(11.4, "c-parvati", 2.4)], particles="snow", sounds=(("wind", 1),)),
    scene("s04-gone", 11, "kailash-night-stars", "moon", [ch("c-shiva", .5)],
          [("shiva", "Parvati?")], ["And she was gone."], shots=[shot(0), shot(3.4, "c-shiva", 2.1), shot(6.6)], particles="snow", sounds=(("chime", .3), ("wind", 3), ("wind", 6.8))),
    scene("s05-dust", 13, "dry-village", "day", [ch("c-woman", .6), ch("c-girl", .4)],
          [("girl", "Amma, is there any rice?"), ("woman", "Not today, my love. Not today.")], ["The fields turned to dust. The rivers grew thin."], particles="dust", sounds=(("wind", .3), ("wind", 5))),
    scene("s06-pots", 9, "dry-village", "moon", [ch("empty-pots", .5)], narr=["House after house. Pot after pot. Empty."],
          shots=[shot(0), shot(2.4, "empty-pots", 1.9, aim=.4)], particles="dust", sounds=(("wind", 2),)),
    scene("s07-sage", 16, "kailash-night-stars", "moon", [ch("c-shiva", .34), ch("c-sage", .68)],
          [("sage", "My Lord, we came to pray. But we are too hungry to stand."), ("shiva", "I told them it was a dream."), ("shiva", "But their hunger is real.")],
          particles="snow", sounds=(("wind", 1), ("chime", 11))),
    scene("s08-news", 13, "dry-village", "moon", [ch("c-man", .34), ch("c-shiva", .68)],
          [("man", "They say one kitchen still has a fire. In Kashi. A mother is feeding everyone."), ("shiva", "A mother.")], particles="dust",
          shots=[shot(0), shot(1.8, "c-man", 1.8), shot(10.6, "c-shiva", 2.2)], sounds=(("wind", .5), ("temple bell", 10.6))),
    scene("s09-walk", 13, "kashi-ghat", "moon", [ch("c-beggar", .5)],
          narr=["So the lord of Kailash walked to Kashi, like any hungry man, with an empty bowl."], shots=[shot(0), shot(3.6, "c-beggar", 1.8), shot(8.6, "c-beggar", 1.5, aim=.42)],
          particles="fireflies", sounds=(("sea waves", .2), ("sea waves", 6))),
    scene("s10-kitchen", 15, "kashi-kitchen", "lamp", [ch("c-annapurna", .5), ch("c-girl", .24), ch("c-man", .8), ch("rice-pots", .5, y=1.02)],
          [("annapurna", "Come. Sit. Eat slowly. There is enough for everyone."), ("girl", "Amma. It is warm.")], particles="dust",
          shots=[shot(0), shot(2.4, "c-annapurna", 1.8), shot(6.6, "rice-pots", 1.7, aim=.3), shot(10.2, "c-girl", 2.0), shot(13)], sounds=(("temple bell", .4), ("chime", 9.8))),
    scene("s11-bowl", 17, "kashi-kitchen", "lamp", [ch("c-annapurna", .34), ch("c-beggar", .68)],
          [("beggar", "Mother. I am hungry."), ("annapurna", "Then hold out your bowl."), ("beggar", "Parvati."), ("annapurna", "Here, they call me Annapurna. The one who is full of food.")], particles="dust",
          sounds=(("temple bell", 5.6),)),
    scene("s12-wrong", 17, "kashi-kitchen", "lamp", [ch("c-annapurna", .34), ch("c-beggar", .68)],
          [("beggar", "I was wrong. Food is not a dream. It is life. And it is you."), ("annapurna", "And whoever feeds the hungry, feeds you, my Lord.")], particles="dust", sounds=(("chime", 9),)),
    scene("s13-filled", 13, "kashi-kitchen", "divine", [ch("bowl-rice", .5, "fade-in", y=.8, glow="#ffe08a")],
          narr=["She filled his bowl.", "And the world began to eat again."], shots=[shot(0, "bowl-rice", 1.5, aim=.4), shot(6.2, "bowl-rice", 2.0, aim=.35)], light="divine", particles="sparkles",
          sounds=(("temple bell", .4), ("sparkle", 3.4), ("temple bell", 7))),
    scene("s14-share", 16, "green-fields", "dawn", [ch("c-girl", .32), ch("c-woman", .52), ch("c-sage", .8)],
          [("girl", "Amma, he looks hungry. Can we give him some?"), ("woman", "First to him. Then to us.")], ["The rain came back. The fields turned green."], particles="petals", sounds=(("birds", .5), ("birds", 9))),
    scene("s15-temple", 22, "annapurna-mandir", "dawn", [],
          narr=["Her temple still stands in Varanasi, a few steps from Kashi Vishwanath. Inside, Shiva stands before her, holding out his bowl.",
                "Every day, the people who come are given a meal. Her golden form is shown for only a few days a year, around Diwali."],
          shots=[shot(0), shot(6, x=.58, y=.42, zoom=1.35), shot(12.5, x=.58, y=.66, zoom=1.36)], particles="petals", sounds=(("temple bell", .4), ("birds", 7), ("temple bell", 13))),
    scene("s16-close", 17, "temple-sanctum", "divine", [ch("c-annapurna", .5, glow="#ffe08a")],
          [("annapurna", "Before you eat, think of someone who has not.")], ["If this story stayed with you, stay with us. Subscribe to Kathaverse."], after=True, light="divine", particles="sparkles",
          shots=[shot(0, "c-annapurna", 1.9), shot(6)], sounds=(("temple bell", .3), ("temple bell", 12))),
]
EPS.append(episode(33, "annapurna-shiva-empty-bowl", "Why Shiva asked Parvati for food: Annapurna of Kashi (Annapurna Devi temple, Varanasi)",
    "Shiva calls the whole world a dream, even food. Parvati, who feeds the world, vanishes to show what life is without her. Fields dry, pots are empty, and Shiva sees that hunger is real. He hears of one kitchen in Kashi, walks there with an empty bowl and finds Parvati as Annapurna. He admits he was wrong and she fills his bowl. Ends at the Annapurna temple in Varanasi.",
    "Food is never small. Don't waste it, and share it with someone who is hungry.",
    {"shiva": GOD, "beggar": GOD, "parvati": voice(NEERJA, -20, -8), "annapurna": voice(NEERJA, -24, -10), "sage": voice(PRABHAT, -26, -10), "man": voice(PRABHAT, -20, -4),
     "woman": voice(NEERJA, -20, -2), "girl": voice(NEERJA, -14, 22)}, S,
    [("s01-hungry", "Mother, I am hungry"), ("s02-maya", "\"Food is only a dream\""), ("s04-gone", "Parvati disappears"), ("s05-dust", "The great hunger"), ("s09-walk", "Shiva walks to Kashi"),
     ("s11-bowl", "Annapurna"), ("s14-share", "First to him, then to us"), ("s15-temple", "Annapurna temple, Varanasi")],
    [short("ep33-short-1-bowl", [("s11-bowl", [0, 3]), ("s12-wrong", [0, 1])], "Why did Lord Shiva beg for food?", "Shiva came to her door with an empty bowl. She was Parvati",
           "Shiva once said that food is only a dream. Then he stood at a kitchen door in Kashi with an empty bowl.", ["annapurna story", "shiva and parvati story", "annapurna devi", "why shiva begged for food", "kashi", "varanasi"], 33,
           "#Kathaverse #Annapurna #Shiva #Parvati #Kashi"),
     short("ep33-short-2-gone", [("s03-child", [0, 1]), ("s04-gone", [0, 1]), ("s05-dust", [0, 2])], "What if all the food disappeared?", "The day Parvati left, the whole world went hungry",
           "Shiva said food was only a dream. So Parvati let the world try to live without her.", ["parvati story", "annapurna story", "shiva parvati", "shiva stories", "indian mythology"], 33,
           "#Kathaverse #Parvati #Shiva #Annapurna")],
    [{"id": "ep33-short-3-share", "idea": "Who should eat first?", "parts": [{"scene": "s14-share", "lines": [1, 2]}]}],
    "Why Did Lord Shiva Beg for Food? | The Story of Annapurna | Kathaverse Episode 33",
    {"background": "kashi-kitchen", "mood": "lamp", "text": "SHIVA WAS HUNGRY?",
     "characters": [{"id": "c-annapurna", "x": .22, "height": 1.8, "bottom": 2.03, "mouth": "closed"}, {"id": "c-beggar", "x": .78, "height": 1.8, "bottom": 2.03, "mouth": "closed"}, {"id": "bowl-empty", "x": .5, "height": .32, "bottom": .97}]},
    "Why did Shiva, the lord of Kailash, stand at a kitchen door with an empty bowl?",
    "One day Shiva told Parvati that everything in the world is a dream, even food. So Parvati, who feeds the world, went away. Fields dried up and pots stood empty. Then Shiva heard of one kitchen in Kashi where a mother was still feeding everyone, and he walked there to ask for a meal.",
    "Food is never small. Don't waste it, and share it with someone who is hungry.",
    "Annapurna Devi temple, near Kashi Vishwanath, Varanasi, Uttar Pradesh. Built in the 1720s by Peshwa Baji Rao I. The golden idol is shown only for a few days around Dhanteras and Annakut; check the dates with the temple.",
    "This is a gentle retelling of the traditional story of Goddess Annapurna. Versions differ, and the spoken lines are ours.",
    "#Kathaverse #Annapurna #Shiva #Parvati #Kashi #Varanasi #IndianMythology #AnimatedStory",
    ["annapurna story", "annapurna devi", "why shiva begged for food", "shiva parvati story", "annapurna temple varanasi", "kashi", "varanasi", "maya", "indian mythology stories", "animated mythology"],
    [("Shiva calls the world and food an illusion; Parvati vanishes; famine; the only kitchen left is hers in Kashi; Shiva begs for food and she gives it as Annapurna", "https://en.wikipedia.org/wiki/Annapurna_(goddess)"),
     ("Temple close to Kashi Vishwanath, built 1729 by Peshwa Baji Rao I; Shiva is shown standing and begging for food beside the goddess", "https://en.wikipedia.org/wiki/Annapurna_Devi_Mandir"),
     ("Built 1725 by Peshwa Baji Rao I; free meals (annadanam) every day; Dhanteras and Annakut", "https://www.incredibleindia.gov.in/en/uttar-pradesh/varanasi/maa-annapurna-temple"),
     ("Golden Annapurna shown from Dhanteras to Annakut (five days in 2026)", "https://hindutone.com/festivals/diwali-2026/diwali-2026-varanasi-lakshmi-puja-annapurna-darshan-ganga-aarti/")],
    ["Sources give 1725 or 1729 for the temple, so the description says 'the 1720s' and the video gives no year.",
     "The girl, her mother, the sage and the villager are ours, added to show what hunger means. The story's lines are our wording, not quotes from scripture.",
     "First episode in the cinematic look the owner chose on 25 Dec 2026 (free version)."]))

# =====================================================================================  EPISODE 34
VISHNU = voice(PRABHAT, -26, -24)
S = [
    scene("s01-open", 13, "workshop-door", "lamp", [ch("c-king", .3), ch("c-queen", .7)],
          [("queen", "Open the door."), ("king", "I gave him my word.")], ["What they found behind it, the world still bows to."], after=True, particles="dust",
          shots=[shot(0, "c-queen", 2.2), shot(3.2, "c-king", 2.0), shot(6.7)], sounds=(("thump", .2), ("wind", 5))),
    scene("s02-dream", 17, "hastinapura-court", "moon", [ch("c-king", .28), ch("c-vishnu", .68, "fade-in", start=7.8, glow="#a8d8ff")],
          [("vishnu", "Go to the sea, Indradyumna. I will come to you as wood.")], ["King Indradyumna had one wish: to see the Lord with his own eyes. One night, he had a dream."],
          shots=[shot(0), shot(2.6, "c-king", 1.9), shot(7.6), shot(10.4, "c-vishnu", 1.9)], particles="sparkles", sounds=(("wind", .3), ("chime", 7.4))),
    scene("s03-log", 14, "rameswaram-shore", "dawn", [ch("daru-log", .6, y=.86), ch("c-king", .24)],
          [("king", "My Lord. You came.")], ["At dawn, it was there. A great log, shining in the waves."], shots=[shot(0), shot(3.4, "daru-log", 1.7, aim=.5), shot(8, "c-king", 2.1)], particles="sparkles",
          sounds=(("sea waves", .1), ("sea waves", 6), ("temple bell", 7.8))),
    scene("s04-chisels", 13, "workshop-inside", "day", [ch("daru-log", .56), ch("c-king", .2)],
          [("king", "Then who can carve it?")], ["The best carvers in the land tried. Every chisel broke."], shots=[shot(0), shot(3.2, "daru-log", 1.8, aim=.5), shot(6.4, "c-king", 2.0)], particles="dust",
          sounds=(("chisel", .8), ("chisel", 1.8), ("chisel", 2.8), ("snap", 3.6))),
    scene("s05-carpenter", 24, "hastinapura-court", "lamp", [ch("c-king", .3), ch("c-carpenter", .7)],
          [("carpenter", "I can."), ("king", "You? Grandfather, your hands are shaking."), ("carpenter", "Give me twenty-one days. And a closed door."),
           ("carpenter", "Nobody may open it. Not even you, my king."), ("king", "You have my word.")], particles="dust", sounds=(("thump", .1), ("temple bell", 16))),
    scene("s06-working", 12, "workshop-door", "moon", [ch("c-king", .24)],
          narr=["The door closed. And day and night, they heard him working."], shots=[shot(0), shot(5.4, "c-king", 1.8), shot(9)], particles="fireflies",
          sounds=(("thump", .2), ("chisel", 3), ("chisel", 3.7), ("chisel", 4.4), ("chisel", 6), ("chisel", 6.7), ("chisel", 7.4), ("chisel", 9), ("chisel", 9.7), ("chisel", 10.4))),
    scene("s07-silence", 22, "workshop-door", "lamp", [ch("c-king", .3), ch("c-queen", .7)],
          [("queen", "He is old. He has had no food, no water. What if he is dying in there?"), ("king", "I gave him my word.")], ["Then, after two weeks, the sound stopped."], particles="dust",
          shots=[shot(0), shot(5.4, "c-queen", 1.9), shot(15.0, "c-king", 2.1), shot(18.6)], sounds=(("chisel", .1), ("chisel", .8), ("wind", 4))),
    scene("s08-opened", 14, "workshop-door", "lamp", [ch("c-king", .3), ch("c-queen", .7)],
          [("queen", "Open the door."), ("king", "Forgive me, old man.")], particles="dust", shots=[shot(0, "c-queen", 2.3), shot(3.2, "c-king", 2.1), shot(6.8), shot(9.6, x=.5, y=.58, zoom=1.36)],
          sounds=(("wind", 2), ("thump", 7.2), ("thump", 9.6), ("drum roll", 10.6))),
    scene("s09-found", 18, "workshop-inside", "dawn", [ch("puri-trio-wood", .5)],
          narr=["There was no carpenter.", "Only three figures of wood. No hands. No feet. Only great, round eyes."],
          shots=[shot(0, x=.5, y=.2, zoom=1.3), shot(3.0), shot(6.4, "puri-trio-wood", 1.4, aim=.45), shot(10.6, x=.77, y=.45, zoom=2.0), shot(14.4, x=.23, y=.45, zoom=2.0)], particles="dust",
          sounds=(("wind", .2), ("temple bell", 3), ("chime", 10.6))),
    scene("s10-sorry", 11, "workshop-inside", "moon", [ch("c-king", .5)],
          [("king", "What have I done? I could not wait.")], shots=[shot(0), shot(1.4, "c-king", 2.1), shot(7)], particles="dust", sounds=(("wind", 1), ("wind", 6))),
    scene("s11-voice", 26, "workshop-inside", "divine", [ch("puri-trio-wood", .56, glow="#ffe08a"), ch("c-king", .10)],
          [("vishnu", "Do not cry, Indradyumna. This is how I want to stay."), ("vishnu", "I need no hands to hold you. I need no feet to come to you."), ("vishnu", "And with these eyes, I will never stop watching over you.")],
          light="divine", particles="sparkles", shots=[shot(0), shot(2.4, x=.83, y=.45, zoom=1.7), shot(8.5, "c-king", 2.0), shot(12.4), shot(17.0, x=.83, y=.42, zoom=2.4), shot(22.6)],
          sounds=(("temple bell", .2), ("sparkle", 2), ("temple bell", 15.5))),
    scene("s12-vishwakarma", 11, "cosmic-sky", "divine", [ch("c-carpenter", .5, glow="#ffe08a")],
          narr=["And the old carpenter? They say he was Vishwakarma, the builder of the gods."], shots=[shot(0, "c-carpenter", 2.1), shot(5.4)], light="divine", particles="sparkles", sounds=(("chime", 3), ("sparkle", 5.4))),
    scene("s13-names", 18, "temple-sanctum", "lamp", [ch("puri-trio", .5)],
          narr=["Jagannath, the Lord of the Universe.", "His brother, Balabhadra.", "And between them, their sister, Subhadra."],
          shots=[shot(0, x=.77, y=.45, zoom=2.0), shot(5.0, x=.23, y=.45, zoom=2.0), shot(8.6, x=.5, y=.52, zoom=2.1), shot(12.8)], particles="dust", sounds=(("temple bell", .3), ("temple bell", 5.4), ("temple bell", 8.6), ("temple bell", 12.8))),
    scene("s14-puri", 20, "puri-temple", "dawn", [],
          narr=["They still live in Puri, by the sea, in Odisha.", "They are carved from the wood of a neem tree. When the right year comes, they are carved again. And still, they are left unfinished."],
          shots=[shot(0), shot(5, x=.61, y=.3, zoom=1.36), shot(12)], particles="petals", sounds=(("sea waves", .1), ("temple bell", 5), ("birds", 9))),
    scene("s15-rath", 14, "puri-rath", "day", [],
          narr=["And once a year, they ride out on three great chariots, so that everyone can see them."], shots=[shot(0), shot(4.4, x=.78, y=.52, zoom=1.36), shot(8.8)], particles="petals", sounds=(("drum roll", .3), ("drum roll", 2.4), ("temple bell", 4.4), ("drum roll", 9))),
    scene("s16-close", 21, "temple-sanctum", "divine", [ch("jagannath", .5, glow="#ffe08a")],
          narr=["Maybe that is why he is loved so much. He shows us that something unfinished can still be whole.", "If this story stayed with you, stay with us. Subscribe to Kathaverse."],
          shots=[shot(0, "jagannath", 2.0, aim=.4), shot(5), shot(11, "jagannath", 1.6, aim=.42)], light="divine", particles="sparkles", sounds=(("temple bell", .3), ("temple bell", 11), ("chime", 18))),
]
EPS.append(episode(34, "jagannath-closed-door", "Why Lord Jagannath has no hands: the closed door and the unfinished idols (Jagannath temple, Puri)",
    "King Indradyumna dreams that the Lord will come to him as wood. A log floats in at Puri, but every chisel breaks on it until an old carpenter offers to carve it in twenty-one days behind a closed door nobody may open. After two weeks the sound stops. The queen fears he is dying and the king opens the door. The carpenter is gone; three figures stand there without hands or feet. The Lord tells him this is how he wants to stay. Ends at Puri with the temple and the Rath Yatra.",
    "Be patient and keep your word. And something unfinished can still be whole.",
    {"king": voice(PRABHAT, -22, -6), "queen": voice(NEERJA, -20, -8), "vishnu": VISHNU, "carpenter": voice(PRABHAT, -28, -14)}, S,
    [("s01-open", "\"Open the door\""), ("s02-dream", "The king's dream"), ("s03-log", "A log from the sea"), ("s05-carpenter", "The old carpenter"), ("s07-silence", "The sound stops"),
     ("s09-found", "No hands, no feet"), ("s11-voice", "\"This is how I want to stay\""), ("s14-puri", "Puri, by the sea")],
    [short("ep34-short-1-no-hands", [("s08-opened", [0, 1]), ("s09-found", [0, 1]), ("s11-voice", [0, 1])], "Why does Lord Jagannath have no hands?", "He opened the door too soon. That is why Jagannath has no hands",
           "The king promised not to open the door for twenty-one days. Then the sound behind it stopped.", ["jagannath story", "why jagannath has no hands", "jagannath puri", "lord jagannath", "puri temple", "krishna stories"], 34,
           "#Kathaverse #Jagannath #Puri #JaiJagannath"),
     short("ep34-short-2-carpenter", [("s05-carpenter", [2, 4]), ("s06-working", [0, 0]), ("s12-vishwakarma", [0, 0])], "Who was the old carpenter?", "Nobody knew who this old carpenter really was",
           "Every chisel broke on the sacred log. Then an old man with shaking hands said: give me twenty-one days, and a closed door.", ["vishwakarma story", "jagannath story", "indradyumna", "jagannath puri", "indian mythology"], 34,
           "#Kathaverse #Vishwakarma #Jagannath #Puri")],
    [{"id": "ep34-short-3-eyes", "idea": "Why are Jagannath's eyes so big?", "parts": [{"scene": "s11-voice", "lines": [2, 2]}, {"scene": "s13-names", "lines": [0, 0]}]}],
    "Why Does Lord Jagannath Have No Hands? | The Closed Door of Puri | Kathaverse Episode 34",
    {"background": "temple-sanctum", "mood": "lamp", "text": "WHY NO HANDS?", "characters": [{"id": "jagannath", "x": .5, "height": 1.12, "bottom": 1.32}]},
    "Why does Lord Jagannath have no hands, and such great round eyes?",
    "A king dreams that the Lord will come to him as wood. A log floats in from the sea, and an old carpenter agrees to carve it, on one condition: twenty-one days, and nobody may open the door. Then, one day, the sound of his chisel stops.",
    "Be patient, and keep your word. And something unfinished can still be whole.",
    "Shree Jagannath temple, Puri, Odisha. The deities are carved from neem wood and renewed in the ritual called Nabakalebara. The Rath Yatra takes place every year in June or July.",
    "This is a gentle retelling of the traditional story of King Indradyumna. Versions differ on the number of days and on who asked to open the door, and the spoken lines are ours. The deities are drawn simply and with respect.",
    "#Kathaverse #Jagannath #Puri #JaiJagannath #RathYatra #Odisha #IndianMythology #AnimatedStory",
    ["jagannath story", "why jagannath has no hands", "lord jagannath", "jagannath temple puri", "indradyumna", "vishwakarma", "rath yatra", "nabakalebara", "indian mythology stories", "animated mythology"],
    [("Vishnu tells Indradyumna to find a floating log; a carpenter who must not be disturbed; after two weeks the queen is anxious and asks the king to open the door; deities without hands; divine voice says to install them; Nabakalebara", "https://en.wikipedia.org/wiki/Jagannath_Temple,_Puri"),
     ("Vishwakarma as an old carpenter, twenty-one days, dream and log, Queen Gundicha", "https://www.srimandir.com/articles/vrat-prav-tyohar/story-of-origin-of-jagannath-temple?lang=en"),
     ("The carvers' tools broke on the log; an old carpenter; twenty-one days; the hammering stopped on the 14th day", "https://avanti.org.uk/kapsharrow/wp-content/uploads/sites/8/2020/06/Jagannath-story.pdf"),
     ("Two weeks, Gundicha's worry, unfinished limbs, the voice telling the king not to regret it", "https://zeenews.india.com/culture/rath-yatra-2021-reason-behind-lord-jagannaths-unfinished-hands-at-puri-temple-2376535.html"),
     ("Neem wood, large round eyes, unfinished limbs, Nabakalebara", "https://www.outlookindia.com/brand-studio/jagannath-temple-traditions-what-makes-them-different-from-other-temples")],
    ["Versions differ: 14, 15 or 21 days, and the king or the queen opens the door. We use twenty-one days, with the sound stopping after two weeks.",
     "The Lord's lines are our wording. 'No hands to hold you, no feet to come to you' echoes the Shvetashvatara Upanishad (3.19); it is not presented as a quote.",
     "The three deities are new drawings, simplified from the well-known forms; please look at them closely before approving."]))

if __name__ == "__main__":
    m = json.loads(Path("manifest.json").read_text())
    for c, h, k in [("empty-pots", .36, "object"), ("rice-pots", .30, "object"), ("bowl-empty", .30, "prop"), ("bowl-rice", .46, "prop"), ("daru-log", .24, "object"),
                    ("puri-trio", .84, "object"), ("puri-trio-wood", .84, "object"), ("jagannath", .86, "object")]:
        m["characters"][c] = {"svg": f"characters/{c}.svg", "height": h, "kind": k}
    for b, g in {"dry-village": .95, "kashi-ghat": .95, "kashi-kitchen": .97, "annapurna-mandir": .95, "green-fields": .96, "workshop-door": .97, "workshop-inside": .96, "puri-temple": .95, "puri-rath": .95}.items():
        m["backgrounds"][b] = {"svg": f"backgrounds/{b}.svg", "ground": g}
    Path("manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
    for ep in EPS:
        Path("episodes", f"{ep['id']}.json").write_text(json.dumps(ep, indent=2, ensure_ascii=False) + "\n")
        print("wrote", ep["id"])
