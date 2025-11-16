import json
from tqdm import tqdm
from configs import cfg
from helpers import safely_process_sample


with open(cfg.test_path, "r", encoding="utf-8") as file:
    test_json = json.load(cfg.test_path)

predictions = []
current_num_predictions = len(predictions)
print(f"Processed {current_num_predictions}/{len(test_json)}")

for idx, sample in tqdm(enumerate(test_json), desc="Analyze memes", total=len(test_json)):
    if idx + 1 <= current_num_predictions:
        continue
    
    predicted = safely_process_sample(sample)
    predictions.append(predicted)
    
    with open(cfg.output_path, "w", encoding="utf-8") as file:
        json.dump(predictions, indent=2, ensure_ascii=False)