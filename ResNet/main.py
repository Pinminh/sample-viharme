import copy
import torch
import argparse

from pathlib import Path
from torch.utils.data import DataLoader

from dataset import MemeDataset
from helpers import set_seed, run_epoch, visualize_history
from model import build_model, build_transforms, compute_class_weights


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Train a ResNet classifier with accuracy and ROC-AUC tracking."
    )
    parser.add_argument("--annotation-dir", type=str, default="annotation", help="Annotation folder.")
    parser.add_argument("--image-dir", type=str, default="temp_data", help="Image folder.")
    parser.add_argument("--epochs", type=int, default=15, help="Number of training epochs.")
    parser.add_argument("--batch-size", type=int, default=16, help="Mini-batch size.")
    parser.add_argument("--learning-rate", type=float, default=1e-4, help="Optimizer learning rate.")
    parser.add_argument("--weight-decay", type=float, default=1e-4, help="Weight decay for Adam.")
    parser.add_argument("--num-workers", type=int, default=0, help="DataLoader workers (Windows=0).")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument(
        "--pretrained",
        dest="pretrained",
        action="store_true",
        help="Use ImageNet pre-trained ResNet weights.",
    )
    parser.add_argument(
        "--no-pretrained",
        dest="pretrained",
        action="store_false",
        help="Train ResNet from scratch.",
    )
    parser.set_defaults(pretrained=True)
    parser.add_argument(
        "--figure-path",
        type=str,
        default="artifacts/resnet_training_curves.png",
        help="Path to save matplotlib figure.",
    )
    parser.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    return parser.parse_args()


def main(
    annotation_dir="/content/drive/MyDrive/draft/annotation",
    image_dir="/content/drive/MyDrive/draft/temp_data",
    epochs=50,
    batch_size=16,
    learning_rate=1e-3,
    weight_decay=0.0,
    num_workers=0,
    seed=42,
    pretrained=True,
    figure_path="artifacts/training_curves.png",
    device=None
):
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"

    set_seed(seed)

    annotation_dir = Path(annotation_dir)
    image_dir = Path(image_dir)
    train_path = annotation_dir / "train.json"
    val_path = annotation_dir / "dev.json"
    test_path = annotation_dir / "test.json"

    train_transform, eval_transform = build_transforms()

    train_dataset = MemeDataset(train_path, image_dir, transform=train_transform)
    val_dataset = MemeDataset(val_path, image_dir, transform=eval_transform)
    test_dataset = MemeDataset(test_path, image_dir, transform=eval_transform)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True,  num_workers=num_workers)
    val_loader   = DataLoader(val_dataset,   batch_size=batch_size, shuffle=False, num_workers=num_workers)
    test_loader  = DataLoader(test_dataset,  batch_size=batch_size, shuffle=False, num_workers=num_workers)

    device = torch.device(device)
    model = build_model(num_classes=len(MemeDataset.LABEL_TO_ID), pretrained=pretrained)
    model.to(device)

    # FREEZE BACKBONE
    for name, param in model.named_parameters():
        if name.startswith("fc."):   # only last layer
            param.requires_grad = True
        else:
            param.requires_grad = False

    class_weights = compute_class_weights(train_dataset).to(device)
    criterion = nn.CrossEntropyLoss(weight=class_weights)

    optimizer = torch.optim.Adam(
        filter(lambda p: p.requires_grad, model.parameters()),
        lr=learning_rate,
        weight_decay=weight_decay,
    )

    history = {
        "train_loss": [],
        "val_loss": [],
        "train_acc": [],
        "val_acc": [],
        "val_auc": [],
        "val_precision": [],
        "val_recall": [],
        "val_f1": [],
    }

    best_val_f1 = float("-inf")
    best_state = None
    best_epoch = 0

    for epoch in range(1, epochs + 1):
        train_loss, train_acc, train_auc, train_prec, train_rec, train_f1 = run_epoch(
            model, train_loader, criterion, device, train=True, optimizer=optimizer
        )
        val_loss, val_acc, val_auc, val_prec, val_rec, val_f1 = run_epoch(
            model, val_loader, criterion, device, train=False
        )

        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)
        history["train_acc"].append(train_acc)
        history["val_acc"].append(val_acc)
        history["val_auc"].append(val_auc)
        history["val_precision"].append(val_prec)
        history["val_recall"].append(val_rec)
        history["val_f1"].append(val_f1)

        print(
            f"EPOCH {epoch:02d}/{epochs} | "
            f"loss_train:{train_loss:.4f} | loss_val:{val_loss:.4f} | "
            f"acc_train:{train_acc:.4f} | acc_val:{val_acc:.4f} | "
            f"prec_val:{val_prec:.4f} | rec_val:{val_rec:.4f} | f1_val:{val_f1:.4f} | "
            f"roc_val:{val_auc:.4f}"
        )

        if val_f1 > best_val_f1:
            best_val_f1 = val_f1
            best_epoch = epoch
            best_state = copy.deepcopy(model.state_dict())

    visualize_history(history, Path(figure_path))

    val_loss, val_acc, val_auc, val_prec, val_rec, val_f1 = run_epoch(
        model, val_loader, criterion, device, train=False
    )
    test_loss, test_acc, test_auc, test_prec, test_rec, test_f1 = run_epoch(
        model, test_loader, criterion, device, train=False
    )

    print(
        f"[VAL]  loss:{val_loss:.4f} accuracy:{val_acc:.4f} "
        f"precision:{val_prec:.4f} recall:{val_rec:.4f} f1:{val_f1:.4f} aucroc:{val_auc:.4f}"
    )
    print(
        f"[TEST] loss:{test_loss:.4f} accuracy:{test_acc:.4f} "
        f"precision:{test_prec:.4f} recall:{test_rec:.4f} f1:{test_f1:.4f} aucroc:{test_auc:.4f}"
    )

    return model, history