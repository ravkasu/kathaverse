"""Writes Kathaverse episode JSONs for Episodes 10-14 in the same shape as ep09-rama-squirrel.json,
and registers the new art in manifest.json. Run from channels/kathaverse."""
import json
from pathlib import Path

MUSIC = {
    "calm": ("goldensoundlabs-whispers-in-the-breeze-451080.mp3",
             "Music: Whispers in the Breeze by GoldenSoundLabs, Pixabay Content License (https://pixabay.com/music/modern-classical-whispers-in-the-breeze-451080/)"),
    "original": ("kathaverse-original-diya-drone.mp3",
                 "Music: original score by Kathaverse Studio (made for this channel, free of third-party rights)"),
    "shiva": ("inhaleexhalestudio-shiva-invocation-ii-546651.mp3",
              "Music: Shiva Invocation II by inhaleexhalestudio, Pixabay Content License (https://pixabay.com/music/meditationspiritual-shiva-invocation-ii-546651/)"),
}
NARR = {"engine": "edge-tts", "voice": "en-IN-NeerjaNeural", "rate": "-5%"}
KAVI = {"engine": "edge-tts", "voice": "en-IN-PrabhatNeural", "pitch": "+25Hz", "rate": "+5%"}


def male(pitch, rate="+0%"):
    return {"engine": "edge-tts", "voice": "en-IN-PrabhatNeural", "pitch": pitch, "rate": rate}


def female(pitch, rate="+0%"):
    return {"engine": "edge-tts", "voice": "en-IN-NeerjaNeural", "pitch": pitch, "rate": rate}


def ch(i, x, motion="idle", **kw):
    return {"id": i, "x": x, "motion": motion, **kw}


def sfx(*items):
    out = []
    for it in items:
        out.append(it if isinstance(it, str) else {"name": it[0], "at": it[1]})
    return out


def scene(sid, dur, bg, cam="static", chars=(), narration=None, dialogue=None, text=(), light=None,
          particles=None, sounds=(), target=None):
    s = {"id": sid, "duration": dur, "background": bg, "camera_motion": cam}
    if target:
        s["camera_target"] = {"x": target[0], "y": target[1]}
    if light:
        s["light"] = light
    if particles:
        s["particles"] = particles
    s["characters"] = list(chars)
    if narration is not None:
        s["narration"] = narration
    if dialogue:
        s["dialogue"] = [{"speaker": a, "text": b} for a, b in dialogue]
    s["on_screen_text"] = list(text)
    if sounds:
        s["sfx"] = sfx(*sounds)
    return s


def short(sid, parts, hook, title, desc, tags, ep_no, music_credit, hashtags):
    return {"id": sid, "parts": [{"scene": s, "lines": list(l)} for s, l in parts], "hook": hook,
            "title": title,
            "description": f"{desc}\n\n▶ Full story: Kathaverse Episode {ep_no} on our channel.\n🎵 {music_credit}\n\n{hashtags} #Shorts",
            "tags": tags + ["kathaverse", "shorts"]}


def episode(no, slug, created, topic, angle, moral, voices, music, characters, scenes, chapters, shorts_, title,
            thumb, hook_q, summary, lesson, place, note, hashtags, tags, sources, reviewer):
    mfile, mcredit = MUSIC[music]
    first = next(c["title"] for c in chapters)
    desc = (f"{hook_q}\n\n{summary}\n\n💛 Today's lesson: {lesson}\n\n📍 {place}\n\n⏱️ Chapters\n0:00 {first}\n\n{note}\n\n"
            f"🎵 {mcredit}\n\n🔔 Subscribe for a new animated story every day.\n💬 Which story should Kavi's diya take us to next?\n\n{hashtags}")
    return {
        "id": f"ep{no:02d}-{slug}", "series": "Kathaverse", "episode": no, "format": "long", "aspect": "16:9",
        "language": "en-IN", "status": "draft", "created_at": created, "topic": topic, "angle": angle, "moral": moral,
        "voice": True, "voices": {"narrator": NARR, "kavi": KAVI, **voices}, "music_mood": "calm, gentle",
        "music_file": mfile, "music_credit": mcredit, "characters": characters, "scenes": scenes,
        "chapters": chapters, "shorts": shorts_, "title": title, "thumbnail_text": thumb["text"], "thumbnail": thumb,
        "description": desc, "tags": ["kathaverse"] + tags, "made_for_kids": False, "contains_synthetic_media": False,
        "sources": [{"claim": c, "url": u} for c, u in sources], "notes_for_reviewer": reviewer,
    }


def frame(no, title_line, kavi_lines, kavi_text, sign_off, lesson_lines, lesson_text, cold_bg, cold_chars, cold_narr, cold_text, cold_light="divine"):
    """The fixed opening and closing scenes every episode shares."""
    return (
        [scene("s01-cold-open", 10, cold_bg, "close-up", cold_chars, narration=cold_narr, text=[cold_text],
               light=cold_light, particles="sparkles", sounds=("drum roll", ("chime", 4.5)), target=(0.5, 0.6)),
         scene("s02-title", 6, "kathaverse-title-card", text=["KATHAVERSE", f"Episode {no}: {title_line}"], sounds=("chime",)),
         scene("s03-kavi-room", 16, "kavi-bedroom-evening", chars=[ch("kavi", 0.5)], dialogue=[("kavi", l) for l in kavi_lines],
               text=[kavi_text], sounds=("match strike",)),
         scene("s04-portal", 7, "golden-swirl-portal", chars=[ch("kavi", 0.5, "spin-in")], dialogue=[("kavi", "Here we go!")],
               sounds=("magic whoosh",))],
        [scene("s12-moral", 22, "kavi-bedroom-evening", chars=[ch("kavi", 0.5)], dialogue=[("kavi", l) for l in lesson_lines],
               text=["💛 Today's lesson", lesson_text]),
         scene("s13-outro", 14, "kathaverse-title-card", chars=[ch("kavi", 0.84, "wave")],
               dialogue=[("kavi", f"{sign_off} Which story should my diya take us to next? Tell me in the comments. Bye!")],
               text=["Subscribe 🔔", "Next story: you choose! 💬"], sounds=("chime",))])


EPS = []

# =====================================================================================  EPISODE 10
mc = MUSIC["calm"][1]
head, tail = frame(10, "Prahlada and the Lion-Man",
    ["Hi friends! Look at this picture in Paati's prayer room. Half lion, half man! Paati says he came out of a pillar to save a little boy.",
     "A boy just like me? Diya, take us there!"], "Half lion, half man?! 🦁",
    "Jai Narasimha!",
    ["Prahlada was just a little boy, but he stayed brave and kind, even in front of a big, angry king.",
     "So be brave and do what's right, even when you're small. And remember, being proud and mean never wins!"],
    "Be brave, even when you're small",
    "demon-palace", [ch("narasimha", 0.5, "fade-in", glow="#ffe08a")],
    ["A lion's head, a man's body, and he burst out of a stone pillar!", "Who was he, and why did he come?"],
    "Who came out of the PILLAR? 🦁")
