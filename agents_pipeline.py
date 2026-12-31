import os
import random
import asyncio
import textwrap
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoFileClip, ImageClip, AudioFileClip, CompositeVideoClip, concatenate_videoclips

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
FB_ACCESS_TOKEN = os.getenv("FB_ACCESS_TOKEN") or os.getenv("FB_PAGE_TOKEN")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY") or os.getenv("PEXELS_API_KEY")

# Agent 1 & 2: Europe High-CPM Storytelling Script
def generate_viral_script():
    print("Agent 1 & 2: Europe High-CPM story script likhwa raha hai...")
    fallback_story = (
        "Deep in the Swiss Alps lies a hidden village where cars have been banned for over a century. "
        "Instead of traffic, you hear waterfalls and church bells. Would you live in this peaceful European paradise?"
    )
    if not GEMINI_API_KEY:
        return fallback_story

    base_google = "https://generativelanguage." + "googleapis.com"
    api_url = f"{base_google}/v1beta/models/gemini-3.5-flash-lite:generateContent?key={GEMINI_API_KEY}"
    
    headers = {"Content-Type": "application/json"}
    topics = [
        "a mysterious true story about an ancient European castle",
        "a hidden paradise village in Switzerland or Italy that tourists miss",
        "the secret history behind a famous European landmark",
        "an unbelievable luxury travel experience in Europe"
    ]
    chosen_topic = random.choice(topics)
    
    prompt = (
        f"Write an engaging 18-second storytelling reel script in natural American English about {chosen_topic}. "
        "Start with a powerful hook that stops viewers from scrolling, build curiosity, and end with an engaging question. "
        "Keep it between 40 to 50 words. Only return the spoken text, no emojis, titles, or hashtags."
    )
    data = {"contents": [{"parts": [{"text": prompt}]}]}
    
    try:
        response = requests.post(api_url, headers=headers, json=data)
        if response.status_code == 200:
            script = response.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            print(f"Story Script tayyar hai: {script}")
            return script
    except Exception as e:
        print(f"Gemini Issue: {e}")
        
    return fallback_story

# Agent 3: Natural insani voiceover
async def _generate_voice(script, audio_path):
    communicate = edge_tts.Communicate(script, "en-US-ChristopherNeural")
    await communicate.save(audio_path)

def create_audio(script):
    print("Agent 3: Natural insani voiceover bana raha hai...")
    audio_path = "voiceover.mp3"
    asyncio.run(_generate_voice(script, audio_path))
    return audio_path

# Agent 4A: Pixabay se 4 alag-alag Europe HD clips download karna
def fetch_multiple_clips(num_clips=4):
    print(f"Agent 4A: Pixabay se {num_clips} alag-alag Europe clips download kar raha hai...")
    downloaded_files = []
    if not PIXABAY_API_KEY:
        print("Error: PIXABAY_API_KEY nahi mili!")
        return downloaded_files

    queries = [
        "Switzerland mountains", "Paris architecture", "Italy coast",
        "European castle", "Amsterdam canal", "London street", "Norway fjord"
    ]
    chosen_queries = random.sample(queries, min(num_clips, len(queries)))
    base_pixabay = "https://pixabay." + "com"

    for idx, query in enumerate(chosen_queries):
        url = f"{base_pixabay}/api/videos/?key={PIXABAY_API_KEY}&q={query}&per_page=8"
        try:
            r = requests.get(url, timeout=15)
            if r.status_code == 200:
                hits = r.json().get("hits", [])
                if hits:
                    chosen = random.choice(hits)
                    videos = chosen.get("videos", {})
                    target = videos.get("medium") or videos.get("small")
                    if target and target.get("url"):
                        vid_path = f"clip_{idx}.mp4"
                        vid_data = requests.get(target["url"], timeout=30)
                        with open(vid_path, "wb") as f:
                            f.write(vid_data.content)
                        downloaded_files.append(vid_path)
                        print(f"Clip {idx+1} download ho gayi ({query})")
        except Exception as e:
            print(f"Clip {idx+1} error: {e}")
            
    return downloaded_files

