import asyncio
import time
import urllib.parse
import requests
import edge_tts
from PIL import Image
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

story_scenes = [
    {
        "text": "পুরনো ঢাকার এক গলিতে থাকতেন এক রহস্যময় ঘড়ি কারিগর। তার দোকানে ছিল এমন এক অদ্ভুত ঘড়ি, যার কাঁটা ঘুরালে জীবনের কষ্টের সময়গুলো মুহূর্তেই পার হয়ে যেত।",
        "image_prompt": "mysterious old watchmaker in antique clock shop at night, glowing vintage pocket watch, cinematic digital art, vertical 9:16"
    },
    {
        "text": "অধৈর্য স্বভাবের তরুণ রাফি সেই ঘড়িটি কিনে নিল। পরীক্ষার রাতের ভয়, দীর্ঘ ট্রাফিক জ্যাম কিংবা অপেক্ষার বিরক্তি এড়াতে সে বারবার ঘড়ির কাঁটা ঘুরাতে লাগলো।",
        "image_prompt": "young South Asian man holding glowing magical golden pocket watch in busy city street, time swirl effect, digital illustration, vertical 9:16"
    },
    {
        "text": "কিন্তু কয়েক মাসের মধ্যেই রাফি চমকে উঠলো। আয়নায় তাকিয়ে সে দেখলো, তার চুল সাদা হয়ে গেছে এবং সে বয়সের ভারে বৃদ্ধ হয়ে পড়েছে!",
        "image_prompt": "shocked young man looking into antique mirror seeing reflection as an old man with white hair, dramatic moody lighting, digital art, vertical 9:16"
    },
    {
        "text": "অপেক্ষা আর সংগ্রামের সময়গুলোকে তাড়াহুড়ো করে পার করতে গিয়ে সে নিজের পুরো জীবনটাই হারিয়ে ফেলেছিল। ঘড়িটি শিক্ষা দিল—জীবনের আসল স্বাদ লুকিয়ে থাকে ধৈর্য আর প্রতিটি মুহূর্ত অনুভব করার মাঝে।",
        "image_prompt": "old man sitting peacefully by a window watching golden sunrise with a pocket watch on table, hopeful cinematic art, vertical 9:16"
    }
]

VOICE = "bn-BD-PradeepNeural"

def download_or_fallback_image(prompt, image_file, index):
    encoded_prompt = urllib.parse.quote(prompt)
    image_url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=720&height=1280&nologo=true&seed={index + 10}"
    
    try:
        response = requests.get(image_url, timeout=90)
        if response.status_code == 200 and len(response.content) > 1000:
            with open(image_file, 'wb') as f:
                f.write(response.content)
            return
    except Exception as e:
        print(f"Image download warning: {e}")

    # যদি ফ্রি AI সার্ভার ব্যস্ত থাকে, তবে ব্যাকআপ ব্যাকগ্রাউন্ড তৈরি হবে যাতে ভিডিও আটকে না যায়
    colors = [(25, 35, 60), (45, 25, 55), (20, 50, 50), (60, 35, 25)]
    img = Image.new("RGB", (720, 1280), color=colors[index % len(colors)])
    img.save(image_file)

async def create_scene(index, scene):
    audio_file = f"audio_{index}.mp3"
    image_file = f"image_{index}.jpg"
    
    communicate = edge_tts.Communicate(scene["text"], VOICE)
    await communicate.save(audio_file)
    
    download_or_fallback_image(scene["image_prompt"], image_file, index)
        
    audio_clip = AudioFileClip(audio_file)
    image_clip = ImageClip(image_file).with_duration(audio_clip.duration)
    video_clip = image_clip.with_audio(audio_clip)
    
    return video_clip

async def main():
    clips = []
    for i, scene in enumerate(story_scenes):
        print(f"Scene {i+1} তৈরি হচ্ছে...")
        clip = await create_scene(i, scene)
        clips.append(clip)
        if i < len(story_scenes) - 1:
            time.sleep(5)
        
    final_video = concatenate_videoclips(clips, method="compose")
    final_video.write_videofile("bangla_story_short.mp4", fps=24, codec="libx264", audio_codec="aac")
    print("ভিডিও তৈরি সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