story = [
    scene("s05-proud-king", 28, "demon-palace", "drift", [ch("kavi", 0.12, "land"), ch("hiranyakashipu", 0.55)],
          narration=["Long ago lived a mighty demon king called Hiranyakashipu. He was strong, he was rich, and he was very, very proud."],
          dialogue=[("hiranyakashipu", "I am the greatest in all the worlds! From today, everyone must pray only to me!")],
          text=["👑 King Hiranyakashipu"], light="dusk", sounds=(("thump", 1.0), ("drum", 8.0))),
    scene("s06-the-boon", 26, "sky-clouds", "push-in", [ch("hiranyakashipu", 0.5, glow="#ffb25a")],
          narration=["He had prayed for a very special boon. No man and no animal could defeat him. Not in the day, and not at night. Not inside a house, and not outside. Not on the ground, and not in the sky. And no weapon could hurt him."],
          dialogue=[("kavi", "Wow, that's a LOT of rules! He thought he could never lose!")],
          text=["No man. No animal.", "Not day. Not night.", "No weapon."], light="golden", particles="sparkles",
          sounds=(("sparkle", 1.0),)),
    scene("s07-little-prahlada", 30, "demon-palace", "drift", [ch("prahlada", 0.32), ch("hiranyakashipu", 0.7)],
          narration=["But the king had a little son called Prahlada. And Prahlada loved Lord Vishnu with all his heart."],
          dialogue=[("prahlada", "Om Namo Narayanaya."),
                    ("hiranyakashipu", "Stop that! Pray to me, your father!"),
                    ("prahlada", "Father, I love you. But Lord Vishnu is everywhere. I cannot stop loving him.")],
          text=["🙏 Om Namo Narayanaya"], light="dusk", sounds=(("chime", 1.0),)),
    scene("s08-kept-safe", 24, "kerala-forest", "push-in", [ch("prahlada", 0.5, glow="#ffe08a"), ch("kavi", 0.16, "hop")],
          narration=["The king got angry, again and again. He tried to scare Prahlada into stopping. But every single time, Prahlada stayed calm and kept saying Vishnu's name, and every single time, he was kept safe."],
          dialogue=[("kavi", "He's so small, but he's so brave!")],
          text=["✨ Kept safe, every time"], light="divine", particles="sparkles", sounds=(("sparkle", 2.0),)),
    scene("s09-the-pillar", 22, "demon-palace", "close-up", [ch("prahlada", 0.26), ch("pillar", 0.5), ch("hiranyakashipu", 0.76)],
          narration=["One evening, the king shouted at Prahlada."],
          dialogue=[("hiranyakashipu", "You say your Vishnu is everywhere? Is he in this pillar too?"),
                    ("prahlada", "Yes, Father. He is there too."),
                    ("hiranyakashipu", "Then let me see him!")],
          text=["\"Is he in THIS pillar?\" 🏛️"], light="dusk", target=(0.5, 0.55), sounds=(("drum", 8.0),)),
    scene("s10-narasimha", 34, "demon-palace", "push-in", [ch("pillar-cracked", 0.24), ch("narasimha", 0.56, "rise", glow="#ffe08a")],
          narration=["He struck the pillar with his mace. Crack! And out burst Lord Vishnu as Narasimha, with the head of a lion and the body of a man. Not a man, and not an animal!",
                     "It was twilight, not day and not night. He stood at the doorway, not inside and not outside. And with his lion claws, not a weapon, he ended the proud king's cruel rule. The boon could not save him."],
          dialogue=[("kavi", "Every single rule! He found a way around all of them!")],
          text=["🦁 Narasimha!", "Twilight • Doorway • Claws"], light="divine", particles="sparkles",
          sounds=(("snap", 0.4), ("roar", 0.8), ("chime", 14.0))),
    scene("s10b-calm", 22, "demon-palace", "close-up", [ch("prahlada", 0.38), ch("narasimha", 0.62, glow="#ffe08a")],
          narration=["Narasimha was still roaring, and even the gods were afraid to come near. Only little Prahlada walked up to him, with folded hands."],
          dialogue=[("prahlada", "Thank you for keeping me safe, Lord."),
                    ("narasimha", "Prahlada, your love is stronger than any fear. Bless you, my child.")],
          text=["💛 Love is stronger than fear"], light="golden", particles="petals", target=(0.5, 0.55), sounds=(("chime", 1.0),)),
]
place = scene("s11-real-place", 30, "ahobilam-hills", "push-in", [ch("kavi", 0.16)],
    narration=["And you can go there! Ahobilam, in the Nallamala hills of Andhra Pradesh. There are nine temples of Lord Narasimha here, called the Nava Narasimha temples, hidden in caves and forests.",
               "High on a hilltop is a tall, split rock called Ugra Stambham. People believe it is the very pillar Narasimha burst out of!"],
    text=["📍 Ahobilam, Andhra Pradesh", "🛕 9 Narasimha temples", "🪨 Ugra Stambham"], light="golden",
    target=(0.62, 0.4), sounds=(("wind", 2.0), ("temple bell", 16.0)))
EPS.append(episode(10, "prahlada-narasimha", "2026-12-03",
    "Who came out of a pillar? Lord Narasimha, who saved little Prahlada from his proud father",
    "Hiranyakashipu has a boon that seems to make him unbeatable and demands everyone worship him. His small son Prahlada keeps praying to Vishnu and is kept safe each time. When the king strikes a pillar, Vishnu bursts out as Narasimha and beats every condition of the boon. Only Prahlada can calm him. Ends at Ahobilam and the Ugra Stambham.",
    "Be brave and stand up for what is right, even when you are small. Being proud and mean never wins.",
    {"prahlada": male("+32Hz", "-5%"), "hiranyakashipu": male("-18Hz", "-5%"), "narasimha": male("-12Hz", "-10%")},
    "calm", ["kavi", "prahlada", "hiranyakashipu", "narasimha", "pillar", "pillar-cracked"],
    head + story + [place] + tail,
    [{"scene": "s01-cold-open", "title": "Who came out of a pillar?"}, {"scene": "s03-kavi-room", "title": "Kavi's question"},
     {"scene": "s05-proud-king", "title": "The proud king"}, {"scene": "s06-the-boon", "title": "The magic boon"},
     {"scene": "s07-little-prahlada", "title": "Little Prahlada"}, {"scene": "s09-the-pillar", "title": "\"Is he in this pillar?\""},
     {"scene": "s10-narasimha", "title": "Narasimha appears"}, {"scene": "s11-real-place", "title": "Ahobilam and the Ugra Stambham"},
     {"scene": "s12-moral", "title": "Today's lesson"}],
    [short("ep10-short-1-pillar", [("s09-the-pillar", (0, 3)), ("s10-narasimha", (0, 0))], "\"Is he in THIS pillar?\" 🦁",
           "The lion-man who came out of a PILLAR 🦁 #shorts #viral",
           "A proud king struck a pillar to prove God wasn't there... and out burst Lord Narasimha, the lion-man! 🦁",
           ["narasimha story", "prahlada story", "lion man pillar", "narasimha avatar for kids"], 10, mc, "#Kathaverse #Narasimha #Prahlada"),
     short("ep10-short-2-loophole", [("s06-the-boon", (0, 1)), ("s10-narasimha", (1, 2))], "The boon with a secret LOOPHOLE 😮",
           "The boon that had a secret loophole 😮 Narasimha #shorts #viral",
           "Not day, not night. Not inside, not outside. Not man, not animal. See how Narasimha beat every single rule! 😮",
           ["hiranyakashipu boon", "narasimha twilight", "narasimha story for kids", "vishnu avatar"], 10, mc, "#Kathaverse #Narasimha #Vishnu"),
     short("ep10-short-3-ahobilam", [("s11-real-place", (0, 1))], "Where is Narasimha's pillar TODAY? 📍",
           "Where is Narasimha's pillar today? 📍 Ahobilam #shorts #viral",
           "High in the Nallamala hills of Andhra Pradesh stands Ugra Stambham, the rock people believe Narasimha burst out of. 📍",
           ["ahobilam", "ugra stambham", "nava narasimha", "andhra pradesh temples"], 10, mc, "#Kathaverse #Ahobilam #Narasimha")],
    "The Lion-Man Who Came Out of a Pillar! 🦁 | Prahlada and Narasimha | Kathaverse Episode 10",
    {"background": "demon-palace", "text": "OUT OF A PILLAR?! 🦁",
     "characters": [{"id": "narasimha", "x": 0.7, "height": 0.75, "bottom": 1.04}, {"id": "prahlada", "x": 0.28, "height": 0.5, "bottom": 1.0}]},
    "A lion's head, a man's body, and he burst out of a pillar! 🦁",
    "In Episode 10 of Kathaverse, Kavi's magic diya takes him to the palace of Hiranyakashipu, a proud demon king with a boon that made him almost impossible to beat. His little son Prahlada keeps praying to Lord Vishnu, no matter what. When the angry king strikes a pillar, Vishnu bursts out as Narasimha, the lion-man, and beats every rule of the boon. Then we visit Ahobilam, where the Ugra Stambham still stands.",
    "be brave and stand up for what is right, even when you're small. Being proud and mean never wins.",
    "Ahobilam, Nandyal district, Andhra Pradesh: the nine Nava Narasimha temples and the Ugra Stambham.",
    "This is a simple, gentle retelling for children of the Narasimha story from the Bhagavata Purana and Vishnu Purana. Versions differ across regions.",
    "#viral #Trending #Kathaverse #Narasimha #Prahlada #Vishnu #Ahobilam #IndianMythology #AnimatedStory",
    ["narasimha story", "prahlada story", "prahlada and narasimha", "hiranyakashipu", "lion man", "ahobilam",
     "ugra stambham", "vishnu avatar", "indian mythology for kids", "moral stories", "animated mythology"],
    [("Narasimha, Hiranyakashipu's boon and its conditions (twilight, threshold, lap, claws)", "https://en.wikipedia.org/wiki/Narasimha"),
     ("Prahlada, devotee of Vishnu, son of Hiranyakashipu, calms Narasimha", "https://en.wikipedia.org/wiki/Prahlada"),
     ("Ahobilam: Nava Narasimha temples in the Nallamala hills; Ugra Stambham", "https://en.wikipedia.org/wiki/Ahobilam")],
    ["The king's end is told gently ('ended the proud king's cruel rule'), with a roar and light, no violence shown.",
     "Prahlada's punishments are summarised as 'tried to scare him'; no poison, fire or cliffs, to keep it gentle.",
     "Ahobilam is now in Nandyal district (formed 2022), earlier Kurnool district."]))

