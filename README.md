# DocuSpeaker 🎙️📄

**DocuSpeaker** is a voice-first AI web application designed to help non-literate individuals and elders understand printed or handwritten documents, newspapers, bills, and medical prescriptions by listening to simplified explanations in their own regional language.

---

## ✨ Key Features

- **Zero-Text Accessible Interface:** Large, color-coded visual icons for camera capture, voice recording, and audio replay—requiring zero reading ability.
- **Multilingual Document Understanding:** Reads printed or handwritten documents in any language and explains them in polite, everyday spoken **Telugu (తెలుగు), Hindi (हिन्दी), Tamil (தமிழ்), Kannada (ಕನ್ನಡ), or English**.
- **Interactive Voice Q&A:** Users can tap the microphone button to ask follow-up questions in their native language and receive spoken answers strictly grounded in the uploaded document.
- **Natural Neural Speech:** Uses `edge-tts` Indian neural voices (`te-IN-ShrutiNeural`, `hi-IN-SwaraNeural`, etc.) for clear, human-like audio playback.
- **Optimized Mobile Performance:** Compresses camera photos in memory using `Pillow` and automatically cleans up temporary `.mp3` files on the server.

---

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask
- **AI & Speech Pipeline:** Google Gemini API (`gemini-3.5-flash-lite`), `edge-tts`, Pillow (`PIL`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (`MediaRecorder` & `Fetch` APIs)

---

## 📂 Project Structure

```text
DocuSpeaker/
├── app.py                # Flask REST backend, Gemini multimodal integration & neural TTS
├── requirements.txt      # Python package dependencies
├── templates/
│   └── index.html        # Accessible mobile-first UI layout
└── static/
    ├── style.css         # Glassmorphic styling, scanner beam & audio waveform animations
    └── script.js         # Camera capture, microphone recording & async API calls
```

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd DocuSpeaker
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your API key:**
   Create a `.env` file in the root folder and add your Google Gemini API key:
   ```text
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Start the application:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.
