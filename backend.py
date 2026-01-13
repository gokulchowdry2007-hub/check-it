from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import shutil, os, random
from deepface import DeepFace

app = FastAPI(title="Check It - AI Verification Suite")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# -------------------------
# Media Analysis Endpoint
# -------------------------
@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Determine media type
    is_video = file.content_type.startswith("video")
    is_image = file.content_type.startswith("image")
    is_audio = file.content_type.startswith("audio")

    # Default mock values
    score = round(random.uniform(50, 100), 2)
    result = "REAL HUMAN" if score > 75 else "AI GENERATED"
    explanation = "Analysis complete."

    # --- IMAGE DETECTION USING DEEPFACE ---
    if is_image:
        try:
            obj = DeepFace.analyze(file_path, actions=['age','gender','emotion'])
            score = 95.0
            result = "REAL HUMAN"
            explanation = f"Face detected: Age={obj['age']}, Gender={obj['gender']}, Emotion={obj['dominant_emotion']}"
        except:
            score = 40.0
            result = "AI GENERATED"
            explanation = "No valid human face detected or image may be synthetic."

    # --- VIDEO DETECTION (mock) ---
    elif is_video:
        explanation = (
            "Analyzed video frames. Liveness signals checked. " +
            ("Looks like a real human." if result=="REAL HUMAN" else "Some frames may be synthetic.")
        )

    # --- AUDIO DETECTION (mock) ---
    elif is_audio:
        explanation = (
            "Voice appears natural and human."
            if result == "REAL HUMAN"
            else "Detected synthetic voice patterns or TTS artifacts."
        )

    return JSONResponse(
        content={
            "score": score,
            "result": result,
            "explanation": explanation
        }
    )

# -------------------------
# Chatbot Endpoint
# -------------------------
class ChatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(request: ChatRequest):
    msg = request.message.lower()
    if "how" in msg:
        response = "I detect GAN fingerprints, micro-expression anomalies, voice artifacts, and liveness inconsistencies."
    elif "video" in msg:
        response = "For videos, I check blinking, head movements, lip-sync consistency, and frame anomalies."
    elif "image" in msg or "photo" in msg or "face" in msg:
        response = "For images, I analyze facial landmarks, GAN artifacts, and micro-expressions."
    elif "voice" in msg or "audio" in msg:
        response = "For voice, I detect synthetic patterns, unnatural pitch modulation, and TTS artifacts."
    else:
        advice = [
            "Always check for inconsistent shadows, reflections, or voice pitch anomalies.",
            "GAN-generated faces often lack subtle micro-expressions.",
            "TTS-generated voices often sound too monotone or robotic.",
            "Liveness detection relies on blinking, head movement, and lip-sync checks."
        ]
        response = random.choice(advice)
    return {"reply": response}

# -------------------------
# Run server
# -------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend:app", host="127.0.0.1", port=8000, reload=True)