# =====================================================================================  EPISODE 11
head, tail = frame(11, "Dhruva, the Pole Star",
    ["Hi friends! Paati showed me a star tonight. She says it's the only star that never moves!",
     "All the other stars go round and round, but this one stays still. Why? Diya, show us!"], "The star that never moves? ⭐",
    "Hari Om!",
    ["Dhruva was only five, but when he set his heart on something good, he never gave up.",
     "And at the end, he wasn't angry any more. So stay patient, stay determined, and let go of anger!"],
    "Be patient and never give up",
    "pole-star-sky", [ch("dhruva-praying", 0.5, "fade-in", y=0.9, glow="#fff3c0")],
    ["Every night, all the stars move across the sky... except one.", "And it's named after a five-year-old boy!"],
    "The star that NEVER moves ⭐", cold_light="night")
story = [
    scene("s05-two-queens", 28, "pandalam-palace", "drift", [ch("kavi", 0.1, "land"), ch("queen", 0.3), ch("king", 0.55), ch("queen-suruchi", 0.8)],
          narration=["Long ago, a king named Uttanapada had two queens. Queen Suniti was kind and gentle. Queen Suruchi was proud, and the king loved her more.",
                     "Suniti had a little son named Dhruva."],
          text=["👑 King Uttanapada"], light="golden", sounds=(("chime", 1.0),)),
    scene("s06-the-lap", 28, "pandalam-palace", "push-in", [ch("dhruva", 0.3), ch("king", 0.55), ch("queen-suruchi", 0.8)],
          narration=["One day, Dhruva saw his half-brother sitting on their father's lap. He ran over to sit there too."],
          dialogue=[("queen-suruchi", "Get down, Dhruva! Only my son can sit on the king's lap. If you want a place like that, go and ask Lord Vishnu!"),
                    ("dhruva", "But... he's my father too.")],
          text=["💔 \"Get down!\""], light="golden", target=(0.45, 0.55)),
    scene("s07-mother", 22, "pandalam-palace", "close-up", [ch("dhruva", 0.4), ch("queen", 0.62)],
          narration=["Dhruva ran to his mother, crying."],
          dialogue=[("queen", "Don't be angry, my son. Lord Vishnu loves everyone. If you pray to him with all your heart, he will give you a place no one can take away."),
                    ("dhruva", "Then I'll find Lord Vishnu!")],
          text=["💛 \"Pray with all your heart\""], light="dusk", target=(0.5, 0.55)),
    scene("s08-narada", 26, "kerala-forest", "drift", [ch("dhruva", 0.34), ch("narada", 0.68, "enter-left")],
          narration=["Little Dhruva walked into the forest, to a place called Madhuvan on the Yamuna river. On the way, he met the sage Narada."],
          dialogue=[("narada", "Little prince, the forest is hard and lonely. Go home!"),
                    ("dhruva", "No. I won't go back until I meet Lord Vishnu."),
                    ("narada", "Then say this with all your heart. Om Namo Bhagavate Vasudevaya.")],
          text=["🌳 Madhuvan forest", "🙏 Om Namo Bhagavate Vasudevaya"], light="golden", particles="dust", sounds=(("birds", 1.0),)),
    scene("s09-tapas", 24, "kerala-forest", "push-in", [ch("dhruva-praying", 0.5, glow="#fff3c0"), ch("kavi", 0.16, "hop")],
          narration=["Dhruva sat down and prayed. Day after day, month after month, through sun and rain and wind. He hardly ate, and he never stopped. His prayer was so strong that the whole world could feel it."],
          dialogue=[("kavi", "He's just five! I can't even sit still for five minutes!")],
          text=["☀️🌧️ Months of prayer"], light="dusk", particles="petals", sounds=(("wind", 2.0),)),
    scene("s10-vishnu", 34, "sky-clouds", "push-in", [ch("dhruva-praying", 0.32), ch("vishnu", 0.64, "fade-in", glow="#ffe08a")],
          narration=["At last, Lord Vishnu himself appeared before him."],
          dialogue=[("vishnu", "Dhruva, open your eyes. Your love and your patience have touched my heart. What do you wish for?"),
                    ("dhruva", "Lord, I came here angry, wanting a high place. But now that I've seen you, I don't want anything else."),
                    ("vishnu", "Then I will give you a place higher than any king's. You will shine in the sky as the Pole Star, and you will never have to move.")],
          text=["✨ Lord Vishnu appears", "⭐ A place no one can take away"], light="divine", particles="sparkles",
          sounds=(("chime", 0.5), ("sparkle", 1.2))),
    scene("s10b-star", 20, "pole-star-sky", "pan-right", [ch("kavi", 0.2)],
          narration=["Dhruva went home, and his father welcomed him with love. He became a wise, kind king. And when his life on earth was over, he rose into the sky as the brightest, steadiest star: Dhruva Tara, the Pole Star."],
          dialogue=[("kavi", "So THAT'S why it's called the Dhruva star!")],
          text=["⭐ Dhruva Tara"], light="night", particles="sparkles", sounds=(("sparkle", 2.0),)),
]
place = scene("s11-real-place", 30, "pole-star-sky", "push-in", [ch("kavi", 0.12)],
    narration=["And you can see it yourself! On a clear night, find the seven stars of the Saptarishi, the Big Dipper. The two stars at the end of the 'pan' point straight to the Pole Star.",
               "As the Earth spins, all the other stars seem to circle around it, but the Pole Star stays in the north. For hundreds of years, sailors and travellers used it to find their way.",
               "And near Mathura, in Uttar Pradesh, a village called Madhuban has a temple to Dhruva, where people believe he prayed."],
    text=["🔭 Saptarishi points to Dhruva", "🧭 It always shows north", "📍 Madhuban, near Mathura"], light="night",
    target=(0.58, 0.2), sounds=(("sparkle", 2.0), ("temple bell", 22.0)))
