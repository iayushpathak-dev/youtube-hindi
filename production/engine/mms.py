"""Parser for Mode Mittar script files (.mms). See FORMAT_CHECKLIST.md in the repo for the format."""
import re, json, sys, hashlib

VOICES = {  # ElevenLabs voice ids (owner's account)
    "MITTAR": "vNQVv2vq5dQKVTYIqC43", "BABLU": "6A78tuXrTKrWk4prSsyH", "MUMMY": "WY6MOB9AqJWIhej16ANZ",
    "PAPA": "szCyzCBpXSpVuLcRZTT0", "DADI": "Wbs9XLIorcmIRr4yrTtX", "SHARMA": "6CdKZCxld6vSDqTmeFs1",
    "GUDDU": "ayQ1PbrHWsdClaQhLJJ0",
}
FX_RE = re.compile(r'(\w+)="([^"]*)"|(\w+)=([^\s}]+)|(\w+)')

def parse_fx(s):
    fx = {}
    for m in FX_RE.finditer(s or ""):
        if m.group(1): fx[m.group(1)] = m.group(2)
        elif m.group(3): fx[m.group(3)] = m.group(4)
        else: fx[m.group(5)] = True
    if "sfx" in fx: fx["sfx"] = fx["sfx"].split(",")
    return fx

def parse(path):
    meta, items, scene, n = {}, [], None, 0
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"): continue
        m = re.match(r"^(TITLE|SLUG|FORMAT):\s*(.*)$", line)
        if m: meta[m.group(1).lower()] = m.group(2); continue
        if line.startswith("SCENE "):
            parts = [p.strip() for p in line[6:].split("|")]
            cast = {}
            for tok in (parts[1].split() if len(parts) > 1 else []):
                k, v = tok.split("="); pose, x = v.split("@"); cast[k] = dict(pose=pose, x=float(x))
            opts = dict(t.split("=") for t in (parts[2].split() if len(parts) > 2 else []))
            scene = dict(bg=parts[0], cast=cast, music=opts.get("music", "none"))
            items.append(dict(kind="scene", **json.loads(json.dumps(scene)))); continue
        fxm = re.search(r"\{([^}]*)\}\s*$", line); fx = parse_fx(fxm.group(1)) if fxm else {}
        body = line[:fxm.start()].strip() if fxm else line
        if body.startswith("BEAT"):
            items.append(dict(kind="beat", dur=float(body.split()[1]), fx=fx)); continue
        m = re.match(r"^([A-Z]+)(?::([a-z_]+))?\s+\[([^\]]*)\]\s+(.*)$", body)
        if not m: raise ValueError(f"bad line: {line}")
        who, pose, tags, text = m.groups()
        spoken = text
        if "||" in text:                         # "Roman text || देवनागरी text": Devanagari goes to TTS (correct Hindi pronunciation)
            text, spoken = [x.strip() for x in text.split("||", 1)]
        tagstr = " ".join(f"[{t.strip()}]" for t in tags.split(",") if t.strip())
        tts = tagstr + " " + spoken
        hid = hashlib.md5((who + "|" + tts).encode()).hexdigest()[:8]   # stable id: same text+speaker -> same audio file
        rid = hashlib.md5((who + "|" + tagstr + " " + text).encode()).hexdigest()[:8]
        items.append(dict(kind="line", id_roman=f"{meta.get('slug','x')}_{rid}", id=f"{meta.get('slug','x')}_{hid}", who=who, pose=pose, tags=tags,
                          text=text, tts=tts, voice=VOICES[who], fx=fx)); n += 1
    return meta, items

if __name__ == "__main__":
    for p in sys.argv[1:]:
        meta, items = parse(p); lines = [i for i in items if i["kind"] == "line"]
        print(meta["slug"], len(lines), "lines,", sum(len(l["text"].split()) for l in lines), "words")
