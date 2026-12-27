let selectedLang = "te";
let selectedImageFile = null;
let currentAudio = null;
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;
let isFetching = false;

const imageInput = document.getElementById("imageInput");
const viewport = document.getElementById("viewport");
const cameraBtn = document.getElementById("cameraBtn");
const micBtn = document.getElementById("micBtn");
const replayBtn = document.getElementById("replayBtn");
const preview = document.getElementById("preview");
const placeholder = document.getElementById("placeholder");
const statusDot = document.getElementById("statusDot");
const statusText = document.getElementById("statusText");
const waveform = document.getElementById("waveform");

function setStatus(state, label) {
  statusDot.className = "pulse-dot " + state;
  statusText.textContent = label;
}

function stopCurrentAudio() {
  if (currentAudio) {
    currentAudio.pause();
    currentAudio.currentTime = 0;
    currentAudio.onended = null;
    currentAudio = null;
  }
  waveform.classList.remove("active");
}

document.querySelectorAll(".lang-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    if (isRecording) return;
    stopCurrentAudio();
    document.querySelectorAll(".lang-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    selectedLang = btn.dataset.lang;
    if (selectedImageFile) sendToBackend(null);
  });
});

cameraBtn.addEventListener("click", () => {
  if (!isRecording) imageInput.click();
});

viewport.addEventListener("click", () => {
  if (!isRecording) imageInput.click();
});

imageInput.addEventListener("change", () => {
  if (imageInput.files && imageInput.files.length > 0) {
    selectedImageFile = imageInput.files.item(0);
    preview.src = URL.createObjectURL(selectedImageFile);
    preview.style.display = "block";
    placeholder.style.display = "none";
    micBtn.disabled = false;
    sendToBackend(null);
  }
});

// Tap once to start listening -> Tap again to stop & send
micBtn.addEventListener("click", async () => {
  if (isFetching || !selectedImageFile) return;

  if (!isRecording) {
    stopCurrentAudio();
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder = new MediaRecorder(stream);
      audioChunks = new Array();

      mediaRecorder.ondataavailable = e => {
        if (e.data && e.data.size > 0) audioChunks.push(e.data);
      };

      mediaRecorder.onstop = () => {
        stream.getTracks().forEach(track => track.stop());
        const audioBlob = new Blob(audioChunks, { type: "audio/webm" });
        sendToBackend(audioBlob);
      };

      mediaRecorder.start();
      isRecording = true;
      micBtn.classList.add("recording");
      setStatus("busy", "Listening... tap mic to stop");
    } catch (err) {
      setStatus("error", "Allow mic in browser");
    }
  } else {
    isRecording = false;
    micBtn.classList.remove("recording");
    mediaRecorder.stop();
  }
});

replayBtn.addEventListener("click", () => {
  if (currentAudio && !isRecording) {
    currentAudio.pause();
    currentAudio.currentTime = 0;
    currentAudio.play();
  }
});

async function sendToBackend(audioBlob) {
  if (!selectedImageFile || isFetching) return;
  isFetching = true;

  stopCurrentAudio();
  setStatus("busy", "Analyzing...");
  viewport.classList.add("scanning");
  replayBtn.disabled = true;

  const formData = new FormData();
  formData.append("image", selectedImageFile);
  formData.append("language", selectedLang);
  if (audioBlob) {
    formData.append("audio", audioBlob, "question.webm");
  }

  try {
    const response = await fetch("/explain", { method: "POST", body: formData });
    const data = await response.json();
    viewport.classList.remove("scanning");

    if (data.audio_url) {
      setStatus("ready", "Speaking...");
      currentAudio = new Audio(data.audio_url);
      replayBtn.disabled = false;

      currentAudio.onplay = () => waveform.classList.add("active");
      currentAudio.onended = () => {
        waveform.classList.remove("active");
        setStatus("ready", "Tap mic to ask");
      };
      await currentAudio.play();
    } else {
      setStatus("error", "Error reading");
    }
  } catch (err) {
    viewport.classList.remove("scanning");
    setStatus("error", "Network error");
  } finally {
    isFetching = false;
  }
}