EPS.append(episode(11, "dhruva-pole-star", "2026-12-03",
    "Why does one star never move? The story of little Dhruva and the Pole Star",
    "Five-year-old Prince Dhruva is pushed off his father's lap by his stepmother and told to ask Vishnu for a place. His mother tells him to pray without anger. Narada teaches him a mantra; he prays for months in Madhuvan; Vishnu appears, Dhruva lets go of his anger, and is given the unmoving place of the Pole Star. Ends with finding Polaris via the Saptarishi.",
    "Be patient and never give up on a good goal, and let go of anger.",
    {"dhruva": male("+32Hz", "-3%"), "king": male("-6Hz", "-5%"), "queen": female("-4Hz", "-5%"),
     "queen-suruchi": female("+4Hz", "+5%"), "narada": male("+6Hz", "+0%"), "vishnu": male("-8Hz", "-12%")},
    "calm", ["kavi", "dhruva", "dhruva-praying", "king", "queen", "queen-suruchi", "narada", "vishnu"],
    head + story + [place] + tail,
    [{"scene": "s01-cold-open", "title": "The star that never moves"}, {"scene": "s03-kavi-room", "title": "Kavi's question"},
     {"scene": "s05-two-queens", "title": "The king and two queens"}, {"scene": "s06-the-lap", "title": "\"Get down!\""},
     {"scene": "s08-narada", "title": "Narada's mantra"}, {"scene": "s09-tapas", "title": "Months of prayer"},
     {"scene": "s10-vishnu", "title": "Lord Vishnu appears"}, {"scene": "s11-real-place", "title": "Find the Pole Star"},
     {"scene": "s12-moral", "title": "Today's lesson"}],
    [short("ep11-short-1-never-moves", [("s01-cold-open", (0, 1)), ("s10b-star", (0, 1))], "The star that NEVER moves ⭐",
           "Why does the Pole Star never move? ⭐ Dhruva #shorts #viral",
           "All the stars circle the sky, except one. It's named after a five-year-old boy called Dhruva! ⭐",
           ["dhruva story", "dhruva tara", "pole star story", "why pole star doesnt move"], 11, mc, "#Kathaverse #Dhruva #PoleStar"),
     short("ep11-short-2-five-years-old", [("s06-the-lap", (0, 2)), ("s09-tapas", (0, 1))], "Pushed away at FIVE 💔",
           "He was pushed off his father's lap at 5 💔 Dhruva #shorts #viral",
           "Little Dhruva was told to get down from his father's lap. So he went to the forest and prayed for months! 💔",
           ["dhruva story for kids", "dhruva tapasya", "never give up story", "kids moral story"], 11, mc, "#Kathaverse #Dhruva #Vishnu"),
     short("ep11-short-3-find-it", [("s11-real-place", (0, 1))], "How to find the Pole Star 🔭",
           "How to find the Pole Star tonight 🔭 Saptarishi trick #shorts #viral",
           "Find the seven stars of the Saptarishi (Big Dipper). The two end stars point straight to Dhruva Tara, the Pole Star! 🔭",
           ["how to find pole star", "saptarishi", "big dipper", "dhruva tara", "stargazing for kids"], 11, mc, "#Kathaverse #Saptarishi #PoleStar")],
    "The Star That Never Moves! ⭐ | Dhruva and the Pole Star | Kathaverse Episode 11",
    {"background": "pole-star-sky", "text": "THE STAR THAT NEVER MOVES ⭐",
     "characters": [{"id": "dhruva-praying", "x": 0.3, "height": 0.55, "bottom": 1.0}, {"id": "vishnu", "x": 0.72, "height": 0.72, "bottom": 1.04}]},
    "Every star in the sky moves... except one. ⭐",
    "In Episode 11 of Kathaverse, Kavi's magic diya takes him to the palace of King Uttanapada, where five-year-old Prince Dhruva is pushed off his father's lap. Instead of staying angry, Dhruva goes to the forest of Madhuvan, learns a prayer from the sage Narada, and prays for months, until Lord Vishnu appears and gives him a place no one can take away: the Pole Star. Then Kavi shows you how to find it in the sky tonight.",
    "be patient, never give up on a good goal, and let go of anger.",
    "Look north on a clear night: the two end stars of the Saptarishi (Big Dipper) point to Dhruva Tara, the Pole Star. Madhuban, near Mathura, Uttar Pradesh.",
    "This is a simple retelling for children of the story of Dhruva from the Bhagavata Purana and Vishnu Purana. Versions differ across regions.",
    "#viral #Trending #Kathaverse #Dhruva #PoleStar #Vishnu #Saptarishi #IndianMythology #AnimatedStory",
    ["dhruva story", "dhruva tara", "pole star story", "dhruva and vishnu", "saptarishi", "big dipper",
     "never give up", "indian mythology for kids", "moral stories", "animated mythology"],
    [("Dhruva: son of Uttanapada and Suniti, insulted by Suruchi, taught by Narada, prays at Madhuvana, made the Pole Star by Vishnu", "https://en.wikipedia.org/wiki/Dhruva"),
     ("Polaris stays near the north celestial pole while other stars appear to circle it; used for navigation", "https://en.wikipedia.org/wiki/Polaris"),
     ("The pointer stars of the Big Dipper (Saptarishi) lead to Polaris", "https://en.wikipedia.org/wiki/Big_Dipper"),
     ("Madhuban (Madhuvan) near Mathura, associated with Dhruva", "https://en.wikipedia.org/wiki/Madhuban,_Mathura")],
    ["Uttanapada's palace reuses the Pandalam palace background and the king/queen art from Episode 3; Suruchi is a recoloured queen.",
     "Science line is kept simple: the Pole Star stays near the north while other stars appear to circle it as the Earth spins.",
     "Check the Madhuban/Dhruva temple line against the source before approving; drop it if unsure."]))

# =====================================================================================  EPISODE 12
head, tail = frame(12, "Ganesha and the Moon",
    ["Hi friends! On Ganesh Chaturthi, Paati told me not to look at the Moon. Not even a peek!",
     "Why would anyone be scared of the Moon? Diya, show us!"], "Don't look at the Moon?! 🌙",
    "Ganapati Bappa Morya!",
    ["The Moon laughed at someone who fell, and that hurt. But when he said sorry, Ganesha forgave him.",
     "So never laugh when someone falls. Help them up! And if you make a mistake, say sorry."],
    "Never laugh when someone falls",
    "moonlit-path", [ch("chandra", 0.5, "fade-in", y=0.5, glow="#fff3c0")],
    ["Why do people not look at the Moon on Ganesh Chaturthi?", "Because the Moon once did something very rude!"],
    "Why NOT look at the Moon? 🌙", cold_light="night")
story = [
    scene("s05-feast", 28, "kailash-day-snow-peaks", "drift", [ch("kavi", 0.12, "land"), ch("ganesha", 0.48), ch("modak-plate", 0.72, y=0.9)],
          narration=["Long ago, it was Lord Ganesha's birthday. Everyone brought him his favourite sweets, modaks! Ganesha ate one, and another, and another..."],
          dialogue=[("ganesha", "Just one more modak. Okay, two more!"),
                    ("kavi", "That's a mountain of modaks!")],
          text=["🍡 So many modaks!"], light="golden", particles="petals", sounds=(("pop", 3.0), ("pop", 6.0))),
    scene("s06-the-ride", 24, "moonlit-path", "pan-right", [ch("ganesha", 0.4), ch("mooshika", 0.5, "hop", y=0.93)],
          narration=["That night, with a very full tummy, Ganesha climbed onto his little mouse, Mooshika, to ride home. The road was dark and quiet."],
          dialogue=[("ganesha", "Slowly, Mooshika. I'm very full!")],
          text=["🐭 Riding home"], light="night", particles="fireflies"),
    scene("s07-the-fall", 22, "moonlit-path", "close-up", [ch("snake", 0.55, y=0.92), ch("mooshika", 0.4, "hop", y=0.93), ch("ganesha", 0.32)],
          narration=["Suddenly, a snake slid across the path! Mooshika got a fright and jumped, and down tumbled Ganesha, plop, onto the road. His modaks rolled everywhere!"],
          dialogue=[("ganesha", "Oof!")],
          text=["😱 Whoops!"], light="night", target=(0.45, 0.75), sounds=(("whoosh", 1.0), ("thump", 3.0), ("pop", 4.0))),
    scene("s08-moon-laughs", 26, "moonlit-path", "push-in", [ch("ganesha", 0.3), ch("chandra", 0.7, y=0.45)],
          narration=["High up in the sky, Chandra, the Moon, was watching. And he laughed, and laughed, and laughed."],
          dialogue=[("chandra", "Ha ha ha! Look at that round belly, rolling on the road!"),
                    ("ganesha", "You're laughing at someone who fell? That's not kind at all!")],
          text=["🌕 The Moon LAUGHED"], light="night", target=(0.55, 0.45), sounds=(("chime", 0.5),)),
    scene("s09-the-curse", 26, "moonlit-path", "close-up", [ch("ganesha", 0.32, glow="#ffb25a"), ch("chandra", 0.7, y=0.45)],
          narration=["Ganesha was very upset."],
          dialogue=[("ganesha", "You are proud of your beauty, Moon. From now on, nobody will want to look at you!"),
                    ("kavi", "Uh oh. The Moon is in big trouble!")],
          text=["⚡ \"Nobody will look at you!\""], light="dusk", target=(0.5, 0.5), sounds=(("drum", 0.5), ("thump", 4.0))),
    scene("s10-sorry", 32, "moonlit-path", "push-in", [ch("ganesha", 0.32), ch("chandra-crescent", 0.7, "fade-in", y=0.45)],
          narration=["The Moon began to fade. He felt so sorry, and so did all the gods. They asked Ganesha to forgive him."],
          dialogue=[("chandra", "I'm sorry, Ganesha. I was proud and rude. Please forgive me."),
                    ("ganesha", "Because you said sorry, I will make the curse smaller. You will shrink and grow again every month. And only on my birthday, Ganesh Chaturthi, people should not look at you.")],
          text=["🙏 \"I'm sorry\"", "🌙 Shrink and grow every month"], light="night", particles="sparkles", sounds=(("sparkle", 6.0),)),
    scene("s10b-phases", 18, "moonlit-path", "pan-right", [ch("chandra-crescent", 0.3, y=0.4), ch("chandra", 0.72, y=0.4), ch("kavi", 0.5, "hop")],
          narration=["And that's the old story of why the Moon grows bigger and smaller, again and again, every month."],
          dialogue=[("kavi", "So THAT'S why Paati says don't look at the Moon on Ganesh Chaturthi!")],
          text=["🌒🌓🌔🌕"], light="night", sounds=(("sparkle", 2.0),)),
]
place = scene("s11-real-place", 30, "siddhivinayak", "push-in", [ch("kavi", 0.14)],
    narration=["And there's a real place where Ganesha's birthday is a giant celebration! Shree Siddhivinayak Temple in Mumbai, first built in 1801, with its shining gold dome.",
               "Every Ganesh Chaturthi, Mumbai fills with music, drums and beautiful Ganesha idols, and lots and lots of modaks!",
               "And by the way, the Moon really does change shape every month. Scientists call those the phases of the Moon."],
    text=["📍 Siddhivinayak Temple, Mumbai", "🥁 Ganesh Chaturthi", "🌙 Phases of the Moon"], light="golden",
    target=(0.5, 0.4), sounds=(("drum", 8.0), ("temple bell", 18.0)))
