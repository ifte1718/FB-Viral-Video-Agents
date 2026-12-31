import os
import random
import asyncio
import textwrap
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from moviepy.editor import ImageClip, AudioFileClip

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or os.getenv("FB_PAGE_TOKEN")

# Agent 1 & 2: Europe aur Tier-1 High-CPM Viral Script
def generate_viral_script():
    print("Agent 1 & 2: Europe High-CPM viral script likhwa raha hai...")
    if not GEMINI_API_KEY:
        return "Did you know there is a hidden village in Switzerland where cars are completely banned? Discover Europe's best kept secrets!"

    base_google = "https://generativelanguage." + "googleapis.com"
    api_url = f"{base_google}/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
    
    headers = {"Content-Type": "application/json"}
    topics = [
        "mind-blowing hidden places in Europe",
        "luxury travel secrets in Switzerland or Italy",
        "amazing historical facts about European castles",
        "smart travel hacks for visiting Europe on a budget"
    ]
    chosen_topic = random.choice(topics)
    
    prompt = (
        f"Write a captivating 15-second viral video script in natural American/British English about {chosen_topic}. "
        "Start with a shocking hook that makes viewers stop scrolling. Keep it under 40 words. "
        "Only return the spoken words, no emojis, titles, or hashtags."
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

# Agent 3: Bilkul asli insani awaz (Edge-TTS) banana
async def _generate_voice(script, audio_path):
    communicate = edge_tts.Communicate(script, "en-US-ChristopherNeural")
    await communicate.save(audio_path)

def create_audio(script):
    print("Agent 3: Natural insani voiceover bana raha hai...")
    audio_path = "voiceover.mp3"
    asyncio.run(_generate_voice(script, audio_path))
    return audio_path

def fetch_background_image(bg_raw_path):
    seed = random.randint(1, 5000)
    base_pic = "https://picsum." + "photos"
    img_url = f"{base_pic}/seed/{seed}/1080/1920"
    try:
        r = requests.get(img_url, timeout=15)
        if r.status_code == 200:
            with open(bg_raw_path, "wb") as f:
                f.write(r.content)
            return True
    except Exception as e:
        print(f"Image fetch error: {e}")
    return False

# Agent 4: High-Quality Visual aur Bold Subtitles ke sath Video banana
def create_video(script, audio_path):
    print("Agent 4: High-CPM video tayyar kar raha hai...")
    bg_raw = "raw_bg.jpg"
    final_frame = "final_frame.png"
    video_path = "final_viral_video.mp4"
    
    if fetch_background_image(bg_raw):
        img = Image.open(bg_raw).convert("RGB").resize((1080, 1920))
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(0.42)
    else:
        img = Image.new("RGB", (1080, 1920), color=(12, 22, 48))

    draw = ImageDraw.Draw(img)
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 62)
        font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
    except:
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()

    draw.text((150, 260), "EUROPE HIDDEN SECRETS", fill=(255, 215, 0), font=font_title)
    wrapped_text = textwrap.fill(script, width=25)
    draw.multiline_text((110, 520), wrapped_text, fill=(255, 255, 255), font=font_body, spacing=28)
    draw.text((190, 1580), "Follow for More Europe Facts!", fill=(0, 230, 255), font=font_body)
    img.save(final_frame)

    audio = AudioFileClip(audio_path)
    clip = ImageClip(final_frame).set_duration(audio.duration)
    clip = clip.set_audio(audio)
    clip.write_videofile(video_path, fps=24, codec="libx264", audio_codec="aac")
    return video_path

# Agent 5: Facebook Page par Upload karna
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
            "description": f"{caption}\n\n#EuropeTravel #Switzerland #LuxuryTravel #HiddenGems #ViralReels",
            "access_token": FB_ACCESS_TOKEN
        }
        response = requests.post(fb_url, files=files, data=payload)
        
    if response.status_code == 200:
        print("MUBARAK HO! High-CPM Europe video Facebook par post ho gayi!")
    else:
        print("Facebook Upload Error:", response.text)

if __name__ == "__main__":
    script = generate_viral_script()
    audio = create_audio(script)
    video = create_video(script, audio)
    upload_to_facebook(video, script)
