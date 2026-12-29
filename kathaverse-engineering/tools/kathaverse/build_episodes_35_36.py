"""Episode JSONs for Episodes 35-36 in the cinematic look (docs/CINEMATIC_STYLE.md). Run from channels/kathaverse.
Ep 35: the world is silent until Saraswati plays one note, so there is no sound effect at all before s05.
Ep 36: a king, a cow and a very long anger. Nobody is hurt on screen."""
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


def episode(no, slug, topic, angle, moral, voices, scenes, chapters, shorts, extra, title, thumb, question, summary, lesson, place, note, hashtags, tags, sources, reviewer, **more):
    desc = (f"{question}\n\n{summary}\n\n💛 {lesson}\n\n📍 {place}\n\n⏱️ Chapters\n0:00 {chapters[0][1]}\n\n{note}\n\n🎵 {CREDIT}\n\n"
            f"🔔 Subscribe for a new animated story from Kathaverse.\n💬 Which story should we tell next?\n\n{hashtags}")
    return {"id": f"ep{no:02d}-{slug}", "series": "Kathaverse", "episode": no, "look": "cinematic", "format": "long", "aspect": "16:9", "language": "en-IN",
            "status": "draft", "created_at": "2026-12-29", "topic": topic, "angle": angle, "moral": moral, "voice": True,
            "voices": {"narrator": NARRATOR, **voices}, "music_mood": "slow, devotional", "music_file": MUSIC_FILE, "music_credit": CREDIT,
            "characters": sorted({c["id"] for s in scenes for c in s["characters"]}), "scenes": scenes,
            "chapters": [{"scene": s, "title": t} for s, t in chapters], "shorts": shorts, "title": title, "thumbnail_text": thumb["text"], "thumbnail": thumb,
            "description": desc, "tags": ["kathaverse"] + tags, "made_for_kids": False, "contains_synthetic_media": False,
            "sources": [{"claim": c, "url": u} for c, u in sources], "notes_for_reviewer": reviewer, "extra_shorts": extra, **more}


EPS = []