EPS.append(episode(12, "ganesha-moon", "2026-12-03",
    "Why don't we look at the Moon on Ganesh Chaturthi? The Moon laughs at Ganesha and says sorry",
    "On his birthday Ganesha eats lots of modaks; riding home on Mooshika at night, a snake startles the mouse and Ganesha falls. The Moon laughs at him. Ganesha curses the Moon; the Moon apologises and the curse is softened: he waxes and wanes, and people avoid looking at him only on Ganesh Chaturthi. Ends at Siddhivinayak Temple, Mumbai.",
    "Never laugh when someone falls; help them up. And when you make a mistake, say sorry.",
    {"ganesha": male("+8Hz", "-3%"), "chandra": male("+14Hz", "+5%")},
    "calm", ["kavi", "ganesha", "mooshika", "modak-plate", "snake", "chandra", "chandra-crescent"],
    head + story + [place] + tail,
    [{"scene": "s01-cold-open", "title": "Why not look at the Moon?"}, {"scene": "s03-kavi-room", "title": "Kavi's question"},
     {"scene": "s05-feast", "title": "Ganesha's birthday feast"}, {"scene": "s07-the-fall", "title": "The fall"},
     {"scene": "s08-moon-laughs", "title": "The Moon laughs"}, {"scene": "s09-the-curse", "title": "Ganesha's curse"},
     {"scene": "s10-sorry", "title": "The Moon says sorry"}, {"scene": "s11-real-place", "title": "Siddhivinayak, Mumbai"},
     {"scene": "s12-moral", "title": "Today's lesson"}],
    [short("ep12-short-1-moon-laughed", [("s07-the-fall", (0, 1)), ("s08-moon-laughs", (0, 2))], "The Moon LAUGHED at Ganesha 🌕",
           "The Moon laughed at Ganesha... big mistake 🌕 #shorts #viral",
           "Ganesha fell off his mouse after a big modak feast, and the Moon laughed at him. Big mistake! 🌕",
           ["ganesha and the moon", "ganesha moon story", "ganesh chaturthi story", "chandra curse"], 12, mc, "#Kathaverse #Ganesha #Moon"),
     short("ep12-short-2-dont-look", [("s03-kavi-room", (0, 1)), ("s10-sorry", (3, 4))], "Why NOT look at the Moon? 🌙",
           "Why don't we look at the Moon on Ganesh Chaturthi? 🌙 #shorts #viral",
           "On Ganesh Chaturthi, people don't look at the Moon. Here's the old story why! 🌙",
           ["ganesh chaturthi moon", "dont look at moon ganesh chaturthi", "ganesha curse moon", "ganpati story"], 12, mc, "#Kathaverse #GaneshChaturthi #Ganesha"),
     short("ep12-short-3-modaks", [("s05-feast", (0, 2)), ("s06-the-ride", (0, 1))], "How many modaks can Ganesha eat? 🍡",
           "How many modaks can Ganesha eat? 🍡 #shorts #viral",
           "It was Ganesha's birthday and everyone brought modaks. One, two, ten... a mountain of modaks! 🍡",
           ["ganesha modak", "ganesha birthday", "modak story", "ganpati bappa"], 12, mc, "#Kathaverse #Ganesha #Modak")],
    "Why We Don't Look at the Moon on Ganesh Chaturthi 🌙 | Ganesha and the Moon | Kathaverse Episode 12",
    {"background": "moonlit-path", "text": "THE MOON LAUGHED?! 🌕",
     "characters": [{"id": "ganesha", "x": 0.3, "height": 0.7, "bottom": 1.04}, {"id": "chandra", "x": 0.74, "height": 0.55, "bottom": 0.75}]},
    "Why don't people look at the Moon on Ganesh Chaturthi? 🌙",
    "In Episode 12 of Kathaverse, Kavi's magic diya takes him to Lord Ganesha's birthday feast, with a mountain of modaks! Riding home that night on his mouse Mooshika, Ganesha takes a tumble, and Chandra, the Moon, laughs at him. Ganesha is upset and curses the Moon. But when the Moon says sorry, Ganesha forgives him and softens the curse. Then we visit Siddhivinayak Temple in Mumbai.",
    "never laugh when someone falls; help them up. And when you make a mistake, say sorry.",
    "Shree Siddhivinayak Temple, Prabhadevi, Mumbai, Maharashtra.",
    "This is a simple retelling for children of a popular Ganesh Chaturthi legend about Ganesha and Chandra, found in Puranic and folk tellings. Versions differ across regions.",
    "#viral #Trending #Kathaverse #Ganesha #GaneshChaturthi #Moon #Siddhivinayak #IndianMythology #AnimatedStory",
    ["ganesha and the moon", "ganesh chaturthi story", "why not look at moon", "chandra and ganesha", "modak",
     "siddhivinayak", "ganpati bappa", "indian mythology for kids", "moral stories", "animated mythology"],
    [("Ganesh Chaturthi: tradition of not looking at the Moon; legend of the Moon mocking Ganesha after a fall and being cursed", "https://en.wikipedia.org/wiki/Ganesh_Chaturthi"),
     ("Ganesha's love of modaks; his mount the mouse", "https://en.wikipedia.org/wiki/Ganesha"),
     ("Shree Siddhivinayak Temple, Prabhadevi, Mumbai, originally built in 1801", "https://en.wikipedia.org/wiki/Shree_Siddhivinayak_Temple"),
     ("Lunar phases", "https://en.wikipedia.org/wiki/Lunar_phase")],
    ["The 'belly bursts and is tied with a snake' detail is left out; Ganesha just falls and the modaks spill.",
     "The episode says the waxing and waning is an old story and adds the real science (phases of the Moon).",
     "Ganesh Chaturthi itself is in Aug-Sep; this episode is evergreen and can also be re-promoted then."]))

