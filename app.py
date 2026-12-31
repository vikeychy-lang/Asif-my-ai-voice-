import asyncio
import io
from flask import Flask, render_template, request, send_file, jsonify
import edge_tts

app = Flask(__name__)

VOICES = {
    "Bangla (Bangladesh)": [
        {"id": "bn-BD-PradeepNeural", "name": "Pradeep (Male - Deep & Clear)"},
        {"id": "bn-BD-NabanitaNeural", "name": "Nabanita (Female - Sweet & Natural)"}
    ],
    "Bangla (India)": [
        {"id": "bn-IN-BashkarNeural", "name": "Bashkar (Male - Storytelling)"},
        {"id": "bn-IN-TanishaaNeural", "name": "Tanishaa (Female - Expressive)"}
    ],
    "Hindi": [
        {"id": "hi-IN-MadhurNeural", "name": "Madhur (Male - Natural)"},
        {"id": "hi-IN-SwaraNeural", "name": "Swara (Female - Clear)"}
    ],
    "English": [
        {"id": "en-US-ChristopherNeural", "name": "Christopher (Male - Documentary)"},
        {"id": "en-US-AriaNeural", "name": "Aria (Female - Expressive)"},
        {"id": "en-GB-RyanNeural", "name": "Ryan (Male - British)"}
    ]
}

async def generate_audio_bytes(text, voice, rate, pitch):
    communicate = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    audio_stream = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_stream.write(chunk["data"])
    audio_stream.seek(0)
    return audio_stream

@app.route("/")
def index():
    return render_template("index.html", voices=VOICES)

@app.route("/generate", methods=["POST"])
def generate():
    try:
        data = request.json
        text = data.get("text", "").strip()
        voice = data.get("voice", "bn-BD-PradeepNeural")
        rate_val = int(data.get("rate", 0))
        pitch_val = int(data.get("pitch", 0))

        if not text:
            return jsonify({"error": "দয়া করে কিছু লেখা দিন!"}), 400

        rate_str = f"+{rate_val}%" if rate_val >= 0 else f"{rate_val}%"
        pitch_str = f"+{pitch_val}Hz" if pitch_val >= 0 else f"{pitch_val}Hz"

        audio_bytes = asyncio.run(generate_audio_bytes(text, voice, rate_str, pitch_str))
        return send_file(
            audio_bytes,
            mimetype="audio/mpeg",
            as_attachment=False,
            download_name="voiceover.mp3"
        )
    except Exception as e:
        return jsonify({"error": f"ভয়েস তৈরি করতে সমস্যা হয়েছে: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5000)
