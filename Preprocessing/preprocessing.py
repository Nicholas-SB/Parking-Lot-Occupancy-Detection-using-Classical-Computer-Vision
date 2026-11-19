"""
Parking slot occupancy detection using classical computer vision.

Pipeline (per frame):
  1. Preprocessing : resize to the slots.json frame size, grayscale, Gaussian blur
  2. Slot cropping : each slot box from slots.json (with a small inner margin)
  3. Method A      : Canny edge detection  -> edge_density
  4. Method B      : background differencing against the empty reference
                     -> diff_ratio
  5. Verdict       : occupied if edge_density >= EDGE_CUTOFF
                     OR diff_ratio >= DIFF_CUTOFF   (recall-favouring rule)

Output: the same slots.json structure, with edge_density, diff_ratio and
status added to every slot (plus an annotated preview image).

Example:
  python preprocessing.py ^
      --slots "Dataset/Version 1/slots.json" ^
      --reference "Dataset/Empty/reference_cv.jpg" ^
      --input "Dataset/Version 1/cv_ready" ^
      --output results
"""

import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

# =====================================================================
# TUNABLE PARAMETERS  (edit here, or override from the command line)
# =====================================================================
BLUR_KERNEL = 5            # Gaussian kernel size, must be odd (3, 5, 7, 9 ...)
CANNY_LOW = 50             # Canny lower hysteresis threshold
CANNY_HIGH = 150           # Canny upper hysteresis threshold
EDGE_CUTOFF = 0.065        # edge_density  >= this  -> Method A says occupied
DIFF_PIXEL_THRESHOLD = 40  # per-pixel |frame - reference| above this = "changed"
DIFF_CUTOFF = 0.30         # diff_ratio    >= this  -> Method B says occupied
SLOT_MARGIN = 0.08         # shrink each slot box by this fraction per side, so
                           # painted lines / neighbouring cars are ignored
NORMALISE_BRIGHTNESS = True  # match frame brightness to the reference first
MODE = "combined"          # "combined" (A OR B), "edge" (A only), "diff" (B only)
# =====================================================================

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}
GREEN = (0, 200, 0)
RED = (0, 0, 230)


# --------------------------------------------------------------------- I/O
def read_image(path):
    """cv2.imread that also copes with non-ASCII Windows paths."""
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {path}")
    return img


def write_image(path, img):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, buf = cv2.imencode(path.suffix or ".jpg", img)
    if not ok:
        raise IOError(f"Could not encode image: {path}")
    buf.tofile(str(path))


