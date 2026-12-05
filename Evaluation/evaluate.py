import json
import glob
from collections import Counter
import matplotlib.pyplot as plt

LABELS_PATH = "./Evaluation/labels_final.json"
PERIODS_PATH = "./Evaluation/frame_periods.json"
OUTPUTS_GLOB = "./Preprocessing/results_ground_truth_final/*_output.json"
ERRORS_PATH = "./Evaluation/errors.json"

PERIODS = ["Morning", "Afternoon", "Evening", "Night", "ALL"]
METHODS = ["edge", "diff", "combined"]

WIDTH = 0.25

# %% Evaluation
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

def column(slot_id):
    """Slots 1-7 = left column, 8-14 = middle, 15-20 = right. Neighbours (id +/- 1) are stacked vertically."""
    if (slot_id <= 7): return "L"
    if (slot_id <= 14): return "M"
    return "R"

labels = load_json(LABELS_PATH)["images"]
periods = load_json(PERIODS_PATH)

counts = {}
errors = []

for path in glob.glob(OUTPUTS_GLOB):
    out = load_json(path)
    frame = out["image"]
    if (frame not in labels): continue

    for slot in out["slots"]:
        truth = labels[frame][str(slot["id"])]
        preds = {
            "edge": slot["edge_status"],
            "diff": slot["diff_status"],
            "combined": slot["status"],
        }

        period = periods[frame]["period"]
        for method, pred in preds.items():
            if (method != "combined" and pred != truth):
                errors.append({
                    "frame": frame,
                    "slot": slot["id"],
                    "period": period,
                    "method": method,
                    "kind": "FP" if (pred == "occupied") else "FN",
                    "edge": slot["edge_density"],
                    "diff": slot["diff_ratio"],
                })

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

# %% Error analysis
errors.sort(key=lambda e: (e["frame"], e["slot"], e["method"]))
with open(ERRORS_PATH, "w", encoding="utf-8") as file:
    json.dump(errors, file, indent=1)

print(f"Total errors (edge + diff): {len(errors)}")
print("By method / kind:", Counter((e["method"], e["kind"]) for e in errors))
print("By period / method:", Counter((e["period"], e["method"]) for e in errors))
print("Most error-prone slots:", Counter(e["slot"] for e in errors).most_common(5))

fps = [e for e in errors if (e["kind"] == "FP")]
parallax = 0
for e in fps:
    for neighbour in [e["slot"] - 1, e["slot"] + 1]:
        same_column = (1 <= neighbour <= 20 and column(neighbour) == column(e["slot"]))
        if (same_column and labels[e["frame"]][str(neighbour)] == "occupied"):
            parallax += 1
            break
print(f"FPs with an occupied neighbour (possible parallax): {parallax} of {len(fps)} ({parallax / len(fps):.0%})\n")

# %% Figures
def draw_matrix(ax, c, title):
    matrix = [[c[0], c[1]],
              [c[2], c[3]]]
    ax.imshow(matrix, cmap="Blues")
    for row in range(2):
        for col in range(2):
            value = matrix[row][col]
            color = "white" if (value > max(c) * 0.6) else "black"
            ax.text(col, row, value, ha="center", va="center", color=color, fontsize=14)
    ax.set_xticks([0, 1], ["occupied", "empty"])
    ax.set_yticks([0, 1], ["occupied", "empty"])
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(title)

def save_period(period, path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    for ax, method in zip(axes, METHODS):
        draw_matrix(ax, counts[(period, method)], f"{period} / {method}")
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)

save_period("ALL",   "./Evaluation/cm_all.png")
save_period("Night", "./Evaluation/cm_night.png")

fig, ax = plt.subplots(figsize=(9, 4))

for i, method in enumerate(METHODS):
    xs, f1s = [], []
    for x, period in enumerate(PERIODS):
        acc, precision, recall, f1 = metrics(*counts[(period, method)])
        xs.append(x + (i - 1) * WIDTH)
        f1s.append(f1)
    bars = ax.bar(xs, f1s, WIDTH, label=method)
    ax.bar_label(bars, fmt="%.2f", fontsize=8)

ax.set_xticks(range(len(PERIODS)), PERIODS)
ax.set_ylim(0, 1.1)
ax.set_ylabel("F1 score")
ax.set_title("F1 by period and method")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
fig.tight_layout()
fig.savefig("./Evaluation/f1_by_period_and_method.png", dpi=150, bbox_inches="tight")
plt.close(fig)