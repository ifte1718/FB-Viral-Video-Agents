import os
import random
import asyncio
import textwrap
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoFileClip, ImageClip, AudioFileClip, CompositeVideoClip

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or os.getenv("FB_PAGE_TOKEN")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY") or os.getenv("PEXELS_API_KEY")

def generate_viral_script():
    print("Agent 1 & 2: Europe High-CPM script likhwa raha hai...")
    if not GEMINI_API_KEY:
        return "Did you know there is a hidden village in Switzerland where cars are completely banned? Discover Europe's best kept secrets!"

    base_google = "https://generativelanguage." + "googleapis.com"
    api_url = f"{base_google}/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
    
    headers = {"Content-Type": "application/json"}
    topics = [
        "mind-blowing hidden places in Europe",
        "luxury travel secrets in Switzerland and Italy",
        "amazing facts about European castles and nature",
        "smart travel tips for visiting Europe"
    ]
    chosen_topic = random.choice(topics)
    
    prompt = (
        f"Write a captivating 15-second viral video script in natural English about {chosen_topic}. "
        "Start with a strong hook. Keep it under 40 words. Only return the spoken text, no emojis or hashtags."
    )
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    
    try:
        response = requests.post(api_url, headers=headers, json=data)
        if response.status_code == 200:
            script = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            print(f"Script tayyar hai: {script}")
            return script
    except Exception as e:
        print(f"Gemini Issue: {e}")
        
    return "Did you know there is a hidden village in Switzerland where cars are completely banned? Discover Europe's best kept secrets!"

async def _generate_voice(script, audio_path):
    communicate = edge_tts.Communicate(script, "en-US-ChristopherNeural")
    await communicate.save(audio_path)

def create_audio(script):
    print("Agent 3: Natural insani voiceover bana raha hai...")
    audio_path = "voiceover.mp3"
    asyncio.run(_generate_voice(script, audio_path))
    return audio_path

def fetch_pixabay_video(raw_video_path):
    print("Agent 4A: Pixabay se chalti hui HD Europe video download kar raha hai...")
    if not PIXABAY_API_KEY:
        print("Error: PIXABAY_API_KEY nahi mili!")
        return False

    queries = ["Switzerland mountains", "Paris France", "Italy coast", "European castle", "Amsterdam canal"]
    query = random.choice(queries)
    base_pixabay = "https://pixabay." + "com"
    url = f"{base_pixabay}/api/videos/?key={PIXABAY_API_KEY}&q={query}&per_page=10"

    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            hits = r.json().get("hits", [])
            if hits:
                chosen = random.choice(hits)
                videos = chosen.get("videos", {})
                target = videos.get("medium") or videos.get("small")
                if target and target.get("url"):
                    vid_data = requests.get(target["url"], timeout=30)
                    with open(raw_video_path, "wb") as f:
                        f.write(vid_data.content)
                    print(f"Pixabay video download ho gayi ({query})!")
                    return True
    except Exception as e:
        print(f"Pixabay Video Error: {e}")
    return False

def create_video(script, audio_path):
    print("Agent 4B: Chalti hui video aur text ko jor raha hai...")
    raw_vid = "pixabay_bg.mp4"
    overlay_img = "text_overlay.png"
    final_video = "final_viral_video.mp4"

    img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 80))
    draw = ImageDraw.Draw(img)
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 62)
        font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
    except:
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()

    draw.text((140, 240), "EUROPE HIDDEN SECRETS", fill=(255, 215, 0, 255), font=font_title)
    wrapped_text = textwrap.fill(script, width=25)
    draw.multiline_text((110, 520), wrapped_text, fill=(255, 255, 255, 255), font=font_body, spacing=26)
    draw.text((190, 1600), "Follow for More Europe Facts!", fill=(0, 235, 255, 255), font=font_body)
    img.save(overlay_img)

    audio = AudioFileClip(audio_path)
    duration = audio.duration

    if fetch_pixabay_video(raw_vid):
        bg_clip = VideoFileClip(raw_vid).without_audio()
        if bg_clip.duration < duration:
            bg_clip = bg_clip.loop(duration=duration)
        else:
            bg_clip = bg_clip.subclip(0, duration)
        bg_clip = bg_clip.resize((1080, 1920))
    else:
        bg_clip = ImageClip("text_overlay.png").set_duration(duration)

    txt_clip = ImageClip(overlay_img).set_duration(duration)
    final_clip = CompositeVideoClip([bg_clip, txt_clip]).set_audio(audio)
    final_clip.write_videofile(final_video, fps=24, codec="libx264", audio_codec="aac")
    return final_video

def upload_to_facebook(video_path, caption):
    print("Agent 5: Facebook Page par video upload kar raha hai...")
    if not FB_ACCESS_TOKEN:
        print("Error: FB_ACCESS_TOKEN nahi mila!")
        return

    base_fb = "https://graph-video." + "facebook.com"
    fb_url = f"{base_fb}/v19.0/me/videos"
    
    with open(video_path, "rb") as video_file:
        files = {"source": video_file}
        payload = {
            "description": f"{caption}\n\n#EuropeTravel #Switzerland #Italy #LuxuryTravel #ViralReels",
            "access_token": FB_ACCESS_TOKEN
        }
        response = requests.post(fb_url, files=files, data=payload)
        
    if response.status_code == 200:
        print("MUBARAK HO! Asli chalti hui HD Europe video Facebook par post ho gayi!")
    else:
        print("Facebook Upload Error:", response.text)

if __name__ == "__main__":
    script = generate_viral_script()
    audio = create_audio(script)
    video = create_video(script, audio)
    upload_to_facebook(video, script)
