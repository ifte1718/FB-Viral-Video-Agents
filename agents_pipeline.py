import os
import random
import asyncio
import requests
import edge_tts
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips

AI_API_KEY = os.getenv("AI_API_KEY")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY")
FB_PAGE_ID = os.getenv("FB_PAGE_ID")
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN")

def generate_script():
    print("Agent 1 & 2: اسکرپٹ لکھا جا رہا ہے...")
    topics = [
        "Eiffel Tower secret apartment at the top",
        "Switzerland nuclear bunkers for every citizen",
        "Amsterdam leaning houses tax reason",
        "Venice wooden foundation underwater mystery",
        "Colosseum ancient retractable roof secrets"
    ]
    topic = random.choice(topics)
    
    if AI_API_KEY:
        url = "https://" + "https://googleapis.com"
        params = {"key": str(AI_API_KEY).strip()}
        prompt = f"Write a gripping 25-second viral English short story script about: {topic}. Only return the spoken narration text without titles, emojis, or stage directions."
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        try:
            res = requests.post(url, params=params, json=payload, timeout=30)
            if res.status_code == 200:
                script = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                print(f"Script Ready: {script}")
                return script, topic
        except Exception as e:
            print(f"AI API Warning: {e}")

    fallback = f"Did you know about the hidden history behind {topic}? Most tourists walk right past this every single day without realizing the incredible secret engineering that kept it standing for centuries. Would you visit this place?"
    print(f"Fallback Script Ready: {fallback}")
    return fallback, topic

async def create_voiceover(text, output_audio="voice.mp3"):
    print("Agent 3: انسانی آواز (Voiceover) تیار ہو رہی ہے...")
    communicate = edge_tts.Communicate(text, "en-US-ChristopherNeural")
    await communicate.save(output_audio)
    print("Voiceover مکمل ہو گیا!")

def download_clips():
    print("Agent 4A: Pixabay سے ویڈیو کلپس ڈاؤن لوڈ ہو رہے ہیں...")
    url = "https://" + "https://pixabay.com"
    params = {
        "key": str(PIXABAY_API_KEY).strip(),
        "q": "europe architecture travel",
        "per_page": 6
    }
    res = requests.get(url, params=params, timeout=30)
    if res.status_code != 200:
        raise Exception(f"Pixabay Error ({res.status_code}): {res.text}")
        
    hits = res.json().get("hits", [])
    if len(hits) < 4:
        raise Exception("Pixabay سے کافی ویڈیو کلپس نہیں ملے۔ اپنی PIXABAY_API_KEY چیک کریں۔")
    
    random.shuffle(hits)
    clip_files = []
    for i, hit in enumerate(hits[:4]):
        video_url = hit["videos"]["medium"]["url"]
        filename = f"clip_{i}.mp4"
        v_data = requests.get(video_url, timeout=60).content
        with open(filename, "wb") as f:
            f.write(v_data)
        clip_files.