# =====================================================================================  EPISODE 35
S = [
    scene("s01-empty", 16, "first-valley", "dawn", [ch("c-brahma", .5)],
          [("brahma", "I made the mountains. I made the river. I made the birds."), ("brahma", "So why does it feel so empty?")], shots=[shot(0, "c-brahma", 1.9), shot(6.2), shot(9.5, "c-brahma", 2.2), shot(13.9)]),
    scene("s02-silent", 16.5, "first-valley", "dawn", [],
          narr=["Because nobody had ever heard a sound.", "The water fell, and it was silent. The birds opened their beaks, and nothing came out."],
          shots=[shot(0, x=.5, y=.45, zoom=1.0), shot(5.1, x=.5, y=.5, zoom=1.36), shot(9.4, x=.36, y=.2, zoom=1.36), shot(14)]),
    scene("s03-lost", 19, "deep-forest", "moon", [ch("c-woman", .3), ch("c-girl", .74)],
          narr=["One evening, a little girl was lost among the trees.", "Her mother opened her mouth to call her.", "But there was no word for it. Not even a name."],
          shots=[shot(0, "c-girl", 1.9), shot(6.2, "c-woman", 2.0), shot(10.7, "c-woman", 2.4), shot(15.5)], particles="fireflies"),
    scene("s04-reach", 10.5, "first-valley", "moon", [ch("c-brahma", .5)],
          [("brahma", "They can see each other. But they cannot reach each other.")], shots=[shot(0), shot(2, "c-brahma", 2.1), shot(7.9)], particles="fireflies"),
    scene("s05-water", 14, "cosmic-sky", "moon", [ch("c-brahma", .32, eyes="closed"), ch("water-drop", .43, "fade-in", y=.76, start=6.0, glow="#a8e8ff")],
          narr=["Brahma closed his eyes. And from his water pot, he let one drop fall."], shots=[shot(0, "c-brahma", 1.7, aim=.31), shot(5.6), shot(9, "water-drop", 3.2)], particles="sparkles", sounds=(("water drop", 9.1),)),
    scene("s06-light", 14, "cosmic-sky", "divine", [ch("c-saraswati", .5, "fade-in", start=.6, glow="#fff2c0")],
          narr=["Where it fell, there was light.", "And in the light, she stood. All in white, with a veena in her arms."],
          shots=[shot(0), shot(4.5, "c-saraswati", 1.35, aim=.38), shot(9.2, "c-saraswati", 2.2)], light="divine", particles="sparkles", sounds=(("water drop", .3),)),
    scene("s07-ask", 15, "cosmic-sky", "divine", [ch("c-brahma", .27), ch("c-saraswati", .72, glow="#fff2c0")],
          [("brahma", "Devi. Who are you?"), ("saraswati", "I am what is missing."), ("brahma", "Then play. Let them hear.")], light="divine", particles="sparkles"),
    scene("s08-note", 14, "cosmic-sky", "divine", [ch("c-saraswati", .5, glow="#fff2c0")],
          narr=["Saraswati touched one string."], shots=[shot(0, "c-saraswati", 2.0), shot(3.6, "c-saraswati", 1.7, aim=.33), shot(8)], light="divine", particles="sparkles", sounds=(("veena", 4.2), ("veena phrase", 8.0))),
    scene("s09-awake", 19, "first-valley", "dawn", [],
          narr=["And the river began to sing.", "The wind learned to whisper.", "And every bird woke up at once."],
          shots=[shot(0, x=.5, y=.5, zoom=1.36), shot(4), shot(7.5, x=.36, y=.2, zoom=1.36), shot(13)], particles="petals", sounds=(("sea waves", 0.2), ("sea waves", 4.6), ("wind", 4.2), ("sea waves", 9.4), ("birds", 8), ("birds", 10.2), ("birds", 12.4), ("sea waves", 14), ("birds", 15))),
    scene("s10-first-word", 17.5, "deep-forest", "dawn", [ch("c-woman", .34), ch("c-girl", .64)],
          [("girl", "Amma!"), ("woman", "I hear you. I hear you, my love.")], ["And in the forest, somebody said the very first word."],
          shots=[shot(0), shot(6.1, "c-girl", 2.2), shot(8.4, "c-woman", 2.2), shot(14)], particles="petals", sounds=(("wind", 0.2), ("chime", 6.3), ("birds", 13), ("birds", 15))),
    scene("s11-forget", 22, "ashram-yajna", "dawn", [ch("c-boy", .2), ch("c-saraswati", .55, glow="#fff2c0"), ch("c-girl", .86)],
          [("boy", "Devi, what if I forget the words?"), ("saraswati", "Then write them down. Put them in a book, and they will wait for you."), ("girl", "And what if I get it wrong?"), ("saraswati", "Then you have begun.")],
          particles="petals", sounds=(("birds", 0.4), ("veena", 19))),
    scene("s12-books", 16.5, "puja-room", "lamp", [ch("c-saraswati", .5, y=.9), ch("books-flowers", .5, y=1.0)],
          narr=["That is why, on Vasant Panchami, children lay their books at her feet.", "Not to put them away. To say thank you."],
          shots=[shot(0), shot(4, "books-flowers", 2.6, aim=.55), shot(7.7, "c-saraswati", 2.0), shot(13.2)], particles="petals", sounds=(("temple bell", 0.3), ("temple bell", 7.6))),
    scene("s13-basar", 19, "basar-temple", "dawn", [],
          narr=["In Basar, in Telangana, her temple stands beside the river Godavari.", "They say the sage Vyasa first made her here, out of three handfuls of river sand."],
          shots=[shot(0), shot(7.9, x=.5, y=.4, zoom=1.36), shot(12, x=.42, y=.75, zoom=1.36), shot(15.6)], particles="petals", sounds=(("temple bell", 0.4), ("sea waves", 4), ("birds", 9), ("sea waves", 12))),
    scene("s14-letter", 19, "temple-sanctum", "lamp", [ch("c-priest", .3), ch("c-girl", .7)],
          [("priest", "Slowly. There is no hurry."), ("girl", "Amma, look! I wrote it!")], ["Families still bring their little ones here, to write their very first letter."],
          particles="dust", sounds=(("temple bell", 0.3), ("chime", 13))),
    scene("s15-rice", 6.5, "temple-sanctum", "lamp", [ch("rice-letter", .5, y=.52)], shots=[shot(0, "rice-letter", 1.5)], particles="sparkles", sounds=(("veena", .5), ("sparkle", 1.4))),
    scene("s16-close", 19, "cosmic-sky", "divine", [ch("c-saraswati", .5, glow="#fff2c0")],
          [("saraswati", "You have a voice now. Say something kind with it.")], ["If this story stayed with you, stay with us. Subscribe to Kathaverse."], after=True, light="divine", particles="sparkles",
          shots=[shot(0, "c-saraswati", 2.0), shot(7.2)], sounds=(("veena", 0.2), ("veena phrase", 14.6))),
]
EPS.append(episode(35, "saraswati-first-sound", "How Saraswati gave the world its first sound, and why books are placed at her feet (Gnana Saraswati temple, Basar)",
    "Brahma's new world is beautiful and completely silent. A mother cannot call her lost child, because there are no words. Brahma lets one drop of water fall, and Saraswati appears with her veena. She touches one string, and the river, the wind, the birds and people all find their voices. The first word is 'Amma'. She tells the children to put their words in books, which is why books are laid at her feet on Vasant Panchami. Ends at Basar, where children write their first letter.",
    "Learning starts with one try. And use your voice to say something kind.",
    {"brahma": voice(PRABHAT, -26, -18), "saraswati": voice(NEERJA, -24, -8), "woman": voice(NEERJA, -20, -2), "girl": voice(NEERJA, -14, 22), "boy": voice(NEERJA, -14, 14), "priest": voice(PRABHAT, -24, -6)}, S,
    [("s01-empty", "\"Why does it feel so empty?\""), ("s03-lost", "The mother who could not call"), ("s05-water", "One drop of water"), ("s08-note", "The first note"), ("s10-first-word", "The first word"),
     ("s11-forget", "\"What if I forget?\""), ("s12-books", "Books at her feet"), ("s13-basar", "Basar, by the Godavari")],
    [short("ep35-short-1-first-word", [("s03-lost", [0, 2]), ("s08-note", [0, 0]), ("s10-first-word", [0, 2])], "What was the first word ever spoken?", "A mother lost her child, and there were no words to call her",
           "The world was once completely silent. Then Saraswati touched one string.", ["saraswati story", "saraswati devi", "first word", "vasant panchami", "indian mythology", "brahma"], 35,
           "#Kathaverse #Saraswati #VasantPanchami #Amma"),
     short("ep35-short-2-books", [("s11-forget", [0, 3]), ("s12-books", [0, 1])], "Why do we keep books in front of Saraswati?", "What if I forget the words? Saraswati's answer",
           "A child asks Saraswati what to do when the words are forgotten. That is why books are laid at her feet.", ["saraswati puja", "why books are kept before saraswati", "vasant panchami", "saraswati story", "students"], 35,
           "#Kathaverse #Saraswati #SaraswatiPuja #VasantPanchami #Students")],
    [{"id": "ep35-short-3-basar", "idea": "Where do children write their very first letter?", "parts": [{"scene": "s13-basar", "lines": [1, 1]}, {"scene": "s14-letter", "lines": [0, 2]}]}],
    "Why Do We Keep Books in Front of Saraswati? | The First Sound in the World | Kathaverse Episode 35",
    {"background": "cosmic-sky", "mood": "divine", "text": "THE FIRST SOUND", "characters": [{"id": "c-saraswati", "x": .5, "height": 1.5, "bottom": 1.72, "mouth": "closed"}]},
    "Why do we keep our books in front of Goddess Saraswati?",
    "Brahma made mountains, rivers and birds, but the whole world was silent. A mother could not even call her lost child. Then one drop of water fell, a goddess in white stood in the light, and she touched one string of her veena.",
    "Learning starts with one try. And you have a voice, so say something kind with it.",
    "Gnana Saraswati temple, Basar (Basara), Nirmal district, Telangana, on the bank of the Godavari. Children are brought here for Aksharabhyasam, the ceremony of writing the first letter. Vasant Panchami, one of its busiest days, falls on 11 February in 2027.",
    "This is a gentle retelling of a traditional story told on Vasant Panchami. Versions differ, and the mother, the children and the spoken lines are ours. The temple is drawn simply, not exactly.",
    "#Kathaverse #Saraswati #VasantPanchami #SaraswatiPuja #Basar #IndianMythology #AnimatedStory",
    ["saraswati story", "why books are kept before saraswati", "vasant panchami story", "saraswati puja", "goddess saraswati", "basar temple", "aksharabhyasam", "brahma", "veena", "indian mythology stories", "animated mythology"],
    [("Brahma finds the world silent, sprinkles water from his pot, the goddess appears with a veena and brings sound; books and pens are placed before her on Vasant Panchami", "https://nakshtratak.com/en/vrat/vasant-panchami"),
     ("Living beings had no speech until Saraswati, who appeared from Brahma's sprinkled water, gave them voice", "https://obnews.co/Index/newsDetail/id/13548458.html"),
     ("Vasant Panchami is on 11 February 2027; students place notebooks and pens at Saraswati's feet", "https://www.prokerala.com/festivals/basant-panchami.html?year=2027"),
     ("Vyasa shaped the goddess from three handfuls of sand; temple on the Godavari; Akshara Abhyasam", "https://ecoheritage.cpreec.org/basar/"),
     ("Basar as a place for children's Akshara Abhyasam; Vyasa and the river sand", "https://telanganatourism.gov.in/blog/21-02-2019-basara.html")],
    ["The silent-world story is a popular festival tale; older texts tell Saraswati's origin in other ways, so the description calls it a traditional story and says versions differ.",
     "The lost child, 'Amma' as the first word, and the children's questions are ours. Saraswati's lines are our wording, not scripture.",
     "The first sound effect in the film is the falling drop in s05, on purpose; the score fades in slowly over the first minute.",
     "Saraswati and Brahma are new drawings (four arms, veena, book, beads; three of Brahma's four faces are seen)."], music_fade_in=45))

