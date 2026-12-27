import asyncio
import io
import time
import urllib.parse
import requests
import edge_tts
from PIL import Image
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

story_scenes = [
    {
        "text": "পুরনো ঢাকার এক গলিতে থাকতেন এক রহস্যময় ঘড়ি কারিগর। তার দোকানে ছিল এমন এক অদ্ভুত ঘড়ি, যার কাঁটা ঘুরালে জীবনের কষ্টের সময়গুলো মুহূর্তেই পার হয়ে যেত।",
        "image_prompt": "mysterious old watchmaker in antique clock shop at night, glowing vintage pocket watch, cinematic digital art",
        "fallback_keyword": "antique pocket watch"
    },
    {
        "text": "অধৈর্য স্বভাবের তরুণ রাফি সেই ঘড়িটি কিনে নিল। পরীক্ষার রাতের ভয়, দীর্ঘ ট্রাফিক জ্যাম কিংবা অপেক্ষার বিরক্তি এড়াতে সে বারবার ঘড়ির কাঁটা ঘুরাতে লাগলো।",
        "image_prompt": "young South Asian man holding glowing magical golden pocket watch in busy city street, time swirl effect, digital art",
        "fallback_keyword": "vintage clock hands"
    },
    {
        "text": "কিন্তু কয়েক মাসের মধ্যেই রাফি চমকে উঠলো। আয়নায় তাকিয়ে সে দেখলো, তার চুল সাদা হয়ে গেছে এবং সে বয়সের ভারে বৃদ্ধ হয়ে পড়েছে!",
        "image_prompt": "shocked man looking into antique mirror seeing reflection as old man with white hair, dramatic moody lighting, digital art",
        "fallback_keyword": "antique mirror"
    },
    {
        "text": "অপেক্ষা আর সংগ্রামের সময়গুলোকে তাড়াহুড়ো করে পার করতে গিয়ে সে নিজের পুরো জীবনটাই হারিয়ে ফেলেছিল। ঘড়িটি শিক্ষা দিল—জীবনের আসল স্বাদ লুকিয়ে থাকে ধৈর্য আর প্রতিটি মুহূর্ত অনুভব করার মাঝে।",
        "image_prompt": "old man sitting peacefully by window watching golden sunrise with pocket watch on table, hopeful cinematic art",
        "fallback_keyword": "sunrise window"
    }
]

VOICE = "bn-BD-PradeepNeural"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
}

def save_resized_vertical(image_bytes, image_file):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img = img.resize((720, 1280), Image.Resampling.LANCZOS)
    img.save(image_file, "JPEG", quality=90)

def get_scene_image(scene, image_file, index):
    # ১. প্রধান চেষ্টা: Pollinations AI ইমেজ (ব্রাউজার হেডারসহ)
    encoded_prompt = urllib.parse.quote(scene["image_prompt"])
    ai_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=768&height=1024&nologo=true&seed={index + 25}"
    
    try:
        print(f"Scene {index+1}: AI ছবি তৈরি হচ্ছে...")
        res = requests.get(ai_url, headers=HEADERS, timeout=90)
        if res.status_code == 200 and "image" in res.headers.get("Content-Type", ""):
            save_resized_vertical(res.content, image_file)
            print(f"Scene {index+1}: AI ছবি সফলভাবে সেভ হয়েছে!")
            return
    except Exception as e:
        print(f"AI image warning: {e}")

    # ২. দ্বিতীয় ব্যাকআপ: Wikimedia থেকে রিয়েল ছবি খোঁজা
    try:
        wiki_api = "https://wikimedia.org"
        params = {
            "action": "query",
            "generator": "search",
            "gsrsearch": f"filetype:bitmap {scene['fallback_keyword']}",
            "gsrnamespace": 6,
            "gsrlimit": 3,
            "prop": "imageinfo",
            "iiprop": "url",
            "iiurlwidth": 800,
            "format": "json"
        }
        w_res = requests.get(wiki_api, params=params, headers=HEADERS, timeout=30).json()
        pages = w_res.get("query", {}).get("pages", {})
        for page in pages.values():
            thumb_url = page.get("imageinfo", [{}])[0].get("thumburl")
            if thumb_url:
                img_data = requests.get(thumb_url, headers=HEADERS, timeout=30).content
                save_resized_vertical(img_data, image_file)
                print(f"Scene {index+1}: ব্যাকআপ ছবি সেভ হয়েছে!")
                return
    except Exception as e:
        print(f"Backup image warning: {e}")

    # ৩. সর্বশেষ ব্যাকআপ রঙ
    img = Image.new("RGB", (720, 1280), color=(30, 40, 65))
    img.save(image_file)

async def create_scene(index, scene):
    audio_file = f"audio_{index}.mp3"
    image_file = f"image_{index}.jpg"
    
    communicate = edge_tts.Communicate(scene["text"], VOICE)
    await communicate.save(audio_file)
    
    get_scene_image(scene, image_file, index)
        
    audio_clip = AudioFileClip(audio_file)
    image_clip = ImageClip(image_file).with_duration(audio_clip.duration)
    return image_clip.with_audio(audio_clip)

async def main():
    clips = []
    for i, scene in enumerate(story_scenes):
        clip = await create_scene(i, scene)
        clips.append(clip)
        if i < len(story_scenes) - 1:
            print("পরবর্তী ছবির জন্য ৪৬ সেকেন্ড অপেক্ষা করা হচ্ছে...")
            time.sleep(46)
        
    final_video = concatenate_videoclips(clips, method="compose")
    final_video.write_videofile("bangla_story_short.mp4", fps=24, codec="libx264", audio_codec="aac")
    print("ভিডিও তৈরি সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
