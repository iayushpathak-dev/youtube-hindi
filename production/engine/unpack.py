"""Unpack a browser .bin batch (4-byte LE header length + JSON [{n,s}] + bytes) and convert mp3 -> wav where needed.
usage: python3 unpack.py batch.bin   (lines/* -> audio/lines/*.mp3, sfx/* -> sfx/*.wav, music/* -> music/*.wav)"""
import sys, os, json, struct, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
b = open(sys.argv[1], "rb").read(); hl = struct.unpack("<I", b[:4])[0]
idx = json.loads(b[4:4 + hl]); p = 4 + hl
for e in idx:
    data = b[p:p + e["s"]]; p += e["s"]
    kind, name = e["n"].split("/", 1)
    if kind == "lines":
        os.makedirs(os.path.join(ROOT, "audio", "lines"), exist_ok=True)
        open(os.path.join(ROOT, "audio", "lines", name + ".mp3"), "wb").write(data)
    else:
        tmp = f"/tmp/{name}.mp3"; open(tmp, "wb").write(data)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-ac", "1", "-ar", "48000", os.path.join(ROOT, kind, name + ".wav")], check=True)
print(len(idx), "files")