def load_slots(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if "slots" not in data:
        raise ValueError("slots.json must contain a 'slots' list")
    return data


# ------------------------------------------------------------ preprocessing
def preprocess(img_bgr, size, blur_kernel):
    """Resize to (width, height), convert to grayscale, Gaussian blur."""
    w, h = size
    if (img_bgr.shape[1], img_bgr.shape[0]) != (w, h):
        img_bgr = cv2.resize(img_bgr, (w, h), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    k = blur_kernel if blur_kernel % 2 == 1 else blur_kernel + 1
    return cv2.GaussianBlur(gray, (k, k), 0)


def background_mask(slots, size):
    """True for pixels outside every slot box (road / pavement area)."""
    w, h = size
    mask = np.ones((h, w), dtype=bool)
    for s in slots:
        x0, y0 = max(0, s["x"]), max(0, s["y"])
        x1, y1 = min(w, s["x"] + s["width"]), min(h, s["y"] + s["height"])
        mask[y0:y1, x0:x1] = False
    return mask


def normalise_brightness(gray, ref_gray, mask):
    """
    Scale the frame so the mean brightness of the road area (outside the slot
    boxes) matches the reference. This reduces false 'changes' caused by the
    whole scene being lighter or darker (time of day, clouds), not by cars.
    """
    if mask.sum() < 100:
        return gray
    gain = (ref_gray[mask].mean() + 1e-6) / (gray[mask].mean() + 1e-6)
    gain = float(np.clip(gain, 0.3, 3.0))
    return np.clip(gray.astype(np.float32) * gain, 0, 255).astype(np.uint8)


def crop_slot(gray, slot, margin):
    h, w = gray.shape
    mx, my = int(slot["width"] * margin), int(slot["height"] * margin)
    x0 = max(0, slot["x"] + mx)
    y0 = max(0, slot["y"] + my)
    x1 = min(w, slot["x"] + slot["width"] - mx)
    y1 = min(h, slot["y"] + slot["height"] - my)
    return (x0, y0, x1, y1), gray[y0:y1, x0:x1]


# ------------------------------------------------------------------ methods
def edge_density(slot_gray, canny_low, canny_high):
    """Method A: non-zero Canny pixels / total slot pixels."""
    if slot_gray.size == 0:
        return 0.0
    edges = cv2.Canny(slot_gray, canny_low, canny_high)
    return float(np.count_nonzero(edges)) / edges.size


def pixel_difference_ratio(slot_gray, ref_slot_gray, pixel_threshold):
    """Method B: changed pixels / total slot pixels (vs. the empty reference)."""
    if slot_gray.size == 0:
        return 0.0
    diff = cv2.absdiff(slot_gray, ref_slot_gray)
    return float(np.count_nonzero(diff > pixel_threshold)) / diff.size


def verdict(edge_d, diff_r, p):
    edge_occ = edge_d >= p["edge_cutoff"]
    diff_occ = diff_r >= p["diff_cutoff"]
    names = {True: "occupied", False: "empty"}
    combined = edge_occ or diff_occ #COMBINED
    chosen = {"combined": combined, "edge": edge_occ, "diff": diff_occ}[p["mode"]]
    return names[chosen], names[edge_occ], names[diff_occ]


# ---------------------------------------------------------------- pipeline
def default_params():
    return {
        "blur_kernel": BLUR_KERNEL,
        "canny_low": CANNY_LOW,
        "canny_high": CANNY_HIGH,
        "edge_cutoff": EDGE_CUTOFF,
        "diff_pixel_threshold": DIFF_PIXEL_THRESHOLD,
        "diff_cutoff": DIFF_CUTOFF,
        "slot_margin": SLOT_MARGIN,
        "normalise_brightness": NORMALISE_BRIGHTNESS,
        "mode": MODE,
    }


def prepare_reference(ref_bgr, size, p):
    return preprocess(ref_bgr, size, p["blur_kernel"])


def analyse_frame(frame_bgr, ref_gray, slots_data, p):
    """Return a slots.json-style dict with scores and status for one frame."""
    size = (slots_data["image_width"], slots_data["image_height"])
    slots = slots_data["slots"]
    gray = preprocess(frame_bgr, size, p["blur_kernel"])
    if p["normalise_brightness"]:
        gray = normalise_brightness(gray, ref_gray, background_mask(slots, size))

    out_slots = []
    for s in slots:
        _, crop = crop_slot(gray, s, p["slot_margin"])
        _, ref_crop = crop_slot(ref_gray, s, p["slot_margin"])
        ed = edge_density(crop, p["canny_low"], p["canny_high"])
        dr = pixel_difference_ratio(crop, ref_crop, p["diff_pixel_threshold"])
        status, edge_status, diff_status = verdict(ed, dr, p)
        entry = dict(s)
        entry.update(
            {
                "edge_density": round(ed, 4),
                "diff_ratio": round(dr, 4),
                "edge_status": edge_status,
                "diff_status": diff_status,
                "status": status,
            }
        )
        out_slots.append(entry)

    occupied = sum(1 for s in out_slots if s["status"] == "occupied")
    return {
        "image_width": size[0],
        "image_height": size[1],
        "parameters": p,
        "summary": {
            "total": len(out_slots),
            "occupied": occupied,
            "empty": len(out_slots) - occupied,
        },
        "slots": out_slots,
    }


def draw_preview(frame_bgr, result):
    size = (result["image_width"], result["image_height"])
    img = cv2.resize(frame_bgr, size, interpolation=cv2.INTER_AREA).copy()
    for s in result["slots"]:
        color = RED if s["status"] == "occupied" else GREEN
        p1 = (s["x"], s["y"])
        p2 = (s["x"] + s["width"], s["y"] + s["height"])
        cv2.rectangle(img, p1, p2, color, 2)
        label = f'{s["id"]}  e{s["edge_density"]:.2f} d{s["diff_ratio"]:.2f}'
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.4, 1)
        tx, ty = s["x"] + 3, s["y"] + th + 4
        cv2.rectangle(img, (tx - 2, ty - th - 3), (tx + tw + 2, ty + 3), (0, 0, 0), -1)
        cv2.putText(img, label, (tx, ty), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                    (255, 255, 255), 1, cv2.LINE_AA)
    n_occ = result["summary"]["occupied"]
    banner = f'occupied {n_occ}/{result["summary"]["total"]}  mode={result["parameters"]["mode"]}'
    cv2.rectangle(img, (0, 0), (len(banner) * 9 + 12, 24), (0, 0, 0), -1)
    cv2.putText(img, banner, (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                (255, 255, 255), 1, cv2.LINE_AA)
    return img


# --------------------------------------------------------------- evaluation
def list_images(input_path):
    input_path = Path(input_path)
    if input_path.is_file():
        return input_path.parent, [input_path]
    files = sorted(
        f for f in input_path.rglob("*") if f.suffix.lower() in IMAGE_EXTENSIONS
    )
    return input_path, files


def confusion(pairs):
    """pairs: list of (truth, predicted), occupied is the positive class."""
    tp = sum(1 for t, p in pairs if t == "occupied" and p == "occupied")
    tn = sum(1 for t, p in pairs if t == "empty" and p == "empty")
    fp = sum(1 for t, p in pairs if t == "empty" and p == "occupied")
    fn = sum(1 for t, p in pairs if t == "occupied" and p == "empty")
    total = tp + tn + fp + fn
    acc = (tp + tn) / total if total else 0.0
    prec = tp / (tp + fp) if (tp + fp) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) else 0.0
    return {"TP": tp, "TN": tn, "FP": fp, "FN": fn, "accuracy": round(acc, 4),
            "precision": round(prec, 4), "recall": round(rec, 4), "f1": round(f1, 4)}


def evaluate(results, labels):
    """results: {rel_path: result_dict}; labels: {rel_path: {slot_id: status}}."""
    groups = {}
    for rel, res in results.items():
        truth = labels.get(rel)
        if not truth:
            continue
        group = res.get("group") or (
            Path(rel).parts[0] if len(Path(rel).parts) > 1 else "all")
        for s in res["slots"]:
            t = truth.get(str(s["id"]))
            if t not in ("occupied", "empty"):
                continue
            for key, field in (("edge", "edge_status"), ("diff", "diff_status"),
                               ("combined", None)):
                if key == "combined":
                    pred = "occupied" if (s["edge_status"] == "occupied"
                                          or s["diff_status"] == "occupied") else "empty"
                else:
                    pred = s[field]
                for g in (group, "ALL"):
                    groups.setdefault(g, {}).setdefault(key, []).append((t, pred))
    return {g: {m: confusion(p) for m, p in methods.items()}
            for g, methods in groups.items()}


def print_metrics(metrics):
    for group in sorted(metrics, key=lambda g: (g == "ALL", g)):
        print(f"\n=== {group} ===")
        print(f'{"method":10s} {"TP":>4s} {"TN":>4s} {"FP":>4s} {"FN":>4s}'
              f' {"acc":>6s} {"prec":>6s} {"recall":>6s} {"f1":>6s}')
        for m in ("edge", "diff", "combined"):
            if m not in metrics[group]:
                continue
            c = metrics[group][m]
            print(f'{m:10s} {c["TP"]:4d} {c["TN"]:4d} {c["FP"]:4d} {c["FN"]:4d}'
                  f' {c["accuracy"]:6.3f} {c["precision"]:6.3f}'
                  f' {c["recall"]:6.3f} {c["f1"]:6.3f}')


# --------------------------------------------------------------------- main
def make_ref_picker(args, size, p):
    """Return pick(file) -> (reference_gray, reference_name).

    Uses the night reference for numerically named images inside the night
    range, and the main (daytime) reference for everything else."""
    day = prepare_reference(read_image(args.reference), size, p)
    day_name = Path(args.reference).name
    night = night_name = None
    if args.night_reference:
        night = prepare_reference(read_image(args.night_reference), size, p)
        night_name = Path(args.night_reference).name
        if args.night_from is None:
            sys.exit("--night-reference needs --night-from (first night image number)")

    def pick(f):
        if night is not None and f.stem.isdigit():
            n = int(f.stem)
            if n >= args.night_from and (args.night_to is None or n <= args.night_to):
                return night, night_name
        return day, day_name

    return pick


def build_parser():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slots", required=True, help="slots.json (pixel boxes)")
    ap.add_argument("--reference", required=True, help="empty reference image")
    ap.add_argument("--input", required=True, help="image file or folder of images")
    ap.add_argument("--night-reference",
                    help="second empty reference image (an empty NIGHT frame), used "
                         "only for the night images chosen with --night-from/--night-to")
    ap.add_argument("--night-from", type=int, default=None,
                    help="images whose numeric file name is >= this use the night "
                         "reference (e.g. 74 for 074.jpg)")
    ap.add_argument("--night-to", type=int, default=None,
                    help="optional upper bound for the night range (inclusive)")
    ap.add_argument("--exclude", nargs="*", default=[],
                    help="image file names to skip, e.g. the night reference itself "
                         "so it is not graded against itself")
    ap.add_argument("--output", default="results", help="output folder")
    ap.add_argument("--labels", help="ground-truth labels.json, enables evaluation")
    ap.add_argument("--make-labels", action="store_true",
                    help="write a labels_template.json to fill in, then exit")
    ap.add_argument("--prefill", action="store_true",
                    help="with --make-labels: pre-fill slots where the edge and diff "
                         "methods AGREE; leave disagreements null for you to decide. "
                         "Prefilled values are guesses, check them against the images.")
    ap.add_argument("--mode", choices=["combined", "edge", "diff"], default=MODE)
    ap.add_argument("--blur", type=int, default=BLUR_KERNEL)
    ap.add_argument("--canny-low", type=int, default=CANNY_LOW)
    ap.add_argument("--canny-high", type=int, default=CANNY_HIGH)
    ap.add_argument("--edge-cutoff", type=float, default=EDGE_CUTOFF)
    ap.add_argument("--diff-pixel", type=int, default=DIFF_PIXEL_THRESHOLD)
    ap.add_argument("--diff-cutoff", type=float, default=DIFF_CUTOFF)
    ap.add_argument("--margin", type=float, default=SLOT_MARGIN)
    ap.add_argument("--no-normalise", action="store_true",
                    help="disable brightness normalisation")
    ap.add_argument("--no-preview", action="store_true",
                    help="skip writing preview images")
    return ap


def main(argv=None):
    args = build_parser().parse_args(argv)
    p = {
        "blur_kernel": args.blur,
        "canny_low": args.canny_low,
        "canny_high": args.canny_high,
        "edge_cutoff": args.edge_cutoff,
        "diff_pixel_threshold": args.diff_pixel,
        "diff_cutoff": args.diff_cutoff,
        "slot_margin": args.margin,
        "normalise_brightness": not args.no_normalise,
        "mode": args.mode,
    }

    slots_data = load_slots(args.slots)
    size = (slots_data["image_width"], slots_data["image_height"])
    root, files = list_images(args.input)
    files = [f for f in files if f.name not in set(args.exclude)]
    if not files:
        sys.exit(f"No images found in {args.input}")
    out_dir = Path(args.output)

    if args.make_labels:
        template = {"_help": "Set each slot to 'occupied' or 'empty'. "
                             "Keys are image paths relative to the input folder.",
                    "images": {}}
        pick = make_ref_picker(args, size, p) if args.prefill else None
        filled = left_blank = 0
        for f in files:
            rel = f.relative_to(root).as_posix()
            entry = {str(s["id"]): None for s in slots_data["slots"]}
            if args.prefill:
                res = analyse_frame(read_image(f), pick(f)[0], slots_data, p)
                for s in res["slots"]:
                    if s["edge_status"] == s["diff_status"]:
                        entry[str(s["id"])] = s["edge_status"]
                        filled += 1
                    else:
                        left_blank += 1
            template["images"][rel] = entry
        if args.prefill:
            template["_help"] += (" Slots were pre-filled ONLY where the edge and "
                                  "diff methods agreed, so they are detector guesses, "
                                  "not ground truth: verify every value. Slots left "
                                  "null are where the methods disagreed.")
        out_dir.mkdir(parents=True, exist_ok=True)
        dest = out_dir / "labels_template.json"
        dest.write_text(json.dumps(template, indent=2), encoding="utf-8")
        print(f"Wrote {dest} with {len(files)} images to label.")
        if args.prefill:
            print(f"Pre-filled {filled} slots (methods agreed); "
                  f"{left_blank} left null for you to decide.")
        return

    pick = make_ref_picker(args, size, p)

    results, rows = {}, []
    for f in files:
        rel = f.relative_to(root).as_posix()
        frame = read_image(f)
        ref_gray, ref_name = pick(f)
        res = analyse_frame(frame, ref_gray, slots_data, p)
        group = None
        if args.night_reference:
            group = "night" if ref_name == Path(args.night_reference).name else "day"
        res = {"image": rel, "reference_used": ref_name,
               **({"group": group} if group else {}), **res}
        results[rel] = res

        dest = out_dir / Path(rel).parent / f"{f.stem}_output.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(res, indent=2), encoding="utf-8")
        if not args.no_preview:
            write_image(out_dir / Path(rel).parent / f"{f.stem}_preview.jpg",
                        draw_preview(frame, res))
        for s in res["slots"]:
            rows.append([rel, s["id"], s["edge_density"], s["diff_ratio"],
                         s["edge_status"], s["diff_status"], s["status"],
                         ref_name])
        sm = res["summary"]
        print(f"{rel}: {sm['occupied']}/{sm['total']} occupied")

    with open(out_dir / "scores.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["image", "slot_id", "edge_density", "diff_ratio",
                    "edge_status", "diff_status", "status", "reference"])
        w.writerows(rows)

    if args.labels:
        with open(args.labels, "r", encoding="utf-8") as fh:
            labels = json.load(fh).get("images", {})
        metrics = evaluate(results, labels)
        (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2),
                                              encoding="utf-8")
        print_metrics(metrics)

    print(f"\nDone. {len(files)} image(s) -> {out_dir.resolve()}")


if __name__ == "__main__":
    main()
