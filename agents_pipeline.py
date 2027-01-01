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
        clip_files.append(filename)
        print(f"Clip {i+1} ڈاؤن لوڈ ہو گئی۔")
    return clip_files

def build_video(clip_files, audio_file="voice.mp3", output_video="final_viral_video.mp4"):
    print("Agent 4B: MoviePy کے ذریعے ویڈیو جوڑی جا رہی ہے...")
    audio = AudioFileClip(audio_file)
    duration_per_clip = (audio.duration / len(clip_files)) + 0.2
    
    processed_clips = []
    for file in clip_files:
        clip = VideoFileClip(file).without_audio()
        if clip.duration < duration_per_clip:
            clip = clip.loop(duration=duration_per_clip)
        else:
            clip = clip.subclip(0, duration_per_clip)
        clip = clip.resize(height=1280)
        clip = clip.crop(x_center=clip.w/2, width=720, height=1280)
        processed_clips.append(clip)
        
    final_video = concatenate_videoclips(processed_clips, method="compose")
    final_video = final_video.subclip(0, audio.duration).set_audio(audio)
    final_video.write_videofile(output_video, fps=24, codec="libx264", audio_codec="aac", logger=None)
    print(f"حتمی ویڈیو تیار ہے: {output_video}")

def upload_to_facebook(video_path, topic):
    print("Agent 5, 6 & 7: فیس بک پیج پر ویڈیو اپ لوڈ کی جا رہی ہے...")
    if not FB_PAGE_ID or not FB_ACCESS_TOKEN:
        print("ERROR: GitHub Secrets میں FB_PAGE_ID یا FB_ACCESS_TOKEN موجود نہیں ہے!")
        return

    url = "https://" + "https://facebook.com" + str(FB_PAGE_ID).strip() + "/videos"
    payload = {
        "access_token": str(FB_ACCESS_TOKEN).strip(),
        "description": f"Incredible European Secrets: {topic} 🤯✨ #europe #history #facts #travel #viral"
    }
    
    with open(video_path, "rb") as video_file:
        files = {"source": video_file}
        response = requests.post(url, data=payload, files=files, timeout=120)
        
    print(f"Facebook Status Code: {response.status_code}")
    print(f"Facebook Response: {response.text}")
    
    if response.status_code == 200:
        print("مبارک ہو! ویڈیو کامیابی سے فیس بک پیج پر اپ لوڈ ہو گئی ہے۔")
    else:
        print("فیس بک اپ لوڈ فیل ہو گیا! اوپر دیے گئے Facebook Response کو چیک کریں۔")

if __name__ == "__main__":
    script_text, topic_name = generate_script()
    asyncio.run(create_voiceover(script_text))
    clips = download_clips()
    build_video(clips)
    upload_to_facebook("final_viral_video.mp4", topic_name)
