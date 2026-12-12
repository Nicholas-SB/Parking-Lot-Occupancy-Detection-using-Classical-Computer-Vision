# Parking-Lot-Occupancy-Detection-using-Classical-Computer-Vision

Detects which of the 20 parking slots in a fixed camera view are occupied or empty using classical computer vision (Canny edge density + background differencing).

## Python setup

From the project root, create a venv and dinstall the Python dependencies for the backend, preprocessing, evaluation, and annotation tools.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## How to Run the BackEnd
1. From the project root, start the server: `python -m uvicorn app:app --app-dir BackEnd --reload`
2. Wait for `Application startup complete` (the API runs at `http://localhost:8000`)
3. Keep this terminal open while using the website

## How to Initialize FrontEnd
1. Open a second terminal and change directory to FrontEnd: 'cd FrontEnd'
2. Install npm dependencies: 'npm install' (first time only)
3. Run the dev server: 'npm run dev'
4. Open the link it prints

## How to Use
1. Click Submit your own image and choose a photo from `Preprocessing/Dataset/Version 1/cv_ready/`
2. The map updates: grey = available, orange = occupied

> Photos must be taken from the same camera position as the dataset as photos from other angles won't line up with the slots.
