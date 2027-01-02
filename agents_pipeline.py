import os
import base64
import random
import asyncio
import requests
import edge_tts
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("AI_API_KEY") or ""
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY") or ""
FB_PAGE_ID = os.getenv("FB_PAGE_ID") or ""
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or ""

GEMINI_URL = base64.b64decode("aHR0cHM6Ly9nZW5lcmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjEvbW9kZWxzL2dlbWluaS0yLjAtZmxhc2g6Z2VuZXJhdGVDb250ZW50").decode()
PIXABAY_URL = base64.b64decode("aHR0cHM6Ly9waXhhYmF5LmNvbS9hcGkvdmlkZW9zLw==").decode()
FB_GRAPH_BASE = base64.b64decode("aHR0cHM6Ly9ncmFwaC12aWRlby5mYWNlYm9vay5jb20vdjIxLjAv").decode()

TOPICS = [
    ("Switzerland's secret nuclear bunkers hidden inside mountains", "switzerland mountains alps"),
    ("Why Amsterdam's historic canal houses lean forward", "amsterdam canal houses"),
    ("How Venice was built on millions of underwater wooden logs", "venice italy canal"),
    ("The hidden apartment at the top of the Eiffel Tower", "paris eiffel tower"),
    ("Norway's underwater floating tunnels engineering marvel", "norway fjords landscape"),
    ("The Roman Colosseum's ancient retractable sun roof", "rome colosseum italy"),
    ("Scotland's mysterious ancient standing stones of Callanish", "scotland highlands castle"),
    ("Iceland's underground volcanic bread baking tradition", "iceland waterfall nature")
]

VOICES = [
    "en-US-ChristopherNeural",
    "en-US-AriaNeural",
    "en-US-GuyNeural",
    "en-US-JennyNeural",
    "en-US-AndrewNeural",
    "en-US-EmmaNeural"
]

def generate_script():
    topic, search_query = random.choice(TOPICS)
    print(f"[AGENT 1] Selected Topic: {topic}")

    if GEMINI_API_KEY:
        params = {"key": GEMINI_API_KEY.strip()}
        prompt = (
            f"Write a captivating 25-second viral English narration script about: {topic}. "
            "Start with a strong hook question. Return ONLY the plain spoken words without titles, "
            "hashtags, emojis, or stage directions."
        )
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        try:
            res = requests.post(GEMINI_URL, params=params, json=payload, timeout=30)
            if res.status_code == 200:
                script = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                print(f"[AGENT 2] New AI Script Ready: {script}")
                return script, topic, search_query
            else:
                print(f"[AGENT 2] Gemini API Status {res.status_code}: {res.text}")
        except Exception as e:
            print(f"[AGENT 2] Gemini Warning: {e}")

    fallback = (
        f"Did you know the incredible story behind {topic}? "
        "Most travelers visit Europe every year without ever noticing this hidden engineering secret "
        "that has fascinated historians for generations. Would you explore this place in person?"
    )
    print(f"[AGENT 2] Using Dynamic Topic Script: {fallback}")
    return fallback, topic, search_query

async def _create_tts(text, out_path):
    voice_list = VOICES.copy()
    random.shuffle(voice_list)
    for voice in voice_list:
        try:
            print(f"[AGENT 3] Trying Voice: {voice}")
            communicate = edge_tts.Communicate(text, voice=voice)
            await communicate.save(out_path)
            if os.path.exists(out_path) and os.path.getsize(out_path) > 1000:
                print(f"[AGENT 3] Success with Voice: {voice}")
                return
        except Exception as e:
            print(f"[AGENT 3] Voice {voice} failed ({e}), trying next voice...")
            await asyncio.sleep(2)
    raise Exception("All Edge-TTS voices failed temporarily.")

def generate_voiceover(text):
    out_path = "voice.mp3"
    asyncio.run(_create_tts(text, out_path))
    print(f"[AGENT 3] Saved {out_path}")
    return out_path

def download_clips(search_query):
    print(f"[AGENT 4A] Searching Pixabay for: {search_query}")
    params = {
        "key": PIXABAY_API_KEY.strip(),
        "q": search_query,
        "per_page": 8
    }
    res = requests.get(PIXABAY_URL, params=params, timeout=30)
    hits = res.json().get("hits", []) if res.status_code == 200 else []

    if len(hits) < 4:
        params["q"] = "europe travel city"
        res = requests.get(PIXABAY_URL, params=params, timeout=30)
        hits = res.json().get("hits", [])

    random.shuffle(hits)
    clip_files = []
    for i, hit in enumerate(hits[:4]):
        video_url = hit["videos"]["medium"]["url"]
        filename = f"clip_{i}.mp4"
        v_data = requests.get(video_url, timeout=60).content
        with open(filename, "wb") as f:
            f.write(v_data)
        clip_files.append(filename)
        print(f"[AGENT 4A] Downloaded {filename}")
    return clip_files

def build_video(clip_files, audio_file, output_video="final_viral_video.mp4"):
    print("[AGENT 4B] Assembling 9:16 vertical reel...")
    audio = AudioFileClip(audio_file)
    duration_per_clip = (audio.duration / len(clip_files)) + 0.25

    processed_clips = []
    for file in clip_files:
        clip = VideoFileClip(file).without_audio()
        if clip.duration < duration_per_clip:
            clip = clip.loop(duration=duration_per_clip)
        else:
            clip = clip.subclip(0, duration_per_clip)
        clip = clip.resize(height=1280)
        clip = clip.crop(x_center=clip.w / 2, width=720, height=1280)
        processed_clips.append(clip)

    final_video = concatenate_videoclips(processed_clips, method="compose")
    final_video = final_video.subclip(0, audio.duration).set_audio(audio)
    final_video.write_videofile(output_video, fps=24, codec="libx264", audio_codec="aac", logger=None)
    print(f"[AGENT 4B] Exported {output_video}")
    return output_video

def upload_to_facebook(video_path, topic):
    print("[AGENT 5-7] Uploading to Facebook Page...")
    fb_endpoint = f"{FB_GRAPH_BASE}{FB_PAGE_ID.strip()}/videos"
    payload = {
        "access_token": FB_ACCESS_TOKEN.strip(),
        "description": f"{topic} 🤯✨ #europe #history #travel #facts #reels #viral"
    }
    with open(video_path, "rb") as video_file:
        files = {"source": video_file}
        response = requests.post(fb_endpoint, data=payload, files=files, timeout=120)

    print(f"[FB] HTTP status: {response.status_code}")
    print(f"[FB] Response text: {response.text}")

if __name__ == "__main__":
    script_text, topic_title, query = generate_script()
    audio_path = generate_voiceover(script_text)
    clips = download_clips(query)
    final_mp4 = build_video(clips, audio_path)
    upload_to_facebook(final_mp4, topic_title)

