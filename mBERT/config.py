import torch
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class TrainConfig:
    annotation_dir = Path("/content/drive/MyDrive/draft/annotation")
    train_file = "train.json"
    val_file = "dev.json"
    test_file = "test.json"
    epochs = 15
    batch_size = 16
    learning_rate = 2e-5
    weight_decay = 0.01
    warmup_ratio = 0.1
    max_length = 256
    num_workers = 0
    seed = 42
    pretrained_name = "bert-base-multilingual-cased"
    figure_path = Path("artifacts/mbert_training_curves.png")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    expected_sizes= field(default_factory=lambda: {"train": 350, "val": 85, "test": 100})