"""Open-source voices: Kokoro-82M (Apache-2.0) via kokoro-onnx. Model files from
github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0). Emotion is shaped
per line with speed, pitch and filters (ffmpeg)."""
import json, sys, subprocess, os, soundfile as sf
from kokoro_onnx import Kokoro
M = os.environ.get("KOKORO_DIR", "/home/claude/models")
VOICE = {"N": ("hm_omega", 1.0), "K": ("hm_omega", 1.12), "P": ("hm_psi", 0.88)}  # voice, pitch factor
FX = {  # extra ffmpeg filters per emotion
 "normal": "volume=1.0", "beg": "volume=1.1", "shout": "volume=1.9,acompressor=threshold=0.2:ratio=4,alimiter=limit=0.95",
 "whisper": "highpass=f=500,volume=0.55", "proud": "volume=1.05", "sleepy": "volume=0.8,lowpass=f=3500"}
ep = sys.argv[1]
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
script = json.load(open(f"{ep}/script.json"))
for ln in script["lines"]:
    v, pitch = VOICE[ln["who"]]
    pf = pitch * (1.06 if ln["fx"] == "shout" else 1.0)
    s, sr = k.create(ln["hi"], voice=v, speed=ln["speed"] / pf, lang="hi")
    raw = f"/tmp/{ln['id']}.wav"; sf.write(raw, s, sr)
    af = f"asetrate={int(sr*pf)},aresample=48000,{FX[ln['fx']]},silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",af,"-ac","1",f"{ep}/audio/{ln['id']}.wav"],check=True)
    print(ln["id"], ln["who"], ln["fx"])
