"""Piper Hindi voices (hi_IN pratham / rohan / priyamvada, from github.com/k2-fsa/sherpa-onnx releases tag tts-models)
run directly with onnxruntime. Phonemes come from espeak-ng 'hi' (bundled by espeakng-loader), exactly as Piper expects."""
import json, os, numpy as np, onnxruntime as ort
import espeakng_loader
from phonemizer.backend.espeak.wrapper import EspeakWrapper
from phonemizer import phonemize

EspeakWrapper.set_library(espeakng_loader.get_library_path())
EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
M = os.environ.get("PIPER_DIR", "/home/claude/models")
_cache = {}


def voice(name):
    if name not in _cache:
        d = f"{M}/vits-piper-hi_IN-{name}-medium"
        cfg = json.load(open(f"{d}/hi_IN-{name}-medium.onnx.json"))
        so = ort.SessionOptions(); so.intra_op_num_threads = 2
        _cache[name] = (ort.InferenceSession(f"{d}/hi_IN-{name}-medium.onnx", so), cfg)
    return _cache[name]


def ids(text, cfg):
    ph = phonemize(text, language='hi', backend='espeak', preserve_punctuation=True, with_stress=True, strip=True)
    m = cfg['phoneme_id_map']; out = list(m['^'])
    for ch in ph:
        if ch in m: out += m[ch] + m['_']
    out += m['$']
    return np.array([out], dtype=np.int64), ph


def say(name, text, length=1.0, noise=0.75, noise_w=0.9):
    sess, cfg = voice(name)
    x, ph = ids(text, cfg)
    audio = sess.run(None, {'input': x, 'input_lengths': np.array([x.shape[1]], dtype=np.int64),
                            'scales': np.array([noise, length, noise_w], dtype=np.float32)})[0].squeeze()
    return audio.astype(np.float32), cfg['audio']['sample_rate']
