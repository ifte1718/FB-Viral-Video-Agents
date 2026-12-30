import os
import requests
from gtts import gTTS
from moviepy.editor import ColorClip, AudioFileClip

# GitHub Secrets se Keys lena
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FB_PAGE_ID = os.getenv("FB_PAGE_ID")
# Dono mumkinah naam check kar rahe hain taake koi error na aaye
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or os.getenv("FB_PAGE_TOKEN")

# Agent 1 & 2: Gemini se Viral Topic aur Script likhwana
def generate_viral_script():
    print("Agent 1 & 2: Gemini se viral script likhwa raha hai...")
    url = f"https://googleapis.com{GEMINI_API_KEY}"
    headers = {"Content-Type": "application/json"}
    prompt = (
        "Write a short, engaging 15-second viral video script in simple English or Roman Urdu "
        "about an amazing life hack or motivational fact. Only return the spoken text, no hashtags or titles."
    )
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    
    response = requests.post(url, headers=headers, json=data)
    if response.status_code == 200:
        script = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        print(f"Script tayyar hai: {script}")
        return script
    else:
        print(f"Gemini Error: {response.text}")
        return "Success comes to those who never give up. Keep working hard every single day!"

# Agent 3: Script se Audio (Voiceover) banana
def create_audio(script):
    print("Agent 3: Voiceover audio bana raha hai...")
    audio_path = "voiceover.mp3"
    tts = gTTS(text=script, lang="en", slow=False)
    tts.save(audio_path)
    return audio_path

# Agent 4: Audio se Video (MP4) banana
def create_video(audio_path):
    print("Agent 4: Video tayyar kar raha hai...")
    video_path = "final_viral_video.mp4"
    audio = AudioFileClip(audio_path)
    # 1080x1920 (Reels/Shorts size) ka dark blue background video
    clip = ColorClip(size=(1080, 1920), color=(15, 23, 42), duration=audio.duration)
    clip = clip.set_audio(audio)
    clip.write_videofile(video_path, fps=24, codec="libx264", audio_codec="aac")
    return video_path

# Agent 5: Facebook Page par Video Upload karna
def upload_to_facebook(video_path, caption):
    print("Agent 5: Facebook Page par video upload kar raha hai...")
    if not FB_PAGE_ID or not FB_ACCESS_TOKEN:
        print("Error: FB_PAGE_ID ya FB_ACCESS_TOKEN GitHub Secrets mein nahi mila!")
        return

    url = f"https://facebook.com{FB_PAGE_ID}/videos"
    with open(video_path, "rb") as video_file:
        files = {"source": video_file}
        payload = {
            "description": f"{caption}\n\n#Motivation #Viral #AI #Reels",
            "access_token": FB_ACCESS_TOKEN
        }
        response = requests.post(url, files=files, data=payload)
        
    if response.status_code == 200:
        print("MUBARAK HO! Video Facebook Page par kamyabi se post ho gayi hai!")
        print("Facebook Response:", response.json())
    else:
        print("Facebook Upload Error:", response.text)

if __name__ == "__main__":
    print("=== 5-Agent Viral Video Automation Shuru ===")
    script = generate_viral_script()
    audio = create_audio(script)
    video = create_video(audio)
    upload_to_facebook(video, script)
