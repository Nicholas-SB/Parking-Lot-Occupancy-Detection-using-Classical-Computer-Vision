import sys
from pathlib import Path

import cv2
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from to_frontend import to_frontend, load_json

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Preprocessing"))
from preprocessing import (read_image, load_slots, preprocess, background_mask,
                           prepare_reference, analyse_frame, default_params)

DATA = ROOT / "Preprocessing" / "Dataset" / "Version 1"
SLOTS_PATH = DATA / "slots.json"
DAY_REF_PATH = DATA / "cv_ready" / "reference_cv.jpg"
NIGHT_REF_PATH = DATA / "cv_ready" / "093.jpg"
START_RESULT = ROOT / "Preprocessing" / "results_ground_truth_final" / "044_output.json"

NIGHT_THRESHOLD = 126

FRONTEND_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]

# load once at startup
slots_data = load_slots(SLOTS_PATH)
params = default_params()  # Bryan's frozen thresholds
size = (slots_data["image_width"], slots_data["image_height"])
road_mask = background_mask(slots_data["slots"], size)
day_ref = prepare_reference(read_image(DAY_REF_PATH), size, params)
night_ref = prepare_reference(read_image(NIGHT_REF_PATH), size, params)

latest = to_frontend(load_json(START_RESULT))

app = FastAPI(title="Parkview API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

def pick_reference(frame_bgr):
    """Night reference for dark photos, day reference otherwise."""
    gray = preprocess(frame_bgr, size, params["blur_kernel"])
    brightness = float(gray[road_mask].mean())
    if (brightness < NIGHT_THRESHOLD):
        return night_ref, "night", brightness
    return day_ref, "day", brightness

# routes
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/latest")
def get_latest():
    return latest

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    global latest
    data = await file.read()
    frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
    if (frame is None):
        raise HTTPException(status_code=400, detail="Could not read the uploaded file as an image.")

    ref, group, brightness = pick_reference(frame)
    result = analyse_frame(frame, ref, slots_data, params)
    latest = to_frontend(result)
    print(f"[analyze] {file.filename}: {group} reference (brightness {brightness:.0f}), "
          f"{result['summary']['occupied']}/20 occupied")
    return latest
