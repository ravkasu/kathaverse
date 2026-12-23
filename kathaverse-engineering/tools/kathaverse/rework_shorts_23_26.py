"""20 Dec 2026: rework the Shorts of Ep 23-26 for the new full-bleed layout.

Two Shorts per episode instead of three: each opens on its most dramatic line (a cold open),
with a question as the hook. The dropped Short is kept under "extra_shorts" (not rendered).
Run from kathaverse-engineering/:  python tools/kathaverse/rework_shorts_23_26.py
"""
import json
from pathlib import Path

EP = Path("channels/kathaverse/episodes")
MUSIC = "🎵 Music: original score by Kathaverse Studio (made for this channel, free of third-party rights)"

NEW = {
    "ep23-parvati-shiva-wedding": ([
        {"id": "ep23-short-1-test",
         "parts": [{"scene": "s08-stranger", "lines": [1, 2]}, {"scene": "s10-reveal", "lines": [0, 2]}],
         "hook": "Who insulted Shiva to her FACE? 😮",
         "title": "He insulted Shiva to her face... then he started to GLOW 😮 Parvati",
         "description": "A stranger told Parvati that Shiva wasn't good enough for her. She didn't move. Then the stranger began to glow... 😮\n\n▶ Full story: Kathaverse Episode 23 on our channel.\n" + MUSIC + "\n\n#Kathaverse #Parvati #Shiva #Shorts",
         "tags": ["parvati shiva story", "parvati tapas", "shiva parvati marriage", "shiva test parvati", "hindu mythology", "kathaverse", "shorts"]},
        {"id": "ep23-short-3-fire",
         "parts": [{"scene": "s11-real-place", "lines": [0, 1]}],
         "hook": "A fire burning for THREE ages? 🔥",
         "title": "This fire has burned since Shiva's wedding? 🔥 Triyuginarayan",
         "description": "At Triyuginarayan near Kedarnath, a fire has been kept burning since Shiva and Parvati's wedding, people say, through three great ages. 🔥\n\n▶ Full story: Kathaverse Episode 23 on our channel.\n" + MUSIC + "\n\n#Kathaverse #Triyuginarayan #Kedarnath #Shorts",
         "tags": ["triyuginarayan temple", "akhand dhuni", "shiva parvati wedding place", "kedarnath", "uttarakhand temples", "kathaverse", "shorts"]},
    ], ["ep23-short-2-aparna"]),
    "ep24-shravan-kumar": ([
        {"id": "ep24-short-2-look",
         "parts": [{"scene": "s09-arrow", "lines": [0, 1]}, {"scene": "s10-sorry", "lines": [0, 1]}],
         "hook": "Why did the king shoot WITHOUT looking? 🏹",
         "title": "The arrow that changed the Ramayana 🏹 King Dasharatha and Shravan Kumar",
         "description": "Young King Dasharatha could hit a target just by its sound. One night he shot without looking... and it wasn't a deer. 🏹\n\n▶ Full story: Kathaverse Episode 24 on our channel.\n" + MUSIC + "\n\n#Kathaverse #ShravanKumar #Dasharatha #Shorts",
         "tags": ["shravan kumar story", "dasharatha shravan kumar", "shabdabhedi baan", "ramayana stories", "kathaverse", "shorts"]},
        {"id": "ep24-short-1-kavad",
         "parts": [{"scene": "s07-kavad", "lines": [2, 2]}, {"scene": "s07-kavad", "lines": [0, 1]}],
         "hook": "Could YOU carry your parents across India? 🧺",
         "title": "He carried his blind parents across India on his shoulders 🧺 Shravan Kumar",
         "description": "Shravan Kumar put his blind parents in two baskets on a bamboo pole and carried them to every holy place they wished to see. 🧺\n\n▶ Full story: Kathaverse Episode 24 on our channel.\n" + MUSIC + "\n\n#Kathaverse #ShravanKumar #Shorts",
         "tags": ["shravan kumar", "shravan kumar kavad", "story of shravan kumar", "respect parents story", "kathaverse", "shorts"]},
    ], ["ep24-short-3-place"]),
    "ep25-andal-garland": ([
        {"id": "ep25-short-1-garland",
         "parts": [{"scene": "s07-garland", "lines": [1, 2]}, {"scene": "s09-dream", "lines": [0, 2]}],
         "hook": "Why did God want HER garland? 🌸",
         "title": "She wore God's garland first... and God wanted only that one 🌸 Andal",
         "description": "Every day Kodhai secretly wore the temple garland first. When her father found out, Lord Vishnu came in a dream with a surprise. 🌸\n\n▶ Full story: Kathaverse Episode 25 on our channel.\n" + MUSIC + "\n\n#Kathaverse #Andal #Margazhi #Shorts",
         "tags": ["andal story", "andal garland", "soodikodutha sudarkodi", "srivilliputhur andal", "margazhi", "kathaverse", "shorts"]},
        {"id": "ep25-short-2-tiruppavai",
         "parts": [{"scene": "s10b-songs", "lines": [2, 3]}, {"scene": "s10b-songs", "lines": [0, 1]}],
         "hook": "Who wrote the songs of Margazhi? 🎶",
         "title": "The girl who wrote the Tiruppavai, sung every Margazhi morning 🎶 Andal",
         "description": "Thirty songs, one for each morning of Margazhi, written by a young girl over 1,000 years ago. They are still sung today. 🎶\n\n▶ Full story: Kathaverse Episode 25 on our channel.\n" + MUSIC + "\n\n#Kathaverse #Tiruppavai #Margazhi #Andal #Shorts",
         "tags": ["tiruppavai", "margazhi", "andal tiruppavai", "margazhi month", "andal", "kathaverse", "shorts"]},
    ], ["ep25-short-3-temple"]),
    "ep26-gajendra-moksha": ([
        {"id": "ep26-short-1-help",
         "parts": [{"scene": "s09-lotus", "lines": [1, 2]}, {"scene": "s10-vishnu", "lines": [0, 1]}],
         "hook": "Who saved the elephant from the crocodile? 🐘",
         "title": "The elephant who called Vishnu for help 🐘 Gajendra Moksha",
         "description": "Stuck in a crocodile's jaws, the elephant king Gajendra held up one lotus and called to Vishnu. And Vishnu came running! 🪷\n\n▶ Full story: Kathaverse Episode 26 on our channel.\n" + MUSIC + "\n\n#Kathaverse #GajendraMoksha #Vishnu #Shorts",
         "tags": ["gajendra moksha", "gajendra moksha story", "elephant and crocodile story", "vishnu stories", "bhagavatam stories", "kathaverse", "shorts"]},
        {"id": "ep26-short-2-crocodile",
         "parts": [{"scene": "s10c-free", "lines": [0, 2]}],
         "hook": "Was the crocodile REALLY a crocodile? 😮",
         "title": "The crocodile wasn't really a crocodile 😮 Gajendra Moksha",
         "description": "The crocodile that caught Gajendra was really Huhu, a heavenly musician under a curse. Vishnu set him free too! 🎶\n\n▶ Full story: Kathaverse Episode 26 on our channel.\n" + MUSIC + "\n\n#Kathaverse #GajendraMoksha #Gandharva #Shorts",
         "tags": ["huhu gandharva", "gajendra moksha crocodile", "vishnu chakra", "bhagavata purana", "kathaverse", "shorts"]},
    ], ["ep26-short-3-place"]),
}

for ep_id, (shorts, dropped) in NEW.items():
    path = EP / f"{ep_id}.json"
    ep = json.loads(path.read_text())
    old = {s["id"]: s for s in ep["shorts"] + ep.get("extra_shorts", [])}
    ep["extra_shorts"] = [old[i] for i in dropped if i in old]
    ep["shorts"] = shorts
    path.write_text(json.dumps(ep, indent=2, ensure_ascii=False) + "\n")
    print(f"{ep_id}: {len(shorts)} Shorts, {len(ep['extra_shorts'])} kept aside")
