import os
import textwrap
import requests
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageClip, AudioFileClip

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or os.getenv("FB_PAGE_TOKEN")

# Agent 1 & 2: JioHotstar aur Trending Entertainment par Viral Script likhwana
def generate_viral_script():
    print("Agent 1 & 2: JioHotstar trending script likhwa raha hai...")
    if not GEMINI_API_KEY:
        return "Big update for JioHotstar fans! New blockbuster movies and live sports action are taking over streaming right now. Follow for daily updates!"

    base_google = "https://generativelanguage." + "googleapis.com"
    api_url = f"{base_google}/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
    
    headers = {"Content-Type": "application/json"}
    prompt = (
        "Write a short, high-energy 15-second viral reel script in simple English or Hinglish "
        "about trending movies, web series, or live cricket excitement on JioHotstar. "
        "Start with a strong hook to grab attention. Only return the spoken words, no emojis or hashtags."
    )
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    
    try:
        response = requests.post(api_url, headers=headers, json=data)
        if response.status_code == 200:
            script = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            print(f"Script tayyar hai: {script}")
            return script
        else:
            print(f"Gemini Error: {response.text}")
    except Exception as e:
        print(f"Gemini Connection Issue: {e}")
        
    return "Big update for JioHotstar fans! New blockbuster movies and live sports action are taking over streaming right now!"

# Agent 3: Script se Audio (Voiceover) banana
def create_audio(script):
    print("Agent 3: Voiceover audio bana raha hai...")
    audio_path = "voiceover.mp3"
    tts = gTTS(text=script, lang="en", slow=False)
    tts.save(audio_path)
    return audio_path

# Agent 4: Screen par likhai (Text) ke sath Video banana
def create_video(script, audio_path):
    print("Agent 4: Screen text ke sath video tayyar kar raha hai...")
    img_path = "bg_frame.png"
    video_path = "final_viral_video.mp4"
    
    # 1080x1920 ka dark stylish background aur text frame banana
    img = Image.new("RGB", (1080, 1920), color=(10, 15, 35))
    draw = ImageDraw.Draw(img)
    
    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 65)
        font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
    except:
        font_title = ImageFont.load_default()
        font_body = ImageFont.load_default()

    # Upar Heading likhna
    draw.text((140, 280), "JIOHOTSTAR TRENDING", fill=(255, 200, 0), font=font_title)
    
    # Beech mein script ko lines mein tod kar likhna
    wrapped_text = textwrap.fill(script, width=26)
    draw.multiline_text((110, 520), wrapped_text, fill=(255, 255, 255), font=font_body, spacing=25)
    
    # Neeche Follow prompt
    draw.text((220, 1550), "Follow for Daily Updates!", fill=(0, 220, 255), font=font_body)
    img.save(img_path)

    audio = AudioFileClip(audio_path)
    clip = ImageClip(img_path).set_duration(audio.duration)
    clip = clip.set_audio(audio)
    clip.write_videofile(video_path, fps=24, codec="libx264", audio_codec="aac")
    return video_path

# Agent 5: Facebook Page par Video Upload karna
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
        print("MUBARAK HO! Video Facebook Page par post ho gayi!")
    else:
        print("Facebook Upload Error:", response.text)

if __name__ == "__main__":
    script = generate_viral_script()
    audio = create_audio(script)
    video = create_video(script, audio)
    upload_to_facebook(video, script)