# Dynamic Captions (awaz ke sath badalne wali likhai) ke frames banana
def create_caption_clips(script, total_duration):
    words = script.split()
    chunk_size = 5
    chunks = [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]
    if not chunks:
        chunks = [script]

    chunk_duration = total_duration / len(chunks)
    caption_clips = []

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 58)
        font_caption = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 64)
        font_footer = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)
    except:
        font_title = ImageFont.load_default()
        font_caption = ImageFont.load_default()
        font_footer = ImageFont.load_default()

    for idx, chunk_text in enumerate(chunks):
        frame_path = f"cap_{idx}.png"
        img = Image.new("RGBA", (1080, 1920), (0, 0, 0, 65))
        draw = ImageDraw.Draw(img)

        # Upar Title Badge
        draw.text((170, 220), "EUROPE UNTOLD STORIES", fill=(255, 215, 0, 255), font=font_title)

        # Beech mein chamakti hui dynamic caption line
        wrapped = textwrap.fill(chunk_text, width=20)
        # Black shadow taake har video par saaf padha jaye
        draw.multiline_text((124, 864), wrapped, fill=(0, 0, 0, 230), font=font_caption, spacing=20)
        draw.multiline_text((120, 860), wrapped, fill=(255, 255, 255, 255), font=font_caption, spacing=20)

        # Neeche Call to Action
        draw.text((220, 1620), "Follow for Daily Stories!", fill=(0, 235, 255, 255), font=font_footer)
        img.save(frame_path)

        clip = ImageClip(frame_path).set_start(idx * chunk_duration).set_duration(chunk_duration)
        caption_clips.append(clip)

    return caption_clips

# Agent 4B: Multi-Clip Video aur Dynamic Captions ko jorna
def create_video(script, audio_path):
    print("Agent 4B: Multi-clip story video tayyar kar raha hai...")
    final_video = "final_viral_video.mp4"
    audio = AudioFileClip(audio_path)
    total_duration = audio.duration

    raw_files = fetch_multiple_clips(num_clips=4)
    video_segments = []

    if raw_files:
        seg_duration = total_duration / len(raw_files)
        for path in raw_files:
            try:
                v = VideoFileClip(path).without_audio()
                if v.duration < seg_duration:
                    v = v.loop(duration=seg_duration)
                else:
                    v = v.subclip(0, seg_duration)
                v = v.resize((1080, 1920))
                video_segments.append(v)
            except Exception as e:
                print(f"Segment processing error: {e}")

    if video_segments:
        bg_video = concatenate_videoclips(video_segments, method="compose")
    else:
        bg_video = ImageClip(Image.new("RGB", (1080, 1920), (15, 20, 45))).set_duration(total_duration)

    caption_clips = create_caption_clips(script, total_duration)
    final_clip = CompositeVideoClip([bg_video] + caption_clips).set_audio(audio)
    final_clip.write_videofile(final_video, fps=24, codec="libx264", audio_codec="aac")
    return final_video

# Agent 5: Facebook Page par Upload karna
def upload_to_facebook(video_path, caption):
    print("Agent 5: Facebook Page par multi-clip video upload kar raha hai...")
    if not FB_ACCESS_TOKEN:
        print("Error: FB_ACCESS_TOKEN nahi mila!")
        return

    base_fb = "https://graph-video." + "facebook.com"
    fb_url = f"{base_fb}/v19.0/me/videos"
    
    with open(video_path, "rb") as video_file:
        files = {"source": video_file}
        payload = {
            "description": f"{caption}\n\n#EuropeStories #TravelSecrets #Switzerland #History #ViralReels",
            "access_token": FB_ACCESS_TOKEN
        }
        response = requests.post(fb_url, files=files, data=payload)
        
    if response.status_code == 200:
        print("MUBARAK HO! Multi-clip story video Facebook par post ho gayi!")
    else:
        print("Facebook Upload Error:", response.text)

if __name__ == "__main__":
    script = generate_viral_script()
    audio = create_audio(script)
    video = create_video(script, audio)
    upload_to_facebook(video, script)
