"""Transcribe each voice line with Whisper-small to catch cut-off or garbled words."""
import sys, json, warnings; warnings.filterwarnings("ignore")
from transformers import pipeline
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device="cpu")
ep = sys.argv[1]; ids = sys.argv[2:]
S = json.load(open(f"{ep}/script.json"))
for ln in S["lines"]:
    if ids and ln["id"] not in ids: continue
    r = asr(f"{ep}/{__import__('os').environ.get('ADIR','audio')}/{ln['id']}.wav", generate_kwargs={"language": "hindi", "task": "transcribe"})
    want = ln.get("say") or " ".join(p[0] for p in ln["parts"]).replace("ऽ", "")
    print(ln["id"], "| want:", want, "| heard:", r["text"].strip(), flush=True)
