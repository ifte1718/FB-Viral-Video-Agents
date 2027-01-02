import os
import random
import asyncio
import requests
import edge_tts
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips

# ---------- CONFIG ----------
AI_API_KEY = os.environ["GEMINI_API_KEY"]

PIXABAY_API_KEY = os.environ["PIXABAY_API_KEY"]
FB_PAGE_ID = os.environ["FB_PAGE_ID"]
FB_ACCESS_TOKEN = os.environ["FB_ACCESS_TOKEN"]

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    "gemini-2.0-flash:generateContent"
)
PIXABAY_URL = "https://pixabay.com/api/videos/"
FB_VIDEO_URL = f"https://graph-video.facebook.com/v21.0/{FB_PAGE_ID}/videos"

TARGET_W, TARGET_H = 720, 1280
FPS = 24

FALLBACK_SCRIPT = (
    "Did you know that the Eiffel Tower was supposed to be temporary? "
    "Built for the 1889 World's Fair in Paris, it was meant to stand for only "
    "twenty years. Today, it is the most visited paid monument in the world, "
    "attracting nearly seven million visitors every year. "
    "Its iron lattice design was revolutionary, and it still inspires "
    "architects and dreamers across the globe. "
    "History hides incredible stories in plain sight. Follow for more."
)


# ---------- STEP 1: SCRIPT ----------
def generate_script():
    prompt = (
        "Write a viral 25-second English narration script about an intriguing "
        "European historical or architectural fact. Return ONLY the narration "
        "text, no titles, no markdown, no explanations. Keep it engaging, "
        "conversational, and between 55 and 70 words."
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.9, "maxOutputTokens": 256},
    }
    try:
        resp = requests.post(
            GEMINI_URL,
            params={"key": AI_API_KEY},
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        text = " ".join(text.split())
        if len(text) < 30:
            raise ValueError("Generated script too short")
        print(f"[SCRIPT] Generated:\n{text}")
        return text
    except Exception as e:
        print(f"[SCRIPT] Gemini failed ({e}); using fallback script.")
        return FALLBACK_SCRIPT


# ---------- STEP 2: VOICEOVER ----------
async def _tts(text, out_path):
    voices = ["en-US-ChristopherNeural", "en-US-AriaNeural", "en-GB-RyanNeural", "en-US-GuyNeural", "en-GB-SoniaNeural"]
    chosen_voice = random.choice(voices)
    print(f"[VOICE] Using voice: {chosen_voice}")
    communicate = edge_tts.Communicate(text, voice=chosen_voice)
    await communicate.save(out_path)
    


def generate_voiceover(text):
    out_path = "voice.mp3"
    asyncio.run(_tts(text, out_path))
    print(f"[VOICE] Saved {out_path}")
    return out_path
    


# ---------- STEP 3: STOCK CLIPS ----------
def download_clips(query="europe architecture travel", count=4):
    params = {
        "key": PIXABAY_API_KEY,
        "q": query,
        "per_page": 50,
        "video_type": "film",
        "safesearch": "true",
    }
    resp = requests.get(PIXABAY_URL, params=params, timeout=60)
    resp.raise_for_status()
    hits = resp.json().get("hits", [])
    if not hits:
        raise RuntimeError("Pixabay returned no hits")

    random.shuffle(hits)
    clip_paths = []
    for i, hit in enumerate(hits):
        if len(clip_paths) >= count:
            break
        videos = hit.get("videos", {})
        medium = videos.get("medium") or videos.get("small") or videos.get("large")
        if not medium or not medium.get("url"):
            continue
        url = medium["url"]
        path = f"clip_{len(clip_paths)}.mp4"
        try:
            r = requests.get(url, stream=True, timeout=120)
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            if os.path.getsize(path) > 10_000:
                clip_paths.append(path)
                print(f"[CLIP] Downloaded {path}")
            else:
                os.remove(path)
        except Exception as e:
            print(f"[CLIP] Failed download {url}: {e}")

    if len(clip_paths) < count:
        raise RuntimeError(f"Only got {len(clip_paths)} clips, need {count}")
    return clip_paths


# ---------- STEP 4: VIDEO ASSEMBLY ----------
def fit_vertical(clip, w, h):
    """Resize + center-crop to fill (w, h)."""
    clip_ratio = clip.w / clip.h
    target_ratio = w / h
    if clip_ratio > target_ratio:
        clip = clip.resize(height=h)
    else:
        clip = clip.resize(width=w)
    return clip.crop(
        x_center=clip.w / 2,
        y_center=clip.h / 2,
        width=w,
        height=h,
    )


def assemble_video(clip_paths, voice_path):
    voice = AudioFileClip(voice_path)
    total_duration = voice.duration
    per_clip = total_duration / len(clip_paths)

    segments = []
    for path in clip_paths:
        seg = VideoFileClip(path, audio=False).subclip(0, 999999)
        if seg.duration >= per_clip:
            seg = seg.subclip(0, per_clip)
        else:
            # loop to reach exact duration
            loops = int(per_clip // seg.duration) + 1
            seg = concatenate_videoclips([seg] * loops).subclip(0, per_clip)
        seg = fit_vertical(seg, TARGET_W, TARGET_H)
        seg = seg.set_duration(per_clip)
        segments.append(seg)

    final = concatenate_videoclips(segments).set_duration(total_duration)
    final = final.set_audio(voice)

    out_path = "final_viral_video.mp4"
    final.write_videofile(
        out_path,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=2,
        logger=None,
    )
    final.close()
    voice.close()
    for s in segments:
        try:
            s.close()
        except Exception:
            pass
    print(f"[VIDEO] Exported {out_path} ({os.path.getsize(out_path)} bytes)")
    return out_path


# ---------- STEP 5: FACEBOOK UPLOAD ----------
def upload_to_facebook(video_path):
    description = (
        "🏰 A fascinating European fact you probably never knew! "
        "Watch till the end 👀\n"
        "#Europe #History #Architecture #Travel #DidYouKnow #Shorts "
        "#Viral #Facts #EiffelTower #Explore"
    )
    print(f"[FB] Uploading {video_path} to page {FB_PAGE_ID} ...")
    try:
        with open(video_path, "rb") as f:
            files = {"source": (os.path.basename(video_path), f, "video/mp4")}
            data = {
                "access_token": FB_ACCESS_TOKEN,
                "description": description,
                "published": "true",
            }
            resp = requests.post(
                FB_VIDEO_URL,
                data=data,
                files=files,
                timeout=300,
            )
        print(f"[FB] HTTP status: {resp.status_code}")
        print(f"[FB] Response text: {resp.text}")
        return resp
    except Exception as e:
        print(f"[FB] Upload exception: {e}")
        raise


# ---------- MAIN ----------
def main():
    print("=== Agents Pipeline start ===")
    script = generate_script()
    voice_path = generate_voiceover(script)
    clip_paths = download_clips()
    video_path = assemble_video(clip_paths, voice_path)
    upload_to_facebook(video_path)
    print("=== Agents Pipeline done ===")


if __name__ == "__main__":
    main()
