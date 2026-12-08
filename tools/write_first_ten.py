"""One-off: writes the episode.json files for Days 1-10 (kept for history; edit the JSON files directly now)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EP = ROOT / "content" / "episodes"


def L(who, say, **kw):
    return {"who": who, "say": say, **kw}


def A(act, **kw):
    return {"act": act, **kw}


def bill(amount, items, **kw):
    return {"name": "bill", "slot": "bill", "amount": amount, "items": items, **kw}


episodes = []

# ------------------------------------------------------------------ Day 1
episodes.append({
    "id": "ep001_free_wifi_bill", "day": 1, "slot": "Thu 10 Dec, 7:00 PM IST", "series": "बिल फाड़",
    "title": "बिल फाड़ | Free Wi-Fi ka bill ₹1,880 😭",
    "premise": "Bablu wants the café's free Wi-Fi; the password only comes printed on a bill, so Bholu orders the whole menu.",
    "payoff": "After ₹1,840, the counter guy says the Wi-Fi is down today. Bholu orders one more plate.",
    "hypothesis": "A rupee counter that keeps jumping (₹0 → ₹1,880) holds attention and the hook text promises the number.",
    "hook_text": "फ्री वाई-फाई = ₹1,880 ??",
    "description": "फ्री वाई-फाई के चक्कर में बबलू का बिल फट गया। भोलू ने मेन्यू ख़त्म कर दिया।",
    "pinned_comment": "फ्री वाई-फाई के लिए तुमने सबसे ज़्यादा कितना खर्चा किया है? 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "chill_bounce",
    "scenes": [{
        "set": "cafe", "table": "wood",
        "beats": [
            L("bablu", "भाई! यहाँ फ्री वाई-फाई है!", emo="happy", emote="sparkle", fx=["zoom"],
              props=[{"name": "wifi", "slot": "center"}], sfx=[["bablu_sting", 0, 0.45], ["whoosh", 0, 0.5]]),
            L("guddu", "नीचे छोटे में लिखा है... शर्तें लागू।", emote="question", sfx=[["ding", 0.2, 0.4]]),
            L("bablu", "शर्तें अमीरों के लिए हैं। भैया, पासवर्ड?", emo="smug"),
            L("bhaiya", "पासवर्ड बिल पे छप के आता है।", sfx=[["printer", 0.3, 0.5]]),
            L("bablu", "भोलू, सबसे सस्ता कुछ मँगा।", emo="point", react={"bholu": "happy"}),
            L("bholu", "एक समोसा।", emo="happy", shot="wide", props=[bill(40, ["समोसा ₹40"])], sfx=[["kaching", 0.4, 0.6]], pause=0.1),
            L("bholu", "एक सैंडविच।", emo="happy", shot="wide", props=[bill(190, ["समोसा ₹40", "सैंडविच ₹150"])],
              react={"guddu": "shock"}, sfx=[["kaching", 0.3, 0.6]], pause=0.1),
            L("bholu", "दो कोल्ड कॉफ़ी।", emo="happy", shot="wide", props=[bill(430, ["समोसा ₹40", "सैंडविच ₹150", "कोल्ड कॉफ़ी ×2 ₹240"])],
              react={"bablu": "shock"}, emote={"bablu": "sweat"}, sfx=[["kaching", 0.3, 0.6]], pause=0.1),
            L("bholu", "और मेन्यू में जो भी बचा है।", emo="eat", shot="wide",
              props=[bill(1840, ["समोसा ₹40", "सैंडविच ₹150", "कोल्ड कॉफ़ी ×2 ₹240", "पूरा मेन्यू ₹1,410"])],
              react={"bablu": "shock", "guddu": "shock"}, fx=["shake"], sfx=[["drumroll", 0.0, 0.7]]),
            L("guddu", "वाई-फाई के लिए अठारह सौ चालीस रुपये।", emote="anger", sfx=[["guddu_calc", 0.1, 0.6]]),
            L("bablu", "कोई बात नहीं। पासवर्ड तो मिलेगा ना!", emo="sad", emote="tears"),
            L("bhaiya", "हाँ... वैसे वाई-फाई आज बंद है।", music_cut=True, pause=0.5, sfx=[["crickets", 0.9, 0.5]]),
            A(1.0, shot="wide", react_all="shock", fx=["zoom", "shake"], music_cut=True, text="बंद ???", sfx=[["record_scratch", 0, 0.7]]),
            L("bholu", "कोई नहीं भैया... एक प्लेट और लगा दो।", emo="happy", emote="heart", shot="wide",
              props=[bill(1880, ["...", "पूरा मेन्यू ₹1,410", "एक प्लेट और ₹40"])],
              react={"bablu": "sad", "guddu": "facepalm"}, sfx=[["bholu_boing", 1.6, 0.6], ["sad_trombone", 1.9, 0.45]], pause=0.5),
        ]}],
})

# ------------------------------------------------------------------ Day 2
episodes.append({
    "id": "ep002_uppercase", "day": 2, "slot": "Fri 11 Dec, 7:00 PM IST", "series": "10 सेकंड बकचोदी",
    "title": "Password mein UPPERCASE chahiye 😭 | Bholu ne kya kiya",
    "premise": "A password needs an uppercase letter; Bholu puts a giant cardboard B on top of the phone.",
    "payoff": "Told it means 'capital letter', Bholu offers to type Delhi.",
    "hypothesis": "One literal-take visual gag under 15 seconds loops and gets rewatches.",
    "hook_text": "UPPERCASE = ???",
    "description": "पासवर्ड को अपरकेस चाहिए था। भोलू ने अपर-केस दे दिया।",
    "pinned_comment": "तुम्हारा सबसे अजीब पासवर्ड कौन सा था? (असली मत लिखना 😂) 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "sneaky", "tail": 0.3,
    "scenes": [{
        "set": "room", "table": "wood",
        "beats": [
            L("bablu", "पासवर्ड में अपरकेस चाहिए!", emo="angry", props=[{"name": "phone", "slot": "center"}], fx=["zoom"],
              sfx=[["notification", 0, 0.5]]),
            L("bholu", "अपर... मतलब ऊपर?", emo="confused"),
            A(0.9, shot="wide", props=[{"name": "phone", "slot": "center"}, {"name": "letter_b", "slot": "top", "size": 300}],
              react={"bholu": "happy", "bablu": "shock"}, sfx=[["slide_up", 0, 0.6], ["boing", 0.6, 0.6]]),
            L("bholu", "लो! B फ़ोन के ऊपर। अपर-केस!", emo="happy", emote="sparkle"),
            L("guddu", "भाई... कैपिटल लेटर।", emo="facepalm", emote="anger"),
            L("bholu", "कैपिटल? तो दिल्ली टाइप कर दूँ?", emo="confused", react={"bablu": "shock", "guddu": "shock"},
              fx=["zoom"], sfx=[["record_scratch", 2.0, 0.6]], pause=0.4),
        ]}],
})

# ------------------------------------------------------------------ Day 3
episodes.append({
    "id": "ep003_haunted_pg", "day": 3, "slot": "Sat 12 Dec, 7:00 PM IST", "series": "भूत बंगला",
    "title": "भूत बंगला | ₹500 ka PG… roommate BHOOT nikla 👻😂",
    "premise": "The trio rent a ₹500 PG; the 'extra tenant' is a ghost. The trio treat him like a roommate who owes rent.",
    "payoff": "The ghost leaves because the trio are scarier than ghosts.",
    "hypothesis": "Horror-comedy with a reversal (ghost loses to desi logic) was the strongest theme in the competitor scan.",
    "hook_text": "₹500 का PG 👻",
    "description": "पाँच सौ रुपये का पीजी। किरायेदार: तीन दोस्त और एक भूत। भागा कौन?",
    "pinned_comment": "तुम्हारे PG/हॉस्टल का सबसे डरावना रूममेट कौन था? 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "spooky",
    "scenes": [
        {"set": "haunted", "beats": [
            L("bablu", "पाँच सौ रुपये में पूरा पीजी! लॉटरी लग गई।", emo="happy", emote="money", fx=["zoom"],
              sfx=[["bablu_sting", 0, 0.45], ["thunder", 0.2, 0.4]]),
            L("guddu", "इतना सस्ता क्यों है?", emote="question"),
            L("bablu", "मालिक बोला... एक एक्स्ट्रा किरायेदार है।", emo="smug", fx=["flash"], sfx=[["thunder", 1.6, 0.7]]),
        ]},
        {"set": "haunted", "cast": ["bablu", "guddu", "bholu", "bhoot"], "beats": [
            A(1.2, shot="wide", react_all="shock", fx=["shake"], sfx=[["ghost_wooo", 0, 0.8], ["shock_sting", 0.4, 0.6]]),
            L("bhoot", "ये मेरा कमरा है। निकलो यहाँ से!", emo="angry", fx=["zoom"]),
            L("bholu", "अरे वाह! आप भी यहीं रहते हो? किराया शेयर करेंगे!", emo="happy", emote="heart"),
            L("bhoot", "भूत किराया नहीं देते।", emo="confused"),
            L("guddu", "पर रात भर लाइट आप ही जलाते-बुझाते हो।", sfx=[["guddu_calc", 0.4, 0.6]]),
            L("guddu", "बिजली का बिल... आधा आपका।", props=[bill(250, ["बिजली (भूत) ₹250"])], shot="wide", sfx=[["kaching", 0.6, 0.6]]),
            L("bhoot", "मैं भूत हूँ, एटीएम नहीं!", emo="shock", fx=["shake"], sfx=[["boing", 0.8, 0.6]]),
            L("bablu", "रूममेट है तो बर्तन भी धोएगा।", emo="point"),
            L("bholu", "और मेरे पैर भी दबाएगा।", emo="happy"),
            L("bhoot", "मैं जा रहा हूँ... तुम लोग भूत से भी ज़्यादा डरावने हो!", emo="sad", emote="tears", music_cut=True,
              sfx=[["whoosh", 2.4, 0.7], ["slide_down", 2.4, 0.5]], pause=0.3),
        ]},
        {"set": "haunted", "cast": ["bablu", "guddu", "bholu"], "beats": [
            L("bablu", "देखा? प्लान मेरा, टेंशन तुम लो।", emo="smug", emote="sparkle", shot="wide", react={"guddu": "facepalm"},
              sfx=[["punchline_pop", 1.8, 0.6]], pause=0.4),
        ]},
    ],
})

# ------------------------------------------------------------------ Day 4
episodes.append({
    "id": "ep004_mummy_5_minute", "day": 4, "slot": "Sun 13 Dec, 7:00 PM IST", "series": "घर वाले",
    "title": "Mummy ke '5 minute' 😭⏰ | घर वाले",
    "premise": "Bablu says he'll be out in 5 minutes; mummy keeps adding errands while his friends wait.",
    "payoff": "When he finally arrives, Bholu has to leave because his mummy called.",
    "hypothesis": "A universally shared family moment drives shares and comments.",
    "hook_text": "मम्मी के 5 मिनट ⏰",
    "description": "बबलू ने बोला 5 मिनट। मम्मी ने बोला... बस एक काम और।",
    "pinned_comment": "मम्मी का सबसे लंबा '5 मिनट' कितने का था? 👇",
    "cast": ["bablu"], "music": "chill_bounce",
    "scenes": [
        {"set": "room", "cast": ["bablu"], "beats": [
            L("bablu", "बस पाँच मिनट में आ रहा हूँ!", emo="happy", props=[{"name": "phone", "slot": "center"}], fx=["zoom"],
              sfx=[["bablu_sting", 0, 0.4]]),
            L("mummy", "बबलू! जाने से पहले दूध ले आना।", sfx=[["door_knock", 0, 0.5]]),
            {"card": "10 मिनट बाद...", "act": 0.9, "sfx": [["whoosh", 0, 0.5], ["tick_tock", 0.1, 0.4]]},
            L("mummy", "और आते-आते धनिया भी।", react={"bablu": "sad"}),
            {"card": "40 मिनट बाद...", "act": 0.9, "sfx": [["whoosh", 0, 0.5], ["tick_tock", 0.1, 0.4]]},
            L("mummy", "और प्रेस वाले से कपड़े भी ले आ।", react={"bablu": "angry"}, emote={"bablu": "anger"}),
            {"card": "2 घंटे बाद...", "act": 0.9, "sfx": [["whoosh", 0, 0.5], ["tick_tock", 0.1, 0.4]]},
            L("mummy", "और नहा के जा। पूरा दिन धूल में घूमता है।", react={"bablu": "shock"}, fx=["zoom"], sfx=[["splash", 2.0, 0.6]]),
        ]},
        {"set": "street", "cast": ["guddu", "bholu"], "beats": [
            A(1.0, shot="wide", react={"bholu": "sad", "guddu": "angry"}, emote={"bholu": "zzz", "guddu": "anger"},
              sfx=[["crickets", 0, 0.4]]),
        ]},
        {"set": "street", "cast": ["bablu", "guddu", "bholu"], "beats": [
            L("bablu", "देखा? बोला था ना, पाँच मिनट।", emo="smug", emote="sparkle", fx=["whip"], sfx=[["whoosh", 0, 0.6]]),
            L("guddu", "दो घंटे सत्रह मिनट।", emote="anger", sfx=[["guddu_calc", 0.2, 0.6]]),
            L("bablu", "हाँ तो... मम्मी वाले पाँच मिनट।", emo="happy"),
            L("bholu", "चलो... अब मेरी मम्मी ने बुला लिया।", emo="sad", props=[{"name": "phone", "slot": "center"}],
              react={"bablu": "shock", "guddu": "shock"}, fx=["zoom"], sfx=[["phone_vibrate", 0, 0.6], ["sad_trombone", 2.4, 0.5]], pause=0.5),
        ]},
    ],
})

# ------------------------------------------------------------------ Day 5
episodes.append({
    "id": "ep005_thand_challenge", "day": 5, "slot": "Mon 14 Dec, 7:00 PM IST", "series": "बबलू का मास्टरप्लान",
    "title": "Thand mein THANDE paani se nahaya 🥶 | बबलू का मास्टरप्लान",
    "premise": "Bablu does a cold-water bath challenge in winter for a viral reel; Bholu films it.",
    "payoff": "Nothing recorded: the lens cap was on. Bholu goes to make tea, for himself.",
    "hypothesis": "A topical (December cold) challenge with a fail ending is relatable and shareable.",
    "hook_text": "4°C पानी चैलेंज 🥶",
    "description": "बबलू का प्लान: ठंड में ठंडे पानी से नहाओ, रील वायरल करो। भोलू कैमरामैन। क्या ग़लत हो सकता है?",
    "pinned_comment": "दिसंबर में आज नहाए हो? सच बोलना 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "dramatic", "music_volume": 0.18,
    "scenes": [{
        "set": "room",
        "beats": [
            L("bablu", "ठंडे पानी से नहाऊँगा। रील पे लाखों व्यूज़!", emo="happy", emote="idea", fx=["zoom"],
              props=[{"name": "bucket", "slot": "center"}], sfx=[["bablu_sting", 0, 0.45]]),
            L("guddu", "बाहर चार डिग्री है। पानी उससे भी ठंडा।", emote="cold", sfx=[["guddu_calc", 0.3, 0.5]]),
            L("bablu", "असली हीरो को ठंड नहीं लगती।", emo="smug", emote="sparkle"),
            L("bholu", "रिकॉर्डिंग चालू... तीन, दो, एक!", emo="happy", props=[{"name": "camera", "slot": "center"}],
              sfx=[["drumroll", 0.4, 0.5]]),
            A(1.3, shot="solo:bablu", react={"bablu": "cold"}, fx=["shake", "flash"], text="ठंड!!!",
              text_color=[160, 220, 255], sfx=[["splash", 0, 0.9], ["shiver", 0.5, 0.8]]),
            L("bablu", "अ-असली... ही-हीरो... को...", emo="cold", emote="cold", shot="solo:bablu", sfx=[["shiver", 0, 0.6]]),
            L("guddu", "व्यूज़ कितने आए?", shot="wide", react={"bablu": "cold"}),
            L("bholu", "ओह... कैमरे पे ढक्कन लगा था।", emo="confused", music_cut=True, react={"bablu": "shock", "guddu": "facepalm"},
              fx=["zoom"], sfx=[["record_scratch", 1.6, 0.7]], pause=0.4),
            L("bablu", "मतलब... फिर से?", emo="sad", emote="tears", music_cut=True, sfx=[["sad_trombone", 1.0, 0.45]]),
            L("bholu", "रुको, मैं गरम पानी लाता हूँ... अपनी चाय के लिए।", emo="happy", props=[{"name": "chai", "slot": "center"}],
              react={"bablu": "angry"}, sfx=[["bholu_boing", 2.2, 0.6]], pause=0.4),
        ]}],
})

# ------------------------------------------------------------------ Day 6 (v2 of Short 002)
episodes.append({
    "id": "ep006_last_samosa", "day": 6, "slot": "Tue 15 Dec, 7:00 PM IST", "series": "10 सेकंड बकचोदी",
    "title": "1 समोसा, 3 दोस्त 🥟 Quality pass, quantity gayab 😭",
    "premise": "Guddu wants to split one samosa into exact thirds; Bholu 'checks if it's hot' and eats all of it.",
    "payoff": "«क्वालिटी पास। क्वांटिटी... गायब।» then Bholu volunteers to 'check' the delivery too.",
    "hypothesis": "v2 of Short 002: frame-1 conflict, visible eating gag, and a second escalation make the same joke land harder.",
    "hook_text": "1 समोसा, 3 दोस्त",
    "description": "तीन दोस्त, एक समोसा, और भोलू का 'क्वालिटी चेक'।",
    "pinned_comment": "तुम्हारे ग्रुप में समोसा कौन 'चेक' करता है? टैग करो 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "sneaky", "music_volume": 0.18, "tail": 0.3,
    "scenes": [{
        "set": "kitchen", "table": "wood",
        "beats": [
            L("guddu", "एक समोसा, तीन दोस्त। तैंतीस प्रतिशत हर एक का।", emote="idea", props=[{"name": "samosa", "slot": "center"}],
              fx=["zoom"], sfx=[["guddu_calc", 0.2, 0.6]]),
            L("bablu", "मेरा वाला बड़ा काटना। प्लान मेरा था।", emo="smug"),
            L("bholu", "रुको! पहले चेक कर लूँ... गरम है या नहीं।", emo="happy", emote="heart"),
            A(1.1, shot="wide", props=[{"name": "plate", "slot": "center"}], react={"bholu": "eat", "bablu": "shock", "guddu": "shock"},
              fx=["shake"], text="समोसा ???", music_cut=True, sfx=[["bite", 0.0, 0.9], ["bite", 0.35, 0.9], ["record_scratch", 0.6, 0.7]]),
            L("guddu", "रिपोर्ट?", emo="angry", emote="anger", music_cut=True),
            L("bholu", "क्वालिटी पास। क्वांटिटी... गायब।", emo="happy", emote="sparkle", music_cut=True,
              sfx=[["punchline_pop", 2.4, 0.7]], pause=0.35),
            L("bablu", "ठीक है। ऑनलाइन तीन और मँगाता हूँ।", emo="sad", emote="tears", props=[{"name": "phone", "slot": "center"}]),
            L("bholu", "डिलीवरी भी मैं ही चेक करूँगा!", emo="happy", emote="sparkle", fx=["zoom"]),
            L("bablu", "नहीं!!!", emo="angry", shot="wide", react={"guddu": "angry", "bholu": "shock"}, fx=["shake"],
              sfx=[["chappal_throw", 0.3, 0.7]], pause=0.4),
        ]}],
})

# ------------------------------------------------------------------ Day 7
episodes.append({
    "id": "ep007_shaadi_free_khana", "day": 7, "slot": "Wed 16 Dec, 7:00 PM IST", "series": "बिल फाड़",
    "title": "बिल फाड़ | Shaadi ka FREE khana… ₹11,000 shagun 😭💸",
    "premise": "The trio crash a wedding for free food, claiming to be from the groom's side; an aunty asks for shagun.",
    "payoff": "No wallet → washing dishes at 2 AM; Bholu is thrilled the leftovers are free.",
    "hypothesis": "Wedding season (December) + money escalation = topical and relatable.",
    "hook_text": "फ्री खाना = ₹11,000 ??",
    "description": "शादी में फ्री का खाना खाने गए थे। शगुन का लिफ़ाफ़ा माँग लिया।",
    "pinned_comment": "कभी बिना बुलाए शादी में गए हो? सच बोलो 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "party_dhol",
    "scenes": [
        {"set": "wedding", "table": "steel", "beats": [
            L("bablu", "शादी में घुसो। आज खाना फ्री!", emo="happy", emote="money", fx=["zoom"], sfx=[["bablu_sting", 0, 0.45]]),
            L("guddu", "हमें यहाँ कोई जानता भी नहीं।", emote="sweat"),
            L("bablu", "बोलेंगे... लड़के वालों की तरफ़ से।", emo="smug", emote="sparkle"),
            A(1.0, shot="solo:bholu", props=[{"name": "plate", "slot": "center"}], react={"bholu": "eat"}, text="प्लेट नंबर 4",
              sfx=[["bite", 0, 0.8], ["bite", 0.4, 0.8]]),
            L("aunty", "अरे, लड़के वाले? चलो, फ़ोटो में आओ!", fx=["flash"], sfx=[["camera_shutter", 1.9, 0.8]]),
            L("bholu", "फ़ोटो के बाद मिठाई मिलेगी?", emo="happy", emote="heart"),
            L("aunty", "पहले शगुन का लिफ़ाफ़ा दो, बेटा।", shot="wide", react_all="shock",
              props=[bill(11000, ["शगुन ₹11,000"])], fx=["shake"], sfx=[["dramatic_hit", 0.9, 0.7]]),
            L("guddu", "ग्यारह हज़ार... फ्री के खाने के लिए।", emote="anger", sfx=[["guddu_calc", 0.2, 0.6]]),
            L("bablu", "आंटी... पर्स तो घर पे रह गया।", emo="sad", emote="sweat"),
            L("aunty", "कोई बात नहीं। बर्तन धो दो।", music_cut=True, sfx=[["record_scratch", 1.2, 0.6]]),
        ]},
        {"set": "kitchen", "music": "sad", "beats": [
            {"card": "रात 2 बजे...", "act": 1.0, "sfx": [["whoosh", 0, 0.5]]},
            A(0.9, shot="wide", props=[{"name": "bucket", "slot": "center"}], react={"bablu": "sad", "guddu": "angry"},
              sfx=[["splash", 0, 0.5]]),
            L("bholu", "देखा? बचा हुआ खाना भी फ्री मिल गया!", emo="eat", emote="heart", props=[{"name": "plate", "slot": "center"}],
              react={"bablu": "angry", "guddu": "facepalm"}, sfx=[["bholu_boing", 2.0, 0.6]], pause=0.4),
        ]},
    ],
})

# ------------------------------------------------------------------ Day 8
episodes.append({
    "id": "ep008_bhoot_wifi_password", "day": 8, "slot": "Thu 17 Dec, 7:00 PM IST", "series": "भूत बंगला",
    "title": "भूत बंगला | Bhoot ne maanga Wi-Fi password 👻📶😂",
    "premise": "At 3 AM the ghost from Day 3 is back, asking for the Wi-Fi password. Guddu asks for ID, Bablu sells it.",
    "payoff": "Bholu shares 'bholu123' — which is also their bank password.",
    "hypothesis": "A returning character (the bhoot) from Day 3 tests whether recurring guests lift returning viewers.",
    "hook_text": "रात 3 बजे भूत का मैसेज 👻",
    "description": "भूतनाथ वापस आ गया। इस बार डराने नहीं... वाई-फाई माँगने।",
    "pinned_comment": "भूत को कौन सा पासवर्ड दोगे? 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "spooky", "related": "ep003_haunted_pg",
    "scenes": [
        {"set": "room", "beats": [
            L("bholu", "रात के तीन बजे कौन मैसेज कर रहा है?", emo="confused", props=[{"name": "phone", "slot": "center"}],
              sfx=[["phone_vibrate", 0, 0.7]]),
        ]},
        {"set": "haunted", "cast": ["bablu", "guddu", "bholu", "bhoot"], "beats": [
            A(1.0, shot="wide", react_all="shock", fx=["shake", "flash"], sfx=[["bhoot_boo", 0, 0.8]]),
            L("bhoot", "डरो मत... बस वाई-फाई का पासवर्ड चाहिए।", emo="neutral"),
            L("guddu", "पहले आईडी प्रूफ़ दिखाओ।", emote="idea", sfx=[["ding", 1.2, 0.4]]),
            L("bhoot", "मेरी तो फ़ोटो भी कैमरे में नहीं आती।", emo="sad"),
            L("bablu", "पासवर्ड चाहिए तो... महीने के दो सौ।", emo="smug", emote="money", sfx=[["bablu_kaching", 1.6, 0.6]]),
            L("bhoot", "भूत के पास पैसे कहाँ होते हैं?", emo="sad", emote="tears"),
            L("bablu", "तो रात भर मच्छर डरा के भगाओ।", emo="point"),
            A(1.1, shot="solo:bhoot", react={"bhoot": "angry"}, text="मच्छर: गायब!", fx=["zoom"],
              sfx=[["ghost_wooo", 0, 0.6], ["sparkle", 0.7, 0.6]]),
            L("bholu", "डील पक्की! पासवर्ड है... भोलू एक दो तीन।", emo="happy", emote="sparkle"),
            L("guddu", "भोलू... ये हमारा बैंक पासवर्ड भी है।", music_cut=True, react={"bablu": "shock", "bholu": "shock"},
              fx=["zoom", "shake"], sfx=[["dramatic_hit", 2.2, 0.7]], pause=0.3),
            L("bhoot", "थैंक यू!", emo="happy", emote="money", shot="solo:bhoot", sfx=[["whoosh", 0.6, 0.6], ["kaching", 0.7, 0.6]],
              pause=0.4),
        ]},
    ],
})

# ------------------------------------------------------------------ Day 9
episodes.append({
    "id": "ep009_aage_ka_plan", "day": 9, "slot": "Fri 18 Dec, 7:00 PM IST", "series": "घर वाले",
    "title": "Rishtedaar: 'Beta aage ka kya plan hai?' 😭 | घर वाले",
    "premise": "Sharma aunty asks each friend about their future at a function.",
    "payoff": "Bholu's future plan is the rasmalai on her plate.",
    "hypothesis": "The most-asked rishtedaar question is instantly recognisable; three answers = rule of three.",
    "hook_text": "आगे का क्या प्लान है? 😭",
    "description": "हर फंक्शन का एक ही सवाल। तीन दोस्त, तीन जवाब।",
    "pinned_comment": "रिश्तेदारों को तुम क्या जवाब देते हो? 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "party_dhol", "music_volume": 0.16,
    "scenes": [{
        "set": "wedding", "table": "steel",
        "beats": [
            L("aunty", "बेटा, आगे का क्या प्लान है?", shot="wide", react_all="sweat", emote={"bablu": "sweat", "guddu": "sweat", "bholu": "sweat"},
              sfx=[["tension_riser", 0, 0.5]]),
            L("guddu", "आंटी, एमबीए... फिर विदेश... फिर स्टार्टअप।", emote="sparkle", sfx=[["ding_up", 2.4, 0.5]]),
            L("aunty", "शर्मा जी का बेटा तो अभी से कमा रहा है।", react={"guddu": "sad"}),
            L("bablu", "मेरा प्लान आंटी... शर्मा जी के बेटे को नौकरी देना।", emo="smug", emote="sparkle", fx=["zoom"],
              sfx=[["bablu_sting", 0, 0.4]]),
            L("aunty", "अच्छा? और भोलू बेटा, तुम्हारा?", react={"bholu": "eat"}),
            L("bholu", "मेरा प्लान... आपकी प्लेट वाली रसमलाई।", emo="happy", emote="heart", props=[{"name": "plate", "slot": "center"}],
              music_cut=True, fx=["zoom"], sfx=[["bite", 2.4, 0.8]]),
            L("aunty", "हाय राम!", shot="wide", react={"bablu": "shock", "guddu": "facepalm"}, fx=["shake"],
              sfx=[["record_scratch", 0, 0.6]]),
            L("bholu", "आंटी, फ्यूचर अच्छा था। मीठा था।", emo="eat", emote="sparkle", sfx=[["bholu_boing", 1.8, 0.6]], pause=0.4),
        ]}],
})

# ------------------------------------------------------------------ Day 10
episodes.append({
    "id": "ep010_viral_reel", "day": 10, "slot": "Sat 19 Dec, 7:00 PM IST", "series": "बबलू का मास्टरप्लान",
    "title": "Bablu ki reel VIRAL… par galat wajah se 😂📱 | बबलू का मास्टरप्लान",
    "premise": "Bablu shoots a slow-mo hair-flip reel and tells Bholu to just stand in the background.",
    "payoff": "The reel goes viral — everyone loves the guy eating a samosa in the background.",
    "hypothesis": "A creator-life joke our audience lives every day; ends on a Bholu 'fan club' running gag.",
    "hook_text": "1 करोड़ व्यूज़ का प्लान",
    "description": "बबलू की स्लो-मो रील वायरल हो गई। हीरो कोई और निकला।",
    "pinned_comment": "तुम्हारी रील में बैकग्राउंड वाला 'भोलू' कौन है? 👇",
    "cast": ["bablu", "guddu", "bholu"], "music": "chill_bounce",
    "scenes": [
        {"set": "park", "beats": [
            L("bablu", "आज ऐसी रील बनाएँगे, पूरा इंडिया देखेगा!", emo="happy", emote="idea", fx=["zoom"],
              sfx=[["bablu_sting", 0, 0.45]]),
            L("guddu", "कॉन्सेप्ट क्या है?", props=[{"name": "camera", "slot": "center"}]),
            L("bablu", "स्लो-मो में बाल झटकूँगा। भोलू पीछे खड़ा रहेगा।", emo="smug", emote="sparkle"),
            L("bablu", "और भोलू... कुछ मत करना।", emo="point", react={"bholu": "happy"}),
            A(1.6, shot="wide", react={"bablu": "smug", "bholu": "eat"}, fx=["slowzoom"], music_cut=True,
              props=[{"name": "samosa", "slot": "right", "size": 200}], text="स्लो-मो...",
              sfx=[["whoosh", 0, 0.5], ["bite", 0.8, 0.9], ["camera_shutter", 1.3, 0.6]]),
        ]},
        {"set": "room", "beats": [
            {"card": "अगले दिन...", "act": 0.9, "sfx": [["whoosh", 0, 0.5]]},
            L("guddu", "रील वायरल हो गई। दस लाख व्यूज़!", props=[{"name": "phone", "slot": "center"}], emote="exclaim",
              sfx=[["ding_up", 0.8, 0.6]]),
            L("bablu", "बोला था ना! कमेंट्स पढ़!", emo="happy", emote="sparkle"),
            L("guddu", "पहला कमेंट... 'पीछे समोसे वाला भाई कौन है?'", music_cut=True, react={"bablu": "shock"},
              sfx=[["record_scratch", 2.6, 0.6]]),
            L("guddu", "दूसरा... 'आगे वाले को हटाओ।'", music_cut=True, react={"bablu": "sad"}, emote={"bablu": "tears"},
              sfx=[["sad_trombone", 1.6, 0.45]]),
            L("bholu", "मेरा फैन क्लब बन गया!", emo="happy", emote="sparkle", fx=["zoom"],
              react={"bablu": "angry"}, sfx=[["sparkle", 0.4, 0.6], ["bholu_boing", 1.4, 0.6]], pause=0.4),
        ]},
    ],
})

for ep in episodes:
    d = EP / ep["id"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "episode.json").write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("wrote", d.relative_to(ROOT))
