from flask import Flask, request, jsonify, send_from_directory, send_file, abort
from flask_cors import CORS
import time
import yt_dlp
import re
import os
import sys
import threading
import io
import contextlib

app = Flask(__name__)
CORS(app)

DOWNLOAD_DIR = 'downloads'
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>|#]', '', name)

def download_youtube_audio(url, output_path=DOWNLOAD_DIR, default_filename='downloaded_audio'):
    DOWNLOAD_DIR = os.path.join("D:/يوسف عجيبة/رابط صوت", "downloads")
    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(DOWNLOAD_DIR, '%(id)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'quiet': True,
        'no_warnings': True,
        'noplaylist': True,
    }

    print("🎯 سيتم حفظ الملف في:", ydl_opts['outtmpl'])

    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

    video_id = sanitize_filename(info.get("id", default_filename))
    filename = f'{video_id}.mp3'
    return filename

# def download_youtube_audio(url, filename):
#     ydl_opts = {
#         'format': 'bestaudio/best',
#         'outtmpl': os.path.join(DOWNLOAD_DIR, f'{filename}.%(ext)s'),
#         'postprocessors': [{
#             'key': 'FFmpegExtractAudio',
#             'preferredcodec': 'mp3',
#             'preferredquality': '192',
#         }],
#         'quiet': True,
#         'no_warnings': True,
#         'noplaylist': True
#     }

#     with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#         ydl.download([url])

import os
import subprocess

def download_youtube_audio_silent(url, output_path="downloads"):
    os.makedirs(output_path, exist_ok=True)
    cmd = [
        "yt-dlp",
        "-x", "--audio-format", "mp3",
        "-o", os.path.join(output_path, "%(id)s.%(ext)s"),
        "--quiet",
        "--no-warnings",
        url
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

@app.route("/تحميل")
def تحميل():
    url = request.args.get("url")
    if not url:
        return jsonify({"خطأ": "لا يوجد رابط"}), 400

    video_id = url.split("/")[-1]
    filename = f"{video_id}.mp3"
    full_path = os.path.join(DOWNLOAD_DIR, filename)

    if os.path.exists(full_path):
        return jsonify({"المسار": f"ملف/{filename}", "جاهز": True})

    # شغل التحميل في الخلفية
    threading.Thread(target=download_youtube_audio_silent, args=(url, DOWNLOAD_DIR)).start()

    return jsonify({"المسار": f"ملف/{filename}", "جاهز": False})

# @app.route('/تحميل', methods=['GET'])
# def تحميل_الصوت():
#     youtube_url = request.args.get('url')
#     if not youtube_url:
#         return jsonify({'خطأ': 'يرجى تمرير رابط يوتيوب عبر ?url=...'}), 400

#     try:
#         # استخراج اسم الفيديو بدون تحميل
#         with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
#             info = ydl.extract_info(youtube_url, download=False)
#             video_id = sanitize_filename(info.get("id", "downloaded_audio"))

#         filename = f"{video_id}.mp3"
#         filepath = os.path.join(DOWNLOAD_DIR, filename)

#         if not os.path.exists(filepath):
#             # تحميل الملف في الخلفية إذا لم يكن موجوداً
#             threading.Thread(target=download_youtube_audio, args=(youtube_url, video_id)).start()

#         return jsonify({'المسار': f'ملف/{filename}'})
#     except Exception as e:
#         return jsonify({'خطأ': str(e)}), 500

@app.route("/ملف/<filename>")
def serve_audio(filename):
    file_path = os.path.join(DOWNLOAD_DIR, filename)
    print("📁 محاولة تقديم:", file_path)

    max_wait = 15  # عدد الثواني اللي هينتظرها كحد أقصى
    waited = 0
    while not os.path.isfile(file_path) and waited < max_wait:
        time.sleep(1)
        waited += 1

    if os.path.isfile(file_path):
        return send_file(file_path)
    else:
        return abort(404, description="الملف غير موجود بعد الانتظار.")

# @app.route('/ملف/<filename>')
# def serve_file(filename):
#     filepath = os.path.abspath(os.path.join(DOWNLOAD_DIR, filename))
#     print("📁 محاولة تقديم:", filepath)

#     if not os.path.isfile(filepath):
#         print("❌ الملف غير موجود فعليًا:", filepath)
#         return "الملف غير موجود", 404

#     return send_file(filepath, as_attachment=True)

# @app.route('/ملف/<filename>')
# def serve_file(filename):
#     return send_from_directory(DOWNLOAD_DIR, filename)

if __name__ == '__main__':
    app.run(debug=True)
