from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import FileResponse
import yt_dlp
import uvicorn
import os
import uuid
import time
import threading
import subprocess
import sys

# --- إعدادات النظام ---
app = FastAPI()

# تنظيف الملفات
def remove_file(path: str):
    try:
        if os.path.exists(path):
            os.remove(path)
            print(f"🗑️ Cleaned: Deleted {path}")
    except: pass

def garbage_collector():
    while True:
        try:
            now = time.time()
            for f in os.listdir("."):
                if f.startswith("proxy_") and f.endswith(".mp4"):
                    if os.stat(f).st_mtime < now - 1800: # 30 دقيقة
                        os.remove(f)
        except: pass
        time.sleep(3600)

threading.Thread(target=garbage_collector, daemon=True).start()

# --- نقطة التحميل بجودة 4K/1080p ---
@app.get("/download_auto_delete")
async def download_high_quality(url: str, background_tasks: BackgroundTasks):
    file_id = f"proxy_{uuid.uuid4().hex}.mp4"
    print(f"📩 Request for High Quality: {url}")
    
    # --- التعديل هنا (سر الجودة) ---
    ydl_opts = {
        # بنقوله هات أحسن فيديو + أحسن صوت
        'format': 'bestvideo+bestaudio/best', 
        # وادمجهم في ملف MP4
        'merge_output_format': 'mp4',
        'outtmpl': file_id,
        'quiet': True,
        'no_warnings': True,
        # استخدام ffmpeg للدمج (لازم يكون متسطب عالسيرفر او جنبه)
    }

    try:
        print("⏳ Server: Downloading & Merging (Please Wait)...")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        if os.path.exists(file_id):
            print("🚀 Ready! Sending High Quality file...")
            background_tasks.add_task(remove_file, file_id)
            return FileResponse(file_id, filename="HQ_Video.mp4", media_type="video/mp4")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        if os.path.exists(file_id): os.remove(file_id)
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    # التأكد من وجود ffmpeg (مهم جداً للدمج)
    # لو مش موجود بنحاول نحمله (اختياري)
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except:
        print("⚠️ Warning: FFmpeg not found! Ensure ffmpeg.exe is next to server.py")

    print("🚀 HQ Server Started...")
    uvicorn.run(app, host="127.0.0.1", port=8000)