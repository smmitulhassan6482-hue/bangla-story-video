import asyncio
import os
import urllib.parse
import requests
import edge_tts
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

# আপনার গল্পের দৃশ্য ও সংলাপ (প্রতিবার নতুন গল্পের জন্য শুধু এই অংশটুকু পরিবর্তন করবেন)
story_scenes = [
    {
        "text": "পুরনো ঢাকার এক গলিতে থাকতেন এক রহস্যময় ঘড়ি কারিগর। তার দোকানে ছিল এমন এক অদ্ভুত ঘড়ি, যার কাঁটা ঘুরালে জীবনের কষ্টের সময়গুলো মুহূর্তেই পার হয়ে যেত।",
        "image_prompt": "A mysterious old watchmaker in an antique clock shop in old Dhaka at night, glowing vintage pocket watch on table, warm lantern light, cinematic digital art, vertical 9:16"
    },
    {
        "text": "অধৈর্য স্বভাবের তরুণ রাফি সেই ঘড়িটি কিনে নিল। পরীক্ষার রাতের ভয়, দীর্ঘ ট্রাফিক জ্যাম কিংবা অপেক্ষার বিরক্তি এড়াতে সে বারবার ঘড়ির কাঁটা ঘুরাতে লাগলো।",
        "image_prompt": "A young South Asian man turning the hands of a glowing magical golden pocket watch in a busy city street, time warp swirl effect around him, fantasy digital illustration, vertical 9:16"
    },
    {
        "text": "কিন্তু কয়েক মাসের মধ্যেই রাফি চমকে উঠলো। আয়নায় তাকিয়ে সে দেখলো, তার চুল সাদা হয়ে গেছে এবং সে বয়সের ভারে বৃদ্ধ হয়ে পড়েছে!",
        "image_prompt": "A shocked young man looking into an antique mirror seeing his reflection as an old man with white hair, dramatic moody lighting, emotional digital painting, vertical 9:16"
    },
    {
        "text": "অপেক্ষা আর সংগ্রামের সময়গুলোকে তাড়াহুড়ো করে পার করতে গিয়ে সে নিজের পুরো জীবনটাই হারিয়ে ফেলেছিল। ঘড়িটি শিক্ষা দিল—জীবনের আসল স্বাদ লুকিয়ে থাকে ধৈর্য আর প্রতিটি মুহূর্ত অনুভব করার মাঝে।",
        "image_prompt": "An old man sitting peacefully by a window watching the sunrise with a broken pocket watch on the table, hopeful golden morning rays, cinematic art, vertical 9:16"
    }
]


VOICE = "bn-BD-NabanitaNeural" # বাংলাদেশি মেয়েদের কণ্ঠ (ছেলেদের কণ্ঠের জন্য: bn-BD-PradeepNeural)

async def create_scene(index, scene):
    audio_file = f"audio_{index}.mp3"
    image_file = f"image_{index}.jpg"
    
    # ১. বাংলা ভয়েসওভার তৈরি
    communicate = edge_tts.Communicate(scene["text"], VOICE)
    await communicate.save(audio_file)
    
    # ২. গল্পের দৃশ্য অনুযায়ী ফ্রি AI ছবি তৈরি
    encoded_prompt = urllib.parse.quote(scene["image_prompt"])
    image_url = f"https://pollinations.ai{encoded_prompt}?width=1080&height=1920&nologo=true"
    
    img_data = requests.get(image_url, timeout=60).content
    with open(image_file, 'wb') as f:
        f.write(img_data)
        
    # ৩. ছবি ও অডিও জুড়ে ভিডিও ক্লিপ তৈরি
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
        
    final_video = concatenate_videoclips(clips, method="compose")
    final_video.write_videofile("bangla_story_short.mp4", fps=24, codec="libx264", audio_codec="aac")
    print("ভিডিও তৈরি সম্পন্ন হয়েছে!")

if __name__ == "__main__":
    asyncio.run(main())
