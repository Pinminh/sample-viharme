import json
from configs import cfg
from sklearn.metrics import accuracy_score, precision_recall_fscore_support


with open(cfg.output_path, "r", encoding="utf-8") as file:
    outputs = json.load(file)


def compute_metrics(labels, preds):
    accuracy = accuracy_score(labels, preds)
    precision, recall, f1, _ = precision_recall_fscore_support(labels, preds, average="weighted")
    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


labels = [o["label"] == "harmful" for o in outputs]
preds = [o["prediction"]["label"] == "harmful" for o in outputs]

metrics = compute_metrics(labels, preds)

with open("performance.json", "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=2, ensure_ascii=False)