# =====================================================================================  EPISODE 36
ASH = "vasishtha-ashram"
S = [
    scene("s01-open", 14, ASH, "lamp", [ch("c-king", .3), ch("c-vasishtha", .7)],
          [("king", "Give me the cow. Or I will take her."), ("vasishtha", "She is not mine to give.")], ["This king had never lost anything. Until today."], after=True, particles="dust", sounds=(("thump", .2), ("wind", 5))),
    scene("s02-hungry", 23, ASH, "day", [ch("c-king", .3), ch("c-soldier", .1), ch("c-vasishtha", .72)],
          [("king", "Water, for my men. If you can spare it."), ("vasishtha", "Sit down. All of you. First, you will eat.")], ["That morning, King Kaushika had come out of the forest with a tired, hungry army."],
          particles="dust", sounds=(("birds", .4), ("birds", 7))),
    scene("s03-feast", 19.2, ASH, "dawn", [ch("c-nandini", .42), ch("c-calf", .74), ch("rice-pots", .5, y=1.02)],
          narr=["Her name was Nandini. Whatever was asked of her with love, she gave.", "Rice. Fruit. Sweet milk. Enough for every single man."],
          shots=[shot(0, "c-nandini", 1.9), shot(5), shot(8.6, "rice-pots", 1.7, aim=.3), shot(14.8, "c-calf", 1.9)], light="divine", particles="sparkles", sounds=(("temple bell", 0.3), ("sparkle", 5), ("chime", 8.7))),
    scene("s04-offer", 23.4, ASH, "lamp", [ch("c-king", .28), ch("c-vasishtha", .72)],
          [("king", "A cow like this belongs in a palace. I will give you ten thousand cows for her."), ("vasishtha", "No."), ("king", "Then take my kingdom."), ("vasishtha", "She feeds whoever comes hungry. How could I sell that?")], particles="dust", sounds=(("wind", 9),)),
    scene("s05-rope", 21, ASH, "moon", [ch("c-nandini-tied", .42), ch("c-soldier", .80)],
          [("nandini", "Father. Have you given me away?"), ("vasishtha", "Never, my child. If you can stay, then stay.")], ["So the king's men tied a rope around her neck, and pulled."],
          shots=[shot(0), shot(6.3, "c-nandini-tied", 2.0), shot(11.9), shot(16, "c-nandini-tied", 2.3), shot(19)], particles="dust", sounds=(("thump", .3), ("wind", 4))),
    scene("s06-stood", 24, ASH, "divine", [ch("light-army", .5, "fade-in", start=10.6, y=.80, glow="#ffe08a"), ch("c-nandini", .5, glow="#ffe08a")],
          narr=["So Nandini stood still. And the whole army could not move her.", "Then she lifted her head. And out of her came an army of light.", "Nobody was hurt. But the king's men ran, and they did not stop running."],
          shots=[shot(0, "c-nandini", 2.1), shot(4.4), shot(7.6, "c-nandini", 1.7), shot(10.8), shot(18)], light="divine", particles="sparkles", sounds=(("wind", 1), ("temple bell", 7.6), ("drum roll", 10.6), ("drum roll", 12.2), ("sparkle", 13))),
    scene("s07-alone", 17, "dry-village", "moon", [ch("c-king", .5)],
          [("king", "I have elephants. I have ten thousand swords."), ("king", "And I lost to a cow. And to an old man who never raised his hand.")], shots=[shot(0), shot(2.4, "c-king", 1.9), shot(6.8, "c-king", 2.3), shot(14.6)], particles="dust", sounds=(("wind", .4), ("wind", 6), ("wind", 13))),
    scene("s08-crown", 10, "herb-mountains", "dawn", [ch("crown-ground", .5, y=.96)],
          narr=["He put down his crown, and walked into the mountains to become stronger than the sage."], shots=[shot(0, "crown-ground", 1.8), shot(4.6)], particles="dust", sounds=(("thump", .3), ("wind", 3))),
    scene("s09-years", 25, "kailash-day-snow-peaks", "dawn", [ch("c-vishwamitra", .5)],
          narr=["Years of snow. Years of sun. He became Vishwamitra, a sage of great power.", "But he wanted one more thing. He wanted Vasishtha to call him Brahmarishi, the highest of all sages.", "And Vasishtha would not."],
          shots=[shot(0), shot(5, "c-vishwamitra", 1.8), shot(20.9, "c-vishwamitra", 2.4)], particles="snow", sounds=(("wind", .3), ("wind", 7), ("temple bell", 13))),
    scene("s10-night", 12.5, ASH, "moon", [ch("full-moon", .2, y=.17, glow="#dff4ff"), ch("c-vishwamitra-sword", .5)],
          narr=["So one night he came back, in the dark, with a sword.", "And behind the hut, he stopped to listen."], shots=[shot(0), shot(3.6, "c-vishwamitra-sword", 1.7), shot(6.4, "c-vishwamitra-sword", 2.3)], particles="fireflies", sounds=(("wind", .4), ("wind", 7))),
    scene("s11-moon", 30, ASH, "moon", [ch("full-moon", .5, y=.17, glow="#dff4ff"), ch("c-arundhati", .3), ch("c-vasishtha", .7)],
          [("arundhati", "What a moon. Is there anything in the world as bright?"), ("vasishtha", "Yes. Vishwamitra."), ("arundhati", "Him? After all he has done to us?"), ("vasishtha", "His light is brighter than this moon. If only he would put down his anger, he would see it himself.")],
          particles="fireflies", sounds=(("wind", 0.4), ("chime", 8.6))),
    scene("s12-fell", 10, ASH, "moon", [ch("full-moon", .2, y=.17, glow="#dff4ff"), ch("c-vishwamitra", .5), ch("sword-ground", .5, y=.985)],
          [("vishwamitra", "I came to hurt him. And he was praising me.")], shots=[shot(0, "sword-ground", 1.9), shot(2.4, "c-vishwamitra", 2.2), shot(7)], particles="fireflies", sounds=(("thump", .15), ("snap", .2), ("wind", 3))),
    scene("s13-forgive", 22, ASH, "dawn", [ch("c-vishwamitra", .3), ch("c-vasishtha", .7)],
          [("vishwamitra", "Forgive me."), ("vasishtha", "Come here, Brahmarishi."), ("vishwamitra", "Now you call me that? Now, when I have nothing left?"), ("vasishtha", "Now, because your hands are empty.")], particles="dust", sounds=(("temple bell", 5), ("chime", 18))),
    scene("s14-morning", 14, ASH, "dawn", [ch("c-nandini", .38), ch("c-vishwamitra", .78)],
          narr=["In the morning, a tired, hungry man stood at the sage's door.", "And Nandini fed him, too."], shots=[shot(0), shot(3.6, "c-vishwamitra", 1.9), shot(7.1, "c-nandini", 2.1), shot(10.8)], light="divine", particles="petals", sounds=(("birds", 0.3), ("birds", 5), ("temple bell", 7.2))),
    scene("s15-gufa", 16.5, "vashishta-gufa", "dawn", [],
          narr=["Near Rishikesh, beside the Ganga, there is a cave called Vashishta Gufa.", "They say the sage sat here in silence, for a very long time."],
          shots=[shot(0), shot(7.7, x=.5, y=.62, zoom=1.36), shot(12.6)], particles="petals", sounds=(("sea waves", 0.2), ("birds", 4), ("sea waves", 7), ("temple bell", 12.6), ("sea waves", 11))),
    scene("s16-close", 19, ASH, "divine", [ch("c-vasishtha", .5, glow="#ffe08a")],
          [("vasishtha", "What are you still holding on to? You can put it down now.")], ["If this story stayed with you, stay with us. Subscribe to Kathaverse."], after=True, light="divine", particles="sparkles",
          shots=[shot(0, "c-vasishtha", 2.0), shot(8.1)], sounds=(("temple bell", 0.3), ("temple bell", 15))),
]
VISW = voice(PRABHAT, -22, -6)
EPS.append(episode(36, "vishwamitra-nandini", "The king who tried to take a cow: Vishwamitra, Vasishtha and Nandini (Vashishta Gufa, near Rishikesh)",
    "King Kaushika's hungry army is fed by Nandini, the wish-giving cow of Sage Vasishtha. The king wants her, offers his kingdom, then tries to take her with a rope. Nandini will not move, and an army of light sends his soldiers running. He leaves his crown, becomes the sage Vishwamitra, and still cannot let go of his anger. One night he comes back with a sword and hears Vasishtha praising him. The sword falls, and only then does Vasishtha call him Brahmarishi. Ends at Vashishta Gufa near Rishikesh.",
    "You can't take by force what is given with love. And anger is heavy: you can put it down.",
    {"king": VISW, "vishwamitra": VISW, "vasishtha": voice(PRABHAT, -28, -14), "arundhati": voice(NEERJA, -22, -8), "nandini": voice(NEERJA, -26, -14)}, S,
    [("s01-open", "\"Give me the cow\""), ("s02-hungry", "A hungry army"), ("s03-feast", "Nandini"), ("s05-rope", "The rope"), ("s06-stood", "An army of light"), ("s09-years", "Vishwamitra"),
     ("s11-moon", "Brighter than the moon"), ("s13-forgive", "Brahmarishi"), ("s15-gufa", "Vashishta Gufa, near Rishikesh")],
    [short("ep36-short-1-cow", [("s05-rope", [1, 2]), ("s06-stood", [0, 1]), ("s07-alone", [1, 1])], "How did a king lose to a cow?", "The king's whole army could not move one cow",
           "A king tried to take Nandini by force. She asked the sage one question, and then she stood still.", ["nandini cow story", "kamadhenu", "vishwamitra story", "vasishtha", "indian mythology"], 36,
           "#Kathaverse #Nandini #Kamadhenu #Vishwamitra #Vasishtha"),
     short("ep36-short-2-sword", [("s10-night", [0, 0]), ("s11-moon", [3, 3]), ("s12-fell", [0, 0]), ("s13-forgive", [0, 1])], "What did he hear behind the hut?", "He came with a sword. Then he heard what they said about him",
           "Vishwamitra came in the dark to hurt his enemy, and heard his enemy praising him.", ["vishwamitra story", "vasishtha and vishwamitra", "brahmarishi", "forgiveness story", "indian mythology"], 36,
           "#Kathaverse #Vishwamitra #Vasishtha #Forgiveness")],
    [{"id": "ep36-short-3-kingdom", "idea": "Would you sell one cow for a whole kingdom?", "parts": [{"scene": "s04-offer", "lines": [0, 3]}]}],
    "He Offered His Kingdom for ONE Cow | Vishwamitra and Nandini | Kathaverse Episode 36",
    {"background": ASH, "mood": "lamp", "text": "A KINGDOM FOR A COW?", "characters": [{"id": "c-king", "x": .2, "height": 1.7, "bottom": 1.95, "mouth": "closed"}, {"id": "c-nandini", "x": .66, "height": 1.02, "bottom": 1.3, "mouth": "closed"}]},
    "Why would a king give his whole kingdom for one cow?",
    "Nandini could feed anyone who came hungry, even an army. King Kaushika wanted her for himself. When the sage Vasishtha would not sell her, the king tried a rope. What happened next made him leave his crown, and it took him years to learn the last lesson.",
    "You can't take by force what is given with love. And anger is heavy: you can put it down.",
    "Vashishta Gufa, about 22 km from Rishikesh on the Badrinath road, Uttarakhand, beside the Ganga. Tradition says Sage Vasishtha meditated in this cave. It is a quiet place looked after by an ashram; check the visiting hours before you go.",
    "This is a gentle retelling that joins two traditional stories: Nandini and the king from the Mahabharata (Adi Parva), and a later, much-loved story about the moonlit night. Versions differ, we left out the saddest parts, and the spoken lines are ours. Tradition also names Vishwamitra as the sage of the Gayatri Mantra.",
    "#Kathaverse #Vishwamitra #Vasishtha #Nandini #Kamadhenu #Rishikesh #IndianMythology #AnimatedStory",
    ["vishwamitra story", "vasishtha and vishwamitra", "nandini cow", "kamadhenu story", "brahmarishi", "vashishta gufa", "rishikesh", "mahabharata stories", "forgiveness story", "indian mythology stories", "animated mythology"],
    [("The king's troops are fed by Nandini; he offers ten thousand cows or his kingdom; she is dragged away and asks Vasishtha if he has cast her off; her armies rout the king's men without killing any; he gives up his kingdom", "https://sacred-texts.com/hin/m01/m01178.htm"),
     ("King Kaushika becomes Vishvamitra; Brahmarishi; reconciliation with Vasishtha; Gayatri Mantra", "https://en.wikipedia.org/wiki/Vishvamitra"),
     ("The full-moon night: Vishwamitra with a sword overhears Arundhati and Vasishtha, who praises him; he is embraced as Brahmarishi", "https://dailypioneer.com/special/table-with-moral-the-virtue-of-forgiveness"),
     ("Vishwamitra overhears Vasishtha at night, falls at his feet and is forgiven", "https://srichinmoylibrary.com/eit-21"),
     ("Vashishta Gufa: about 22 km from Rishikesh, by the Ganga; Vasishtha's meditation", "https://www.trawell.in/uttarakhand/rishikesh/vashishta-gufa-vashishta-cave")],
    ["We left out the killing of Vasishtha's sons, which some versions include; Arundhati only says 'after all he has done to us'. In the Mahabharata version used here no soldier is killed.",
     "The moonlit night is a later tradition, not the Mahabharata; the description says so.",
     "The final breakfast with Nandini and the closing lines are ours."]))

