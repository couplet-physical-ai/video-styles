"""Let an audio-capable model "listen" to candidate tracks and score them for a hype launch film.

    LLM_BASE_URL=https://<openai-compatible-endpoint>/v1 LLM_API_KEY=... python listen.py <model> track1.mp3 track2.mp3 ...

Each track is cut to its first 75 s (ffmpeg) and sent as input_audio to an OpenAI-compatible chat endpoint.
Use the answers to shortlist (structure, drop times, cheesiness, fit), then measure the pick yourself: the model's
drop seconds are approximate and librosa's beat tracker (analyze_music.py) read this film's track at 112 BPM. It is
139 BPM, found from the kick spacing (~1.73 s = 4 beats) and a fitted grid (beat k at 0.06 + k*60/139 s).
"""
import base64
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import urllib.request

PROMPT = """You are a music supervisor for a 50-second tech product hype video on X/Twitter (style: a confident,
modern launch film with kinetic typography and punchy cuts). Listen to this track (first 75 s). Answer in compact
JSON with keys: genre, mood (5 words), energy_curve (list of {t_start_s, t_end_s, description} covering 0-75s:
intro/build/drop/breakdown with exact seconds), drop_times_s (list of seconds where a big hit/drop lands),
has_vocals (bool), cheesiness_1to10, fit_for_hype_tech_launch_1to10, notes (one sentence)."""

BASE = os.environ["LLM_BASE_URL"].rstrip("/")
KEY = os.environ["LLM_API_KEY"]


def run(model, f):
    clip = f.replace(".mp3", ".75s.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-t", "75", "-ac", "1", "-b:a", "96k", clip], check=True)
    b64 = base64.b64encode(open(clip, "rb").read()).decode()
    body = {"model": model, "max_tokens": 3000, "messages": [{"role": "user", "content": [
        {"type": "text", "text": PROMPT},
        {"type": "input_audio", "input_audio": {"data": b64, "format": "mp3"}}]}]}
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=240))
        return f, r["choices"][0]["message"]["content"]
    except Exception as e:  # noqa: BLE001
        return f, "ERR " + str(e)[:300]


if __name__ == "__main__":
    model, files = sys.argv[1], sys.argv[2:]
    with cf.ThreadPoolExecutor(5) as ex:
        for f, out in ex.map(lambda x: run(model, x), files):
            print("=====", f)
            print(out)
