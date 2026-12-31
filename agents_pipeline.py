import os
import random
import textwrap
import requests
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from moviepy.editor import ImageClip, AudioFileClip

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or os.getenv("FB_PAGE_TOKEN")

def generate_viral_script():
    print("Agent 1 & 2: JioHotstar trending script likhwa raha hai...")
    if not GEMINI_API_KEY:
        return "Big update for JioHotstar fans! Blockbuster movies and live cricket action are breaking records right now!"

    base_google = "https://generativelanguage." + "googleapis.com"
    api_url = f"{base_google}/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
    
    headers = {"Content-Type": "application/json"}
    prompt = (
        "Write a short, exciting 15-second viral reel script in simple English "
        "about trending movies, web series, or live cricket excitement on JioHotstar. "
        "Start with a strong hook. Only return the spoken words, no emojis or hashtags."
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
        
    return "Big update for JioHotstar fans! Blockbuster movies and live cricket action are breaking records right now!"

def create_audio(script):
    print("Agent 3: Voiceover audio bana raha hai...")
    audio_path = "voiceover.mp3"
    tts = gTTS(text=script, lang="en", slow=False)
    tts.save(audio_path)
    return audio_path

def fetch_background_image(bg_raw_path):
    seed = random.randint(1, 1000)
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

def create_video(script, audio_path):
    print("Agent 4: Tasveer aur likhai ke sath video tayyar kar raha hai...")
    bg_raw = "raw_bg.jpg"
    final_frame = "final_frame.png"
    video_path = "final_viral_video.mp4"
    
    if fetch_background_image(bg_raw):
        img = Image.open(bg_raw).convert("RGB").resize((1080, 1920))
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(0.4)
    else:
        img = Image.new("RGB", (1080, 1920), color=(15, 20, 45))

    draw = ImageDraw.Draw(img)
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 65)
        font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 54)
    except:
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()

    draw.text((130, 260), "JIOHOTSTAR TRENDING", fill=(255, 215, 0), font=font_title)
    wrapped_text = textwrap.fill(script, width=25)
    draw.multiline_text((110, 500), wrapped_text, fill=(255, 255, 255), font=font_body, spacing=28)
    draw.text((210, 1580), "Follow for Daily Updates!", fill=(0, 230, 255), font=font_body)
    img.save(final_frame)

    audio = AudioFileClip(audio_path)
    clip = ImageClip(final_frame).set_duration(audio.duration)
    clip = clip.set_audio(audio)
    clip.write_videofile(video_path, fps=24, codec="libx264", audio_codec="aac")
    return video_path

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
            "description": f"{caption}\n\n#JioHotstar #Trending #Movies #Cricket #ViralReels",
            "access_token": FB_ACCESS_TOKEN
        }
        response = requests.post(fb_url, files=files, data=payload)
        
    if response.status_code == 200:
        print("MUBARAK HO! Tasveer aur likhai wali video Facebook par post ho gayi!")
    else:
        print("Facebook Upload Error:", response.text)

if __name__ == "__main__":
    script = generate_viral_script()
    audio = create_audio(script)
    video = create_video(script, audio)
    upload_to_facebook(video, script)
