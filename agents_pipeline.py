import os
import time
import asyncio
import textwrap
import feedparser
import requests
from PIL import Image, ImageDraw, ImageFont
from google import genai
import edge_tts
from moviepy.editor import ImageClip, AudioFileClip

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
FB_PAGE_ID = os.environ.get("FB_PAGE_ID")
FB_ACCESS_TOKEN = os.environ.get("FB_ACCESS_TOKEN")

client = genai.Client(api_key=GEMINI_API_KEY)

# AGENT 1: Market & Trend Hunter
def agent_1_trend_hunter():
    print("Agent 1: ٹریڈنگ کا تازہ ترین ٹرینڈ تلاش کر رہا ہے...")
    feed = feedparser.parse("https://cointelegraph.com")
    top_news = feed.entries[0].title if feed.entries else "Bitcoin and Gold Market Update"
    print(f"ملا ہوا ٹاپک: {top_news}")
    return top_news

# AGENT 2 & 5: Viral Script + Facebook SEO Agent (with Auto-Backup Models)
def agent_2_and_5_script_seo(topic):
    print("Agent 2 & 5: وائرل ویڈیو اسکرپٹ اور فیس بک SEO ہیش ٹیگز لکھ رہا ہے...")
    prompt = f"""
    Topic: {topic}
    Write a 35-second viral Facebook Reel script in simple Urdu about this market trend.
    Start with a strong 3-second hook so viewers don't scroll. Keep it educational (no financial advice).
    Output format:
    SCRIPT: [Only the spoken words for voiceover]
    CAPTION: [Catchy Facebook title with 5 trending hashtags]
    """
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-flash-lite"]
    text = None
    for m in models_to_try:
        try:
            print(f"ماڈل آزما رہا ہے: {m}")
            response = client.models.generate_content(model=m, contents=prompt)
            text = response.text
            break
        except Exception as e:
            print(f"{m} مصروف ہے، اگلا ماڈل آزما رہا ہے...")
            time.sleep(2)
            
    if not text:
        text = f"SCRIPT: آج مارکیٹ میں {topic} کی وجہ سے بڑی ہلچل دیکھی جا رہی ہے۔ مزید اپڈیٹس کے لیے پیج کو فالو کریں۔\nCAPTION: {topic} #Trading #Crypto #MarketUpdate #Urdu #Finance"

    script = text.split("SCRIPT:")[1].split("CAPTION:")[0].strip() if "SCRIPT:" in text else text
    caption = text.split("CAPTION:")[1].strip() if "CAPTION:" in text else f"{topic} #Trading #MarketUpdate"
    return script, caption

# AGENT 3: AI Voiceover Agent
async def agent_3_voiceover(script_text, output_audio="voice.mp3"):
    print("Agent 3: انسانی آواز (Voiceover) تیار کر رہا ہے...")
    communicate = edge_tts.Communicate(script_text, "ur-PK-AsadNeural")
    await communicate.save(output_audio)
    return output_audio

# AGENT 4: Video Assembly Agent
def agent_4_video_maker(audio_path, topic_title, output_video="final_reel.mp4"):
    print("Agent 4: ویڈیو امیج اور آواز جوڑ کر MP4 تیار کر رہا ہے...")
    audio = AudioFileClip(audio_path)
    duration = audio.duration
    
    img = Image.new("RGB", (1080, 1920), color=(15, 23, 42))
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=55)
    
    wrapped_text = "\n".join(textwrap.wrap(topic_title, width=28))
    draw.multiline_text((100, 750), wrapped_text, fill=(255, 255, 255), font=font, spacing=20)
    img.save("bg_frame.png")
    
    video = ImageClip("bg_frame.png").set_duration(duration).set_audio(audio)
    video.write_videofile(output_video, fps=24, codec="libx264", audio_codec="aac")
    return output_video

# AGENT 6 & 7: Facebook Publisher & Algorithm Booster Agent
def agent_6_and_7_fb_publish_boost(video_path, caption):
    print("Agent 6: فیس بک پیج پر ویڈیو اپلوڈ کر رہا ہے...")
    url = f"https://facebook.com{FB_PAGE_ID}/videos"
    with open(video_path, "rb") as video_file:
        payload = {"access_token": FB_ACCESS_TOKEN, "description": caption}
        files = {"source": video_file}
        res = requests.post(url, data=payload, files=files).json()
    
    video_id = res.get("id")
    if video_id:
        print(f"ویڈیو پبلش ہو گئی! ID: {video_id}")
        comment_url = f"https://facebook.com{video_id}/comments"
        requests.post(comment_url, data={
            "access_token": FB_ACCESS_TOKEN,
            "message": "مارکیٹ کی اگلی اپڈیٹ کس کوائن یا گولڈ پر ہونی چاہیے؟ کمنٹ میں ضرور بتائیں! 📈👇"
        })
        print("Agent 7: انگیجمنٹ بڑھانے کے لیے پہلا کمنٹ پوسٹ کر دیا گیا!")
    else:
        print("اپلوڈ میں مسئلہ:", res)

if __name__ == "__main__":
    topic = agent_1_trend_hunter()
    script, caption = agent_2_and_5_script_seo(topic)
    asyncio.run(agent_3_voiceover(script))
    video_file = agent_4_video_maker("voice.mp3", topic)
    agent_6_and_7_fb_publish_boost(video_file, caption)