if __name__ == "__main__":
    m = json.loads(Path("manifest.json").read_text())
    for c, h, k in [("books-flowers", .30, "object"), ("rice-letter", .62, "prop"), ("water-drop", .12, "prop"), ("full-moon", .2, "prop"), ("light-army", .56, "object"), ("crown-ground", .26, "object"), ("sword-ground", .12, "object")]:
        m["characters"][c] = {"svg": f"characters/{c}.svg", "height": h, "kind": k}
    # cows: the head is right of the middle, so close-ups and Shorts look there (fractions of the frame height)
    m["characters"]["c-nandini"] = {"svg": "characters/c-nandini.svg", "height": .72, "kind": "standing", "aim": .36, "focus_dx": .19}
    m["characters"]["c-nandini-tied"] = {"svg": "characters/c-nandini-tied.svg", "height": .72, "kind": "standing", "aim": .36, "focus_dx": .08}
    m["characters"]["c-calf"] = {"svg": "characters/c-calf.svg", "height": .42, "kind": "standing", "aim": .32, "focus_dx": .12}
    for b, g in {"first-valley": .96, "deep-forest": .96, "puja-room": .96, "basar-temple": .95, "vasishtha-ashram": .96, "vashishta-gufa": .95}.items():
        m["backgrounds"][b] = {"svg": f"backgrounds/{b}.svg", "ground": g}
    Path("manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
    for ep in EPS:
        Path("episodes", f"{ep['id']}.json").write_text(json.dumps(ep, indent=2, ensure_ascii=False) + "\n")
        print("wrote", ep["id"])
