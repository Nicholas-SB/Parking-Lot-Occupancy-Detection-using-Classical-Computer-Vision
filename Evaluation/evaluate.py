import json
import glob

LABELS_PATH = "./Evaluation/labels_final.json"
PERIODS_PATH = "./Evaluation/frame_periods.json"
OUTPUTS_GLOB = "./Preprocessing/results_ground_truth_final/*_output.json"
PERIODS = ["Morning", "Afternoon", "Evening", "Night", "ALL"]
METHODS = ["edge", "diff", "combined"]

def load_json(path):
    with open(path, 'r', encoding="utf-8") as file:
        return json.load(file)

def metrics(tp, fn, fp, tn):
    total = tp + fn + fp + tn
    acc = (tp + tn) / total if (total) else 0
    precision = tp / (tp + fp) if (tp + fp) else 0
    recall = tp / (tp + fn) if (tp + fn) else 0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0
    return acc, precision, recall, f1

labels = load_json(LABELS_PATH)["images"]
periods = load_json(PERIODS_PATH)

counts = {}

for path in glob.glob(OUTPUTS_GLOB):
    out = load_json(path)
    frame = out["image"]
    if (frame not in labels): continue

    for slot in out["slots"]:
        truth = labels[out["image"]][str(slot["id"])]
        preds = {
            "edge": slot["edge_status"],
            "diff": slot["diff_status"],
            "combined": slot["status"],
        }

        period = periods[frame]["period"]
        for method, pred in preds.items():
            for key in [(period, method), ("ALL", method)]:
                if (key not in counts):
                    counts[key] = [0, 0, 0, 0]
                c = counts[key]
                if (truth == "occupied" and pred == "occupied"): c[0] += 1
                elif (truth == "occupied" and pred == "empty"): c[1] += 1
                elif (truth == "empty" and pred == "occupied"): c[2] += 1
                elif (truth == "empty" and pred == "empty"): c[3] += 1

for period in PERIODS:
    for method in METHODS:
        c = counts[(period, method)]
        acc, precision, recall, f1 = metrics(*c)
        print(f"{period} / {method}")
        print(f"TP {c[0]} | FN {c[1]} | FP {c[2]} | TN {c[3]}")
        print(f"Accuracy {acc:.4f} | Precision {precision:.4f} | Recall {recall:.4f} | F1 {f1:.4f}\n")