# =====================================================================================  EPISODE 13
ms = MUSIC["shiva"][1]
head, tail = frame(13, "Markandeya, Forever Sixteen",
    ["Hi friends! Paati says there's a boy who will stay sixteen years old forever. Forever!",
     "How can anyone stay sixteen forever? Diya, show us!"], "Sixteen FOREVER? 🤔",
    "Om Namah Shivaya!",
    ["Markandeya didn't run away when he was scared. He held on to what he loved most, and he was saved.",
     "So when you're scared, be brave, hold on to love, and keep your faith. And remember, every day is a gift!"],
    "Hold on to love when you're scared",
    "temple-sanctum", [ch("shivalinga", 0.5, "fade-in", y=0.9, glow="#ffe08a")],
    ["A boy who hugged a Shivalinga, and stayed sixteen years old forever!", "Who was he?"],
    "The boy who stays 16 FOREVER 🔱")
story = [
    scene("s05-the-sage", 28, "kerala-forest", "drift", [ch("kavi", 0.12, "land"), ch("vyasa", 0.5)],
          narration=["Long ago, a sage named Mrikandu and his wife Marudvati prayed to Lord Shiva for a child. Shiva appeared and asked them a strange question."],
          dialogue=[("shiva", "Would you like a son who is very wise, but lives only sixteen years? Or a son who lives long, but is not wise?"),
                    ("narrator", "They chose the wise son.")],
          text=["🙏 A wise son"], light="golden", particles="dust", sounds=(("chime", 1.0),)),
    scene("s06-markandeya", 26, "kerala-forest", "push-in", [ch("markandeya", 0.45), ch("kavi", 0.78, "hop")],
          narration=["Their son was Markandeya. He was clever, kind, and loved Lord Shiva more than anything. Every day he prayed, and sang Shiva's name."],
          dialogue=[("markandeya", "Om Namah Shivaya. Om Namah Shivaya.")],
          text=["🔱 Om Namah Shivaya"], light="golden", particles="petals"),
    scene("s07-sixteen", 22, "temple-sanctum", "close-up", [ch("markandeya", 0.36), ch("shivalinga", 0.66, y=0.92)],
          narration=["On his sixteenth birthday, his parents were very sad. Markandeya knew why. So he went to the temple, sat by the Shivalinga, and prayed."],
          dialogue=[("markandeya", "Lord Shiva, I am not afraid. I am with you.")],
          text=["🎂 Sixteen today"], light="dusk", target=(0.5, 0.6), sounds=(("temple bell", 1.0),)),
    scene("s08-yama", 26, "temple-sanctum", "push-in", [ch("markandeya-hug", 0.44), ch("shivalinga", 0.56, y=0.92), ch("yama", 0.82, "enter-left")],
          narration=["Then Yama, the lord of time, arrived, holding his long rope."],
          dialogue=[("yama", "Markandeya, your sixteen years are over. Come with me."),
                    ("markandeya", "I will not let go of Lord Shiva!")],
          text=["⏳ Yama arrives"], light="dusk", target=(0.6, 0.55), sounds=(("wind", 0.5), ("drum", 3.0))),
    scene("s09-the-rope", 22, "temple-sanctum", "close-up", [ch("markandeya-hug", 0.44), ch("shivalinga", 0.56, y=0.92), ch("yama", 0.82)],
          narration=["Markandeya hugged the Shivalinga tight. Yama threw his rope... and it fell around Markandeya, and the Shivalinga too!"],
          dialogue=[("kavi", "Oh no! He threw it around Shiva's Linga!")],
          text=["😮 The rope!"], light="dusk", target=(0.55, 0.6), sounds=(("whoosh", 1.5), ("thump", 3.5))),
    scene("s10-shiva", 32, "temple-sanctum", "push-in", [ch("markandeya-hug", 0.36), ch("shiva", 0.6, "rise", glow="#ffe08a"), ch("yama", 0.86)],
          narration=["In a flash of light, Lord Shiva burst out of the Linga!"],
          dialogue=[("shiva", "Stop, Yama! This child came to me with love. He is under my protection."),
                    ("yama", "Forgive me, Lord. I will go."),
                    ("shiva", "Markandeya, you will stay sixteen forever, and you will never have to fear time again.")],
          text=["🔱 Shiva protects!", "✨ Sixteen forever"], light="divine", particles="sparkles",
          sounds=(("snap", 0.3), ("chime", 0.8), ("sparkle", 14.0))),
    scene("s10b-kalantaka", 16, "temple-sanctum", "close-up", [ch("markandeya", 0.4, glow="#fff3c0"), ch("kavi", 0.74, "hop")],
          narration=["That's why Shiva is also called Kalantaka, the one who is greater than time itself."],
          dialogue=[("kavi", "He saved his friend from time itself? Wow!")],
          text=["⏳ Kalantaka"], light="golden", particles="sparkles"),
]
place = scene("s11-real-place", 30, "thirukadaiyur", "push-in", [ch("kavi", 0.14)],
    narration=["And you can go there! Thirukadaiyur, in Tamil Nadu, near the sea. People believe this is where Shiva saved Markandeya, at the Amritaghateswarar and Abhirami temple.",
               "Here, families celebrate their grandparents' sixtieth and eightieth birthdays, praying for a long and happy life, just like Markandeya's."],
    text=["📍 Thirukadaiyur, Tamil Nadu", "🛕 Amritaghateswarar-Abhirami Temple", "🎂 60th and 80th birthdays"], light="golden",
    target=(0.5, 0.35), sounds=(("temple bell", 2.0), ("temple bell", 18.0)))
