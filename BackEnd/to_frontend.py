import json

INPUT_PATH = "./Preprocessing/results_ground_truth_final/044_output.json"
OUTPUT_PATH = "./FrontEnd/src/data/Output.json"


def load_json(path):
    with open(path, 'r', encoding="utf-8") as file:
        return json.load(file)

def to_frontend(result):
    converted = {}
    for slot in result["slots"]:
        key = f"park_{slot['id']}"
        converted[key] = {
            "status": slot["status"],
            "edge_density": slot["edge_density"],
            "diff_ratio": slot["diff_ratio"],
        }

    return converted


if (__name__ == "__main__"):
    results = load_json(INPUT_PATH)
    with open(OUTPUT_PATH, 'w', encoding="utf-8") as file:
        json.dump(to_frontend(results), file, indent=2)