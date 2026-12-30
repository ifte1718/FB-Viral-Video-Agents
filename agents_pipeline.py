import os
import requests
from gtts import gTTS
from moviepy.editor import ColorClip, AudioFileClip

# GitHub Secrets se Keys lena
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FB_PAGE_ID = os.getenv("FB_PAGE_ID")
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or os.getenv("FB_PAGE_TOKEN")

# Agent 1 & 2: Gemini se Viral Script likhwana
def generate_viral_script():
    print("Agent 1 & 2: Gemini se viral script likhwa raha hai...")
    if not GEMINI_API_KEY:
        print("Warning: GEMINI_API_KEY nahi mili, default script istemal ho rahi hai.")
        return "Success comes to those who never give up. Keep working hard every single day!"

    base_google = "https://generativelanguage." + "googleapis.com"
    api_url = f"{base_google}/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    
    headers = {"Content-Type": "application/json"}
    prompt = (
        "Write a short, engaging 15-second viral video script in simple English "
        "about a powerful life lesson or motivational fact. Only return the spoken text, no hashtags or titles."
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

    base_fb = "https://graph-video." + "facebook.com"
    fb_url = f"{base_fb}/v19.0/{FB_PAGE_ID}/videos"
    
    with open(video_path, "rb") as video_file:
        files = {"source": video_file}
        payload = {
            "description": f"{caption}\n\n#Motivation #Viral #AI #Reels",
            "access_token": FB_ACCESS_TOKEN
        }
        response = requests.post(fb_url, files=files, data=payload)
        
    if response.status_code == 200:
        print("MUBARAK HO! Video Facebook Page par kamyabi se post ho gayi hai!")
        print("Facebook Response:", response.json())
    else:
        print("Facebook Upload Error:", response.text)

if __name__ == "__main__":
    print("=== Viral Video Automation Shuru ===")
    script = generate_viral_script()
    audio = create_audio(script)
    video = create_video(audio)
    upload_to_facebook(video, script)
