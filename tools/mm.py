"""Mode Mittar production CLI.

    python tools/mm.py list                      # episodes and whether their voice takes exist
    python tools/mm.py voice  <episode_id>       # write voice/batches/<id>.json for Chatterbox
    python tools/mm.py render <episode_id>       # full 1080x1920 MP4 + cover + SRT + upload copy
    python tools/mm.py render <episode_id> --draft   # fast low-res preview (text-timed if no voice yet)
    python tools/mm.py frame  <episode_id> 3.2   # save one still frame (for checking a beat)
    python tools/mm.py script <episode_id>       # regenerate scripts/<id>.md from the episode file
    python tools/mm.py sfx [--list]              # rebuild / list the original SFX + music kit

Needs Python 3.10+, numpy, Pillow (with raqm for Hindi text shaping) and ffmpeg on PATH.
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mm import episode, sfx  # noqa: E402


def cmd_list(_):
    for folder in sorted(episode.EPISODES.iterdir()):
        if not (folder / "episode.json").exists():
            continue
        tl = episode.build_timeline(folder.name)
        lines = sum(1 for b in tl.beats if b.text)
        have = lines - len(tl.missing_audio)
        print(f"{folder.name:38s} day {str(tl.ep.get('day', '?')):>3}  {tl.duration:5.1f}s  voice {have}/{lines}")


def cmd_voice(a):
    out = episode.voice_batch(a.episode)
    rel = out.relative_to(episode.ROOT).as_posix()
    print(f"Wrote {rel}")
    print("On the GPU laptop, from the youtube-hindi folder, run (PowerShell):")
    print(f'  $env:HF_HOME="D:\\practise\\my-youtube\\.venv\\hf_cache"')
    print(f'  & "D:\\practise\\my-youtube\\.venv\\Scripts\\python.exe" voice\\generate_character_voiceovers.py --batch-json {rel.replace("/", chr(92))} --device cuda')


def cmd_render(a):
    from mm.render import Renderer
    t0 = time.time()
    r = Renderer(a.episode, fps=15 if a.draft else 30, draft=a.draft)
    if r.tl.missing_audio:
        print(f"Note: {len(r.tl.missing_audio)} voice line(s) missing -> timed from text, silent mouths flap on a cycle.")
        if not a.draft and not a.allow_missing:
            print("Refusing a final render without voices. Use --draft, or --allow-missing for an animatic.")
            return 1
    print(f"Rendering {a.episode}: {r.tl.duration:.1f}s")
    out = r.render()
    print(f"Done in {time.time() - t0:.0f}s -> {out.relative_to(episode.ROOT)}")
    return 0


def cmd_frame(a):
    from mm.render import Renderer
    r = Renderer(a.episode)
    out = Path(a.out or f"/tmp/{a.episode}_{a.t:.2f}.png")
    r.frame(a.t).save(out)
    print(out)


def cmd_script(a):
    print(episode.script_markdown(a.episode).relative_to(episode.ROOT))


def cmd_sfx(a):
    if a.list:
        print("SFX cues:", ", ".join(list(sfx.SFX) + list(sfx.SOUND_ID_ALIASES)))
        print("Music beds:", ", ".join(sfx.MUSIC))
        return
    sfx.build()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    v = sub.add_parser("voice"); v.add_argument("episode"); v.set_defaults(fn=cmd_voice)
    r = sub.add_parser("render"); r.add_argument("episode"); r.add_argument("--draft", action="store_true")
    r.add_argument("--allow-missing", action="store_true"); r.set_defaults(fn=cmd_render)
    f = sub.add_parser("frame"); f.add_argument("episode"); f.add_argument("t", type=float); f.add_argument("--out")
    f.set_defaults(fn=cmd_frame)
    s = sub.add_parser("script"); s.add_argument("episode"); s.set_defaults(fn=cmd_script)
    x = sub.add_parser("sfx"); x.add_argument("--list", action="store_true"); x.set_defaults(fn=cmd_sfx)
    a = p.parse_args()
    sys.exit(a.fn(a) or 0)


if __name__ == "__main__":
    main()
