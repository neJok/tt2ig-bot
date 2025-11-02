# 🎬 TikTok → Instagram (Telegram Bot)
A **Telegram bot** built with [aiogram](https://docs.aiogram.dev/) that downloads TikTok videos using [yt-dlp](https://github.com/yt-dlp/yt-dlp) and uploads them to Instagram via [instagrapi](https://github.com/adw0rd/instagrapi).  
Send a TikTok link — get it posted on Instagram automatically. 🚀  

---

## ✨ Features
- 📥 Download TikTok videos (no watermark when possible)  
- 🎞️ Upload to Instagram as **Reels** or regular videos  
- 💬 Real-time progress messages in Telegram  
- ⚙️ Easy `.env` configuration  
- 🧠 Saves session data to reduce login prompts  

---

## 🧩 Requirements
```bash
pip install -r requirements.txt
````

---

## **⚙️ Configuration**

  

Create a .env file in the project root:

```
TG_BOT_TOKEN=your_telegram_bot_token
IG_USERNAME=your_instagram_username
IG_PASSWORD=your_instagram_password
IG_SETTINGS_PATH=./ig_settings.json
USE_REELS=true
```

🧾 **Options**

- USE_REELS=true → uploads as Reels
    
- USE_REELS=false → uploads as a regular video
    

---

## **🚀 Run the bot**

```
python bot.py
```

---

## **💡 How it works**

1. Send a TikTok link to your Telegram bot.
    
2. Bot downloads the video using **yt-dlp**.
    
3. Sends the video back to you in Telegram.
    
4. Uploads it to Instagram automatically.
    
5. Updates the Telegram message with the final **Instagram link**. 🔗
    

---

## **🧰 Tech Stack**

- 🐍 Python 3.10+
    
- 🤖 aiogram
    
- 📸 instagrapi
    
- 📥 yt-dlp
    
- 🎬 moviepy
    
- ⚙️ python-dotenv
    