EPS.append(episode(13, "markandeya", "2026-12-03",
    "The boy who stayed sixteen forever: Markandeya, Yama and Lord Shiva",
    "Sage Mrikandu chooses a wise son with a 16-year life. On his 16th birthday Markandeya prays at the Shivalinga; Yama comes, Markandeya hugs the linga, Yama's noose falls around it, Shiva emerges, sends Yama away and grants Markandeya eternal youth at sixteen. Ends at Thirukadaiyur, where 60th/80th birthday rites are held.",
    "When you are scared, be brave, hold on to love and faith. Every day is a gift.",
    {"markandeya": male("+20Hz", "-3%"), "shiva": male("-10Hz", "-12%"), "yama": male("-20Hz", "-8%")},
    "shiva", ["kavi", "vyasa", "markandeya", "markandeya-hug", "shivalinga", "yama", "shiva"],
    head + story + [place] + tail,
    [{"scene": "s01-cold-open", "title": "Sixteen forever?"}, {"scene": "s03-kavi-room", "title": "Kavi's question"},
     {"scene": "s05-the-sage", "title": "A strange choice"}, {"scene": "s06-markandeya", "title": "Little Markandeya"},
     {"scene": "s07-sixteen", "title": "The sixteenth birthday"}, {"scene": "s08-yama", "title": "Yama arrives"},
     {"scene": "s10-shiva", "title": "Shiva protects"}, {"scene": "s11-real-place", "title": "Thirukadaiyur"},
     {"scene": "s12-moral", "title": "Today's lesson"}],
    [short("ep13-short-1-hug", [("s08-yama", (0, 2)), ("s09-the-rope", (0, 0)), ("s10-shiva", (0, 1))], "He hugged the Shivalinga and WON 🔱",
           "He hugged the Shivalinga... and Shiva appeared 🔱 #shorts #viral",
           "Yama came for 16-year-old Markandeya. He hugged the Shivalinga tight, and Lord Shiva burst out to protect him! 🔱",
           ["markandeya story", "shiva saves markandeya", "markandeya yama", "kalantaka"], 13, ms, "#Kathaverse #Shiva #Markandeya"),
     short("ep13-short-2-choice", [("s05-the-sage", (0, 2))], "Would YOU choose this? 🤔",
           "Wise but 16 years, or long life but not wise? 🤔 #shorts #viral",
           "Shiva gave a sage a hard choice: a very wise son who lives 16 years, or a long-lived son who isn't wise. Which would you pick? 🤔",
           ["markandeya birth", "shiva boon", "mrikandu", "would you rather"], 13, ms, "#Kathaverse #Shiva #Markandeya"),
     short("ep13-short-3-thirukadaiyur", [("s11-real-place", (0, 1))], "The temple for 60th birthdays 🎂",
           "The temple where grandparents celebrate 60th birthdays 🎂 #shorts #viral",
           "In Thirukadaiyur, Tamil Nadu, families celebrate 60th and 80th birthdays, where Shiva is believed to have saved Markandeya. 🎂",
           ["thirukadaiyur", "abhirami temple", "amritaghateswarar", "shashtiabdapurthi", "tamil nadu temples"], 13, ms, "#Kathaverse #Thirukadaiyur #Shiva")],
    "The Boy Who Stays 16 Forever! 🔱 | Markandeya and Lord Shiva | Kathaverse Episode 13",
    {"background": "temple-sanctum", "text": "SIXTEEN FOREVER?! 🔱",
     "characters": [{"id": "markandeya-hug", "x": 0.3, "height": 0.55, "bottom": 1.0}, {"id": "shiva", "x": 0.72, "height": 0.7, "bottom": 1.04}]},
    "A boy who will stay sixteen years old forever! 🔱",
    "In Episode 13 of Kathaverse, Kavi's magic diya takes him to young Markandeya, a wise boy who loves Lord Shiva. On his sixteenth birthday, Yama, the lord of time, comes for him. Markandeya hugs the Shivalinga and won't let go, and Lord Shiva bursts out to protect him. Then we visit Thirukadaiyur in Tamil Nadu, where families still celebrate 60th and 80th birthdays.",
    "when you're scared, be brave and hold on to love and faith. Every day is a gift.",
    "Thirukadaiyur, Mayiladuthurai district, Tamil Nadu: Amritaghateswarar-Abhirami Temple.",
    "This is a simple, gentle retelling for children of the Markandeya story from the Puranas. Versions differ across regions.",
    "#viral #Trending #Kathaverse #Shiva #Markandeya #Thirukadaiyur #OmNamahShivaya #IndianMythology #AnimatedStory",
    ["markandeya story", "markandeya and shiva", "shiva and yama", "kalantaka", "thirukadaiyur", "abhirami temple",
     "om namah shivaya", "indian mythology for kids", "moral stories", "animated mythology"],
    [("Markandeya: son of Mrikandu and Marudvati, destined to die at 16, embraced the linga; Shiva defeated Yama and granted him eternal life", "https://en.wikipedia.org/wiki/Markandeya"),
     ("Shiva as Kalantaka / Kalari, conqueror of time and death, saving Markandeya", "https://en.wikipedia.org/wiki/Kalantaka"),
     ("Amritaghateswarar-Abhirami Temple, Thirukkadaiyur, Mayiladuthurai district; site of the Markandeya legend; 60th/80th birthday ceremonies", "https://en.wikipedia.org/wiki/Amritaghateswarar-Abhirami_Temple,_Thirukkadaiyur")],
    ["Death is never named for kids: Yama is 'the lord of time' and the sixteen years are 'over'.",
     "Shiva's kick of Yama is softened to 'Stop, Yama!' and Yama leaves.",
     "Sage Mrikandu reuses the Vyasa art; Shiva reuses the seated Shiva art with the 'rise' motion."]))

# =====================================================================================  EPISODE 14
head, tail = frame(14, "Krishna and Sudama",
    ["Hi friends! My best friend gave me half of his lunch today. It was only a little bit, but it made me so happy!",
     "Paati says Lord Krishna had a friend who gave him a tiny gift too. Diya, show us!"], "A tiny gift for a king? 🎁",
    "Jai Shri Krishna!",
    ["Sudama only had a little rice to give. But Krishna loved it, because it was given with love.",
     "So a gift's size doesn't matter, love does! And never forget your true friends, rich or poor."],
    "Gifts given with love are the biggest",
    "dwarka-palace", [ch("rice-bundle", 0.5, "fade-in", y=0.75, glow="#ffe08a")],
    ["A king with a golden palace, and his best gift ever was a handful of rice!", "Who gave it to him?"],
    "The king's BEST gift: some rice? 🍚")
story = [
    scene("s05-friends", 24, "vrindavan-village", "drift", [ch("kavi", 0.12, "land"), ch("sudama-young", 0.42), ch("krishna", 0.66)],
          narration=["Long ago, when Krishna was a boy, he studied at the school of the guru Sandipani in Ujjain. His best friend there was a poor, gentle boy named Sudama."],
          dialogue=[("krishna", "Sudama, we'll always be friends, won't we?"),
                    ("sudama-young", "Always, Krishna!")],
          text=["🤝 Best friends"], light="golden", particles="dust", sounds=(("birds", 1.0),)),
    scene("s06-poor-home", 26, "sudama-hut", "push-in", [ch("sudama", 0.5)],
          narration=["Years passed. Krishna became the king of Dwarka. But Sudama stayed very, very poor. Some days his family had nothing to eat."],
          dialogue=[("sudama", "Krishna is a king now. Would he even remember me?")],
          text=["🏚️ Sudama's little hut"], light="dawn"),
    scene("s07-gift", 24, "sudama-hut", "close-up", [ch("sudama", 0.42), ch("rice-bundle", 0.6, y=0.84)],
          narration=["His wife said, go and see your friend. But Sudama didn't want to go empty-handed. All they had was a little poha, flattened rice. So she tied a handful in an old cloth."],
          dialogue=[("sudama", "It's so small, for a king. But it's all we have.")],
          text=["🍚 A handful of poha"], light="dawn", target=(0.5, 0.65)),
    scene("s08-dwarka", 30, "dwarka-palace", "push-in", [ch("sudama", 0.3), ch("krishna-sarathi", 0.66, "enter-left")],
          narration=["Sudama walked all the way to golden Dwarka. When Krishna heard his old friend was at the gate, he jumped up and ran out barefoot!"],
          dialogue=[("krishna-sarathi", "Sudama! My dear friend!"),
                    ("kavi", "The king ran to hug him!")],
          text=["🏰 Golden Dwarka", "🤗 \"My dear friend!\""], light="golden", particles="petals", sounds=(("whoosh", 1.0), ("chime", 5.0))),
    scene("s09-washing-feet", 24, "dwarka-palace", "close-up", [ch("sudama", 0.4), ch("krishna-sarathi", 0.62)],
          narration=["Krishna sat Sudama on his own throne. He washed his tired feet, and gave him food, and they laughed about their school days."],
          dialogue=[("krishna-sarathi", "Did you bring something for me, Sudama?")],
          text=["💛 Treated like a king"], light="golden", target=(0.5, 0.55)),
    scene("s10-the-rice", 30, "dwarka-palace", "push-in", [ch("sudama", 0.38), ch("rice-bundle", 0.5, y=0.78, glow="#ffe08a"), ch("krishna-sarathi", 0.64)],
          narration=["Sudama was shy, and hid the little bundle. But Krishna gently took it, opened it, and ate a handful of the rice."],
          dialogue=[("krishna-sarathi", "Mmm! This is the tastiest food I've ever eaten, because it was given with love!"),
                    ("narrator", "Sudama was so happy, he forgot to ask Krishna for anything at all.")],
          text=["🍚 \"The tastiest food ever!\""], light="divine", particles="sparkles", sounds=(("sparkle", 3.0),)),
    scene("s10b-home", 22, "pandalam-palace", "pan-right", [ch("sudama-rich", 0.4, glow="#ffe08a"), ch("kavi", 0.7, "hop")],
          narration=["When Sudama walked home, he couldn't find his little hut! In its place was a beautiful house, and his family had plenty of food. Krishna had quietly given him everything, without being asked."],
          dialogue=[("kavi", "Krishna knew what his friend needed, without him even saying it!")],
          text=["🏡 A surprise at home"], light="golden", particles="petals", sounds=(("chime", 1.0),)),
]
place = scene("s11-real-place", 30, "sudama-mandir", "push-in", [ch("kavi", 0.14)],
    narration=["And you can go there! Porbandar, by the sea in Gujarat, is believed to be Sudama's hometown. It has a temple just for him, the Sudama Mandir, where pigeons gather in the courtyard.",
               "And far away in Kerala, at the Guruvayur temple, there's a special day called Kuchela Dinam, in the month of Dhanu, around December. Devotees bring poha to Krishna, just like Sudama!"],
    text=["📍 Sudama Mandir, Porbandar, Gujarat", "🍚 Kuchela Dinam, Guruvayur"], light="golden",
    target=(0.5, 0.4), sounds=(("birds", 2.0), ("temple bell", 18.0)))
