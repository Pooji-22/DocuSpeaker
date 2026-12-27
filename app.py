import os
import time
import asyncio
import edge_tts
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image

load_dotenv()

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
client = genai.Client()

LANGUAGE_CONFIG = {
    "te": {"name": "Telugu", "voice": "te-IN-ShrutiNeural"},
    "hi": {"name": "Hindi", "voice": "hi-IN-SwaraNeural"},
    "ta": {"name": "Tamil", "voice": "ta-IN-PallaviNeural"},
    "kn": {"name": "Kannada", "voice": "kn-IN-SapnaNeural"},
    "en": {"name": "English", "voice": "en-IN-NeerjaNeural"},
}

NO_SPEECH_MESSAGES = {
    "te": "మీ ప్రశ్న వినిపించలేదు. మళ్ళీ మైక్ బటన్ నొక్కి అడగండి.",
    "hi": "आपका सवाल सुनाई नहीं दिया। कृपया माइक बटन दबाकर फिर से पूछें।",
    "ta": "உங்கள் கேள்வி கேட்கவில்லை. மீண்டும் மைக் பொத்தானை அழுத்தி கேளுங்கள்.",
    "kn": "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಕೇಳಿಸಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಮೈಕ್ ಒತ್ತಿ ಕೇಳಿ.",
    "en": "I could not hear your question. Please press the mic button and ask again."
}

def cleanup_old_audio(folder="static", max_age_seconds=300):
    if not os.path.exists(folder):
        return
    now = time.time()
    for fname in os.listdir(folder):
        if fname.startswith("voice_") and fname.endswith(".mp3"):
            fpath = os.path.join(folder, fname)
            if now - os.path.getmtime(fpath) > max_age_seconds:
                try:
                    os.remove(fpath)
                except OSError:
                    pass

async def generate_neural_voice(text, voice_name, output_path):
    communicate = edge_tts.Communicate(text, voice_name, rate="-5%")
    await communicate.save(output_path)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/explain", methods=["POST"])
def explain_document():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    audio_file = request.files.get("audio")
    lang_code = request.form.get("language", "te")
    config = LANGUAGE_CONFIG.get(lang_code, LANGUAGE_CONFIG["te"])
    lang_name = config["name"]
    voice_name = config["voice"]

    try:
        cleanup_old_audio()

        img = Image.open(file.stream)
        img.thumbnail((1024, 1024))
        contents = [img]

        style_rules = (
            f"Use polite, respectful, and simple everyday spoken {lang_name} (standard conversational language "
            f"that any common person easily understands). "
            f"DO NOT use overly formal textbook/news words, and DO NOT use overly rustic slang or address the user "
            f"with words like 'ayya', 'amma', or 'babu'. Start explaining the document directly and respectfully. "
            f"If a common English word like 'bank', 'doctor', 'tablet', 'last date', or 'bill' is clearer, "
            f"write it naturally in {lang_name} script. "
            f"CRITICAL: Write your entire answer strictly in {lang_name} script only, in smooth spoken paragraphs "
            f"without any bullet points, numbers, or asterisks."
            f"dont prolong the answer unnecessarily. Keep it concise and to the point."
        )

        if audio_file:
            user_voice = types.Part.from_bytes(
                data=audio_file.read(),
                mime_type="audio/webm"
            )
            contents.append(user_voice)
            prompt = (
                f"Listen carefully to the user's spoken audio. "
                f"1. If the audio is unclear, noisy, or you cannot understand what they asked, "
                f"DO NOT explain or summarize the document. Say ONLY in polite {lang_name}: "
                f"'{NO_SPEECH_MESSAGES.get(lang_code, NO_SPEECH_MESSAGES['te'])}' "
                f"dont prolong the answer unnecessarily. Keep it concise and to the point. "
                f"DO NOT guess or summarize the document. Say ONLY in polite {lang_name}: "
                f"just answer for what they asked."
                f"3. ONLY if they asked a clear question directly about this document image, answer that specific question. "
                + style_rules
            )

            
        else:
            prompt = (
                f"Look at this document and explain what this paper is about, any money/amount, "
                f"and what action they need to take. "
                f"dont prolong the answer unnecessarily. Keep it concise and to the point. "
                + style_rules

            )

        contents.append(prompt)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=contents
        )

        clean_text = response.text.replace("*", "").replace("#", "").strip()

        filename = f"voice_{int(time.time())}.mp3"
        audio_path = os.path.join("static", filename)
        asyncio.run(generate_neural_voice(clean_text, voice_name, audio_path))

        return jsonify({
            "explanation": clean_text,
            "audio_url": f"/static/{filename}"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/no-speech", methods=["POST"])
def handle_no_speech():
    lang_code = request.form.get("language", "te")
    config = LANGUAGE_CONFIG.get(lang_code, LANGUAGE_CONFIG["te"])
    message = NO_SPEECH_MESSAGES.get(lang_code, NO_SPEECH_MESSAGES["te"])

    try:
        cleanup_old_audio()
        filename = f"voice_{int(time.time())}.mp3"
        audio_path = os.path.join("static", filename)
        asyncio.run(generate_neural_voice(message, config["voice"], audio_path))
        return jsonify({"audio_url": f"/static/{filename}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True)
