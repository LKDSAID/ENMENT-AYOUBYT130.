import os, tempfile
from flask import Flask, request, send_file, jsonify
import yt_dlp

app = Flask(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
HOSTS = ("https://www.youtube.com/", "https://youtube.com/", "https://m.youtube.com/", "https://youtu.be/")

@app.get("/")
def home():
    return send_file(os.path.join(HERE, "index.html"))

@app.get("/api/download")
def download():
    url = request.args.get("url", "")
    mode = request.args.get("mode", "video")
    q = request.args.get("quality", "720")
    if not url.startswith(HOSTS) or not q.isdigit():
        return jsonify(error="bad request"), 400

    tmp = tempfile.TemporaryDirectory()
    opts = {"outtmpl": os.path.join(tmp.name, "%(title).80s.%(ext)s"), "noplaylist": True}
    if mode == "audio":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]
    else:
        opts["format"] = f"bv*[height<={q}]+ba/b[height<={q}]"
        opts["merge_output_format"] = "mp4"
    try:
        with yt_dlp.YoutubeDL(opts) as y:
            y.download([url])
        path = os.path.join(tmp.name, os.listdir(tmp.name)[0])
        res = send_file(path, as_attachment=True)
    except Exception as e:
        tmp.cleanup()
        return jsonify(error=str(e)), 500
    res.call_on_close(tmp.cleanup)
    return res

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
