import cv2
import json
import os
import argparse

def annotate(image_path, output_dir):
    os.makedirs(output_dir, exist_ok=True)

    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Image tidak ditemukan: {image_path}")

    h, w = img.shape[:2]

    print("=== PARKING SLOT ANNOTATOR ===")
    print(f"Image : {image_path}")
    print(f"Size  : {w} x {h}")
    print()
    print("Cara pakai:")
    print("1. Drag mouse untuk membuat kotak pada SATU parking slot.")
    print("2. Tekan ENTER untuk menerima kotak.")
    print("3. Ulangi untuk semua slot.")
    print("4. Tekan ESC setelah selesai.")
    print()
    print("Catatan: gambar kotak mengikuti AREA SLOT, bukan mengikuti mobil.")
    print("Untuk reference kosong, gambar kotak di dalam garis kuning slot.")
    print()

    # OpenCV built-in ROI selector.
    rois = cv2.selectROIs(
        "Annotate Parking Slots - ENTER accept / ESC finish",
        img,
        showCrosshair=True,
        fromCenter=False
    )
    cv2.destroyAllWindows()

    rois = [tuple(map(int, r)) for r in rois if r[2] > 2 and r[3] > 2]

    slots = []
    for i, (x, y, rw, rh) in enumerate(rois, start=1):
        slots.append({
            "id": i,
            "x": x,
            "y": y,
            "width": rw,
            "height": rh
        })

    # Save pixel-coordinate JSON.
    json_path = os.path.join(output_dir, "slots.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "image": os.path.basename(image_path),
            "image_width": w,
            "image_height": h,
            "slots": slots
        }, f, indent=2)

    # Save YOLO detection labels.
    # Class 0 = parking_slot.
    yolo_path = os.path.join(output_dir, "reference_yolo.txt")
    with open(yolo_path, "w", encoding="utf-8") as f:
        for s in slots:
            cx = (s["x"] + s["width"] / 2) / w
            cy = (s["y"] + s["height"] / 2) / h
            nw = s["width"] / w
            nh = s["height"] / h
            f.write(f"0 {cx:.8f} {cy:.8f} {nw:.8f} {nh:.8f}\n")

    # Create a visual preview.
    preview = img.copy()
    for s in slots:
        x, y, rw, rh = s["x"], s["y"], s["width"], s["height"]
        cv2.rectangle(preview, (x, y), (x + rw, y + rh), (0, 255, 0), 2)
        cv2.putText(
            preview, str(s["id"]), (x + 4, y + 18),
            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 2, cv2.LINE_AA
        )

    preview_path = os.path.join(output_dir, "reference_annotated_preview.jpg")
    cv2.imwrite(preview_path, preview)

    print(f"\nSelesai. {len(slots)} slot tersimpan.")
    print(f"- {json_path}")
    print(f"- {yolo_path}")
    print(f"- {preview_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--image",
        default="cv_ready/reference_cv.jpg"
    )
    parser.add_argument(
        "--output",
        default="annotations"
    )

    args = parser.parse_args()
    annotate(args.image, args.output)
