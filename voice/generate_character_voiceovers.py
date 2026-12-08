"""Generate character voiceovers locally using Chatterbox-Turbo (free, MIT license).

Reuses the cleared character reference WAV clips in
`voice/reference_samples/chatterbox-refs/` to synthesize MP3 lines locally.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_HF_HOME = Path(os.environ.get("HF_HOME", ROOT / ".venv" / "hf_cache"))
REFS_DIR = ROOT / "voice" / "reference_samples" / "chatterbox-refs"

# Map single-letter prefixes / character aliases used across scripts to ref WAVs.
CHAR_REFS = {
    "p": REFS_DIR / "papa.wav",
    "papa": REFS_DIR / "papa.wav",
    "g": REFS_DIR / "gpt.wav",
    "gpt": REFS_DIR / "gpt.wav",
    "c": REFS_DIR / "claude.wav",
    "claude": REFS_DIR / "claude.wav",
    "m": REFS_DIR / "gemini.wav",
    "gemini": REFS_DIR / "gemini.wav",
    "gemini_hi": REFS_DIR / "gemini_hi.wav",
    "gemini_in_alt": REFS_DIR / "gemini_in_alt.wav",
    # User-recorded references for the original Mode Mittar cast.
    "bablu": ROOT / "voice" / "reference_samples" / "user_cast" / "bablu_reference_01.wav",
    "guddu": ROOT / "voice" / "reference_samples" / "user_cast" / "guddu_reference_01.wav",
    "bholu": ROOT / "voice" / "reference_samples" / "user_cast" / "bholu_reference_01.wav",
}


def resolve_ref(character_hint: str, audio_filename: str = "", lang: str = "en") -> Path:
    """Resolve the reference WAV path for a character name or audio filename prefix."""
    key = character_hint.strip().lower()
    if lang.strip().lower() == "hi" and key in {"m", "gemini"}:
        hi_ref = CHAR_REFS["gemini_hi"]
        if hi_ref.exists():
            return hi_ref
    if key in CHAR_REFS:
        return CHAR_REFS[key]
    if audio_filename:
        prefix = Path(audio_filename).name[:1].lower()
        if lang.strip().lower() == "hi" and prefix == "m" and CHAR_REFS["gemini_hi"].exists():
            return CHAR_REFS["gemini_hi"]
        if prefix in CHAR_REFS:
            return CHAR_REFS[prefix]
    raise KeyError(f"Unknown character voice hint={character_hint!r} audio={audio_filename!r}")


def save_mp3_from_tensor(wav_tensor, sample_rate: int, out_mp3: Path, speed: float = 1.0) -> None:
    """Write a loudnormed MP3, optionally time-stretched without changing pitch."""
    import soundfile as sf

    if not 0.5 <= speed <= 2.0:
        raise ValueError("speed must be between 0.5 and 2.0")
    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    tmp_wav = out_mp3.with_suffix(".tmp.wav")
    samples = wav_tensor.squeeze(0).detach().cpu().numpy()
    sf.write(str(tmp_wav), samples, sample_rate, subtype="PCM_16")
    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(tmp_wav),
                "-af", f"atempo={speed},loudnorm=I=-16:TP=-1.5:LRA=11",
                "-codec:a", "libmp3lame", "-b:a", "192k",
                str(out_mp3),
            ],
            check=True,
            capture_output=True,
        )
    finally:
        if tmp_wav.exists():
            tmp_wav.unlink()


def _load_turbo(device: str, hf_home: Path):
    from chatterbox.tts_turbo import ChatterboxTurboTTS

    snap_root = hf_home / "hub" / "models--ResembleAI--chatterbox-turbo" / "snapshots"
    snapshots = sorted(snap_root.iterdir()) if snap_root.exists() else []
    if snapshots:
        print(f"Loading ChatterboxTurboTTS from local snapshot {snapshots[-1]} on {device}...")
        return ChatterboxTurboTTS.from_local(snapshots[-1], device=device)
    print(f"Loading ChatterboxTurboTTS from HuggingFace on {device}...")
    return ChatterboxTurboTTS.from_pretrained(device=device)


def _load_multilingual(device: str, hf_home: Path, need_zh: bool = False):
    snap_root = hf_home / "hub" / "models--ResembleAI--chatterbox" / "snapshots"
    snapshots = sorted(snap_root.iterdir()) if snap_root.exists() else []
    if snapshots:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")

    if not need_zh:
        from chatterbox.models.tokenizers import tokenizer as cb_tok
        cb_tok.ChineseCangjieConverter._load_cangjie_mapping = lambda self, model_dir=None: None
        cb_tok.ChineseCangjieConverter._init_segmenter = lambda self: None

    from chatterbox.mtl_tts import ChatterboxMultilingualTTS

    if snapshots:
        print(f"Loading ChatterboxMultilingualTTS from local snapshot {snapshots[-1]} on {device}...")
        return ChatterboxMultilingualTTS.from_local(snapshots[-1], device=device)
    print(f"Loading ChatterboxMultilingualTTS from HuggingFace on {device}...")
    return ChatterboxMultilingualTTS.from_pretrained(device=device)


def generate_batch(
    items: list[dict],
    device: str = "cuda",
    hf_home: Path = DEFAULT_HF_HOME,
    default_lang: str = "en",
) -> None:
    """Load required Chatterbox model(s) and generate every item in `items`."""
    os.environ.setdefault("HF_HOME", str(hf_home))
    import perth
    import torch

    if getattr(perth, "PerthImplicitWatermarker", None) is None:
        perth.PerthImplicitWatermarker = perth.DummyWatermarker

    if device == "cuda" and not torch.cuda.is_available():
        device = "cpu"

    turbo_model = None
    mtl_model = None

    # Partition by model family (Turbo for fast English, Multilingual for Hindi/other langs).
    turbo_items = []
    mtl_items = []
    for item in items:
        lang = item.get("lang", default_lang).strip().lower()
        if lang == "en" and not item.get("multilingual", False):
            turbo_items.append((lang, item))
        else:
            mtl_items.append((lang, item))

    if turbo_items:
        t0 = time.time()
        turbo_model = _load_turbo(device, hf_home)
        print(f"Turbo model loaded in {time.time() - t0:.1f}s")
        grouped: dict[Path, list[dict]] = {}
        for _, item in turbo_items:
            ref = Path(item["ref"]) if "ref" in item else resolve_ref(item.get("char", ""), item.get("out", ""))
            grouped.setdefault(ref, []).append(item)

        for ref_path, char_items in grouped.items():
            assert ref_path.exists(), f"Missing reference WAV: {ref_path}"
            turbo_model.prepare_conditionals(str(ref_path), norm_loudness=True)
            for item in char_items:
                out_path = Path(item["out"])
                t1 = time.time()
                wav = turbo_model.generate(
                    item["text"].strip(),
                    temperature=float(item.get("temperature", 0.8)),
                    top_p=float(item.get("top_p", 0.95)),
                    repetition_penalty=float(item.get("repetition_penalty", 1.2)),
                )
                save_mp3_from_tensor(wav, turbo_model.sr, out_path, speed=float(item.get("speed", 1.0)))
                dur = wav.shape[-1] / turbo_model.sr
                print(f"[en] Wrote {out_path} ({dur:.2f}s) in {time.time() - t1:.2f}s")

        if mtl_items and device == "cuda":
            del turbo_model
            torch.cuda.empty_cache()

    if mtl_items:
        t0 = time.time()
        need_zh = any(lang == "zh" for lang, _ in mtl_items)
        mtl_model = _load_multilingual(device, hf_home, need_zh=need_zh)
        print(f"Multilingual model loaded in {time.time() - t0:.1f}s")
        grouped_mtl: dict[Path, list[tuple[str, dict]]] = {}
        for lang, item in mtl_items:
            ref = Path(item["ref"]) if "ref" in item else resolve_ref(item.get("char", ""), item.get("out", ""), lang=lang)
            grouped_mtl.setdefault(ref, []).append((lang, item))

        for ref_path, lang_items in grouped_mtl.items():
            assert ref_path.exists(), f"Missing reference WAV: {ref_path}"
            mtl_model.prepare_conditionals(str(ref_path), exaggeration=float(lang_items[0][1].get("exaggeration", 0.48)))
            for lang, item in lang_items:
                out_path = Path(item["out"])
                t1 = time.time()
                wav = mtl_model.generate(
                    item["text"].strip(),
                    language_id=lang,
                    exaggeration=float(item.get("exaggeration", 0.48)),
                    cfg_weight=float(item.get("cfg_weight", 0.32)),
                    temperature=float(item.get("temperature", 0.65)),
                    repetition_penalty=float(item.get("repetition_penalty", 1.6)),
                )
                save_mp3_from_tensor(wav, mtl_model.sr, out_path, speed=float(item.get("speed", 1.0)))
                dur = wav.shape[-1] / mtl_model.sr
                print(f"[{lang}] Wrote {out_path} ({dur:.2f}s) in {time.time() - t1:.2f}s")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate local Chatterbox TTS audio (English + Hindi).")
    parser.add_argument("--batch-json", help="JSON list of {char, text, out, [lang]} objects")
    parser.add_argument("--char", help="Single character (p/g/c/m or papa/gpt/claude/gemini)")
    parser.add_argument("--text", help="Single line of text to synthesize (use Devanagari for --lang hi)")
    parser.add_argument("--out", help="Output MP3 path for single-line mode")
    parser.add_argument("--lang", default="en", help="Language code: en (Turbo) or hi / other mtl code (default: en)")
    parser.add_argument("--device", default="cuda", help="cuda or cpu (default: cuda)")
    args = parser.parse_args()

    if args.batch_json:
        items = json.loads(Path(args.batch_json).read_text(encoding="utf-8"))
    elif args.char and args.text and args.out:
        items = [{"char": args.char, "text": args.text, "out": args.out, "lang": args.lang}]
    else:
        parser.error("Provide either --batch-json OR (--char, --text, --out)")
        return 2

    generate_batch(items, device=args.device, default_lang=args.lang)
    return 0


if __name__ == "__main__":
    sys.exit(main())