EPS.append(episode(14, "krishna-sudama", "2026-12-03",
    "Krishna's best gift was a handful of rice: the friendship of Krishna and Sudama",
    "Poor Sudama, Krishna's school friend from Sandipani's ashram, walks to Dwarka with a handful of flattened rice. Krishna runs out to hug him, washes his feet, and eats the rice with joy. Sudama forgets to ask for anything and returns to find his hut replaced by a house. Ends at Sudama Mandir, Porbandar, and Kuchela Dinam at Guruvayur.",
    "The size of a gift doesn't matter, the love does. Never forget your true friends, rich or poor.",
    {"krishna-sarathi": male("+4Hz", "-3%"), "krishna": male("+28Hz", "+0%"), "sudama": male("-4Hz", "-8%"), "sudama-young": male("+22Hz", "-5%"), "sudama-rich": male("-4Hz", "-8%")},
    "calm", ["kavi", "krishna", "sudama-young", "krishna-sarathi", "sudama", "sudama-rich", "rice-bundle"],
    head + story + [place] + tail,
    [{"scene": "s01-cold-open", "title": "A king's best gift"}, {"scene": "s03-kavi-room", "title": "Kavi's question"},
     {"scene": "s05-friends", "title": "Best friends at school"}, {"scene": "s06-poor-home", "title": "Sudama's little hut"},
     {"scene": "s08-dwarka", "title": "Golden Dwarka"}, {"scene": "s10-the-rice", "title": "The handful of rice"},
     {"scene": "s10b-home", "title": "A surprise at home"}, {"scene": "s11-real-place", "title": "Porbandar and Guruvayur"},
     {"scene": "s12-moral", "title": "Today's lesson"}],
    [short("ep14-short-1-rice", [("s10-the-rice", (0, 2))], "A king's BEST gift: some rice? 🍚",
           "Krishna's favourite gift was a handful of rice 🍚 #shorts #viral",
           "Sudama was too poor to bring a real gift, just a little poha. Krishna said it was the tastiest food he'd ever eaten! 🍚",
           ["krishna sudama", "sudama poha", "krishna and sudama story", "friendship story"], 14, mc, "#Kathaverse #Krishna #Sudama"),
     short("ep14-short-2-ran-barefoot", [("s08-dwarka", (0, 2)), ("s09-washing-feet", (0, 0))], "The KING ran out barefoot 🤗",
           "The king ran out barefoot to hug his poor friend 🤗 #shorts #viral",
           "When Krishna heard his poor school friend Sudama was at the gate, he ran out barefoot to hug him! 🤗",
           ["krishna friendship", "sudama dwarka", "true friendship", "krishna stories for kids"], 14, mc, "#Kathaverse #Krishna #Friendship"),
     short("ep14-short-3-porbandar", [("s11-real-place", (0, 1))], "A temple for Krishna's best friend 📍",
           "There's a temple just for Krishna's best friend 📍 Porbandar #shorts #viral",
           "In Porbandar, Gujarat, the Sudama Mandir honours Krishna's poor but loving friend. And at Guruvayur, Kuchela Dinam! 📍",
           ["sudama mandir", "porbandar", "kuchela dinam", "guruvayur", "gujarat temples"], 14, mc, "#Kathaverse #Porbandar #Sudama")],
    "Krishna's Best Gift Was a Handful of Rice! 🍚 | Krishna and Sudama | Kathaverse Episode 14",
    {"background": "dwarka-palace", "text": "BEST GIFT EVER?! 🍚",
     "characters": [{"id": "sudama", "x": 0.28, "height": 0.62, "bottom": 1.02}, {"id": "krishna-sarathi", "x": 0.72, "height": 0.7, "bottom": 1.04}]},
    "A king with a golden palace... and his favourite gift was a handful of rice! 🍚",
    "In Episode 14 of Kathaverse, Kavi's magic diya takes him to Sudama, Lord Krishna's poor but kind school friend. Sudama walks all the way to golden Dwarka with only a little poha as a gift. Krishna runs out barefoot to hug him, and eats the rice with joy, saying it's the tastiest food ever. Then we visit Sudama Mandir in Porbandar, and learn about Kuchela Dinam at Guruvayur.",
    "the size of a gift doesn't matter, the love does. Never forget your true friends.",
    "Sudama Mandir, Porbandar, Gujarat. Guruvayur Sri Krishna Temple, Thrissur district, Kerala (Kuchela Dinam).",
    "This is a simple retelling for children of the story of Krishna and Sudama (Kuchela) from the Bhagavata Purana. Versions differ across regions.",
    "#viral #Trending #Kathaverse #Krishna #Sudama #Friendship #Porbandar #IndianMythology #AnimatedStory",
    ["krishna and sudama", "sudama story", "kuchela", "krishna friendship", "poha", "porbandar", "sudama mandir",
     "kuchela dinam", "indian mythology for kids", "moral stories", "animated mythology"],
    [("Sudama (Kuchela): Krishna's childhood friend at Sandipani's ashram; brings flattened rice to Dwarka; Krishna welcomes him and grants him wealth", "https://en.wikipedia.org/wiki/Sudama"),
     ("Sandipani's ashram in Ujjain, where Krishna studied", "https://en.wikipedia.org/wiki/Sandipani"),
     ("Sudama Mandir in Porbandar, Gujarat", "https://en.wikipedia.org/wiki/Porbandar"),
     ("Kuchela Dinam at Guruvayur: devotees offer aval (beaten rice) in the month of Dhanu", "https://en.wikipedia.org/wiki/Kuchela_dinam")],
    ["Adult Krishna reuses the krishna-sarathi art from Episode 7; the school scene uses little Krishna from Episode 5 and a new young Sudama. Sudama's new house reuses the Pandalam palace background.",
     "Check the Kuchela Dinam detail against the Guruvayur source before approving; it is a good December hook if it holds.",
     "Sudama's hometown as Porbandar is a tradition; the line says 'is believed to be'."]))


def main():
    root = Path(".")
    m = json.loads((root / "manifest.json").read_text())
    new_chars = {
        "prahlada": 0.4, "hiranyakashipu": 0.68, "narasimha": 0.66, "pillar": 0.62, "pillar-cracked": 0.62,
        "dhruva": 0.4, "dhruva-praying": 0.4, "queen-suruchi": 0.6, "vishnu": 0.64,
        "markandeya": 0.48, "markandeya-hug": 0.48, "yama": 0.68, "shivalinga": 0.28,
        "modak-plate": 0.12, "snake": 0.08, "chandra": 0.34, "chandra-crescent": 0.34,
        "sudama": 0.58, "sudama-rich": 0.58, "sudama-young": 0.42, "rice-bundle": 0.1,
    }
    kinds = {"pillar": "object", "pillar-cracked": "object", "shivalinga": "object", "modak-plate": "prop", "snake": "prop",
             "chandra": "prop", "chandra-crescent": "prop", "rice-bundle": "prop"}
    for cid, h in new_chars.items():
        m["characters"][cid] = {"svg": f"characters/{cid}.svg", "height": h, "kind": kinds.get(cid, "standing")}
    grounds = {"demon-palace": 0.86, "ahobilam-hills": 0.93, "pole-star-sky": 0.95, "moonlit-path": 0.93, "siddhivinayak": 0.92,
               "temple-sanctum": 0.88, "thirukadaiyur": 0.9, "dwarka-palace": 0.9, "sudama-hut": 0.9, "sudama-mandir": 0.92}
    for b, g in grounds.items():
        m["backgrounds"][b] = {"svg": f"backgrounds/{b}.svg", "ground": g}
    (root / "manifest.json").write_text(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
    for ep in EPS:
        (root / "episodes" / f"{ep['id']}.json").write_text(json.dumps(ep, indent=2, ensure_ascii=False) + "\n")
        print("wrote", ep["id"], sum(s["duration"] for s in ep["scenes"]), "s planned")


if __name__ == "__main__":
    main()
