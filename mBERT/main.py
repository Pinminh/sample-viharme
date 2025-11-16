import copy
import torch

from pathlib import Path
from torch.utils.data import DataLoader
from transformers import AutoModelForSequenceClassification, AutoTokenizer, get_linear_schedule_with_warmup

from config import TrainConfig
from dataset import MemeTextDataset
from helpers import set_seed, validate_split_sizes, build_collate_fn, run_epoch, visualize_history


def main(config=None):
    config = config or TrainConfig()
    set_seed(config.seed)

    device = torch.device(config.device)

    annotation_dir = Path(config.annotation_dir)
    train_path = annotation_dir / config.train_file
    val_path = annotation_dir / config.val_file
    test_path = annotation_dir / config.test_file

    tokenizer = AutoTokenizer.from_pretrained(config.pretrained_name, use_fast=False)

    train_dataset = MemeTextDataset(train_path, tokenizer, max_length=config.max_length)
    val_dataset = MemeTextDataset(val_path, tokenizer, max_length=config.max_length)
    test_dataset = MemeTextDataset(test_path, tokenizer, max_length=config.max_length)

    validate_split_sizes(config, train_dataset, val_dataset, test_dataset)

    collate_fn = build_collate_fn(tokenizer, max_length=config.max_length)

    train_loader = DataLoader(
        train_dataset,
        batch_size=config.batch_size,
        shuffle=True,
        num_workers=config.num_workers,
        collate_fn=collate_fn,
    )
    val_loader = DataLoader(
        val_dataset,
        batch_size=config.batch_size,
        shuffle=False,
        num_workers=config.num_workers,
        collate_fn=collate_fn,
    )
    test_loader = DataLoader(
        test_dataset,
        batch_size=config.batch_size,
        shuffle=False,
        num_workers=config.num_workers,
        collate_fn=collate_fn,
    )

    model = AutoModelForSequenceClassification.from_pretrained(
        config.pretrained_name,
        num_labels=len(MemeTextDataset.LABEL_TO_ID),
    )
    model.to(device)

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config.learning_rate,
        weight_decay=config.weight_decay,
    )
    num_training_steps = len(train_loader) * max(1, config.epochs)
    num_warmup_steps = int(config.warmup_ratio * num_training_steps)
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=num_warmup_steps,
        num_training_steps=num_training_steps,
    )

    history={
        "train_loss": [],
        "val_loss": [],
        "train_acc": [],
        "val_acc": [],
        "val_auc": [],
        "val_precision": [],
        "val_recall": [],
        "val_f1": [],
    }

    best_f1 = -1.0
    best_state = None

    for epoch in range(1, config.epochs + 1):
        train_loss, train_acc, train_auc, train_prec, train_rec, train_f1 = run_epoch(
            model,
            train_loader,
            device,
            train=True,
            optimizer=optimizer,
            scheduler=scheduler,
        )
        val_loss, val_acc, val_auc, val_prec, val_rec, val_f1 = run_epoch(
            model,
            val_loader,
            device,
            train=False,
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
            f"EPOCH {epoch:02d}/{config.epochs} | "
            f"loss_train:{train_loss:.4f} | loss_val:{val_loss:.4f} | "
            f"acc_train:{train_acc:.4f} | acc_val:{val_acc:.4f} | "
            f"prec_val:{val_prec:.4f} | rec_val:{val_rec:.4f} | f1_val:{val_f1:.4f} | "
            f"roc_val:{val_auc:.4f}"
        )

        if val_f1 > best_f1:
            best_f1 = val_f1
            best_state = copy.deepcopy(model.state_dict())

    visualize_history(history, Path(config.figure_path))

    if best_state is not None:
        model.load_state_dict(best_state)

    val_loss, val_acc, val_auc, val_prec, val_rec, val_f1 = run_epoch(
        model,
        val_loader,
        device,
        train=False,
    )
    test_loss, test_acc, test_auc, test_prec, test_rec, test_f1 = run_epoch(
        model,
        test_loader,
        device,
        train=False,
    )

    print(
        f"[VAL] loss:{val_loss:.4f} accuracy:{val_acc:.4f} "
        f"precision:{val_prec:.4f} recall:{val_rec:.4f} f1:{val_f1:.4f} aucroc:{val_auc:.4f}"
    )
    print(
        f"[TEST] loss:{test_loss:.4f} accuracy:{test_acc:.4f} "
        f"precision:{test_prec:.4f} recall:{test_rec:.4f} f1:{test_f1:.4f} aucroc:{test_auc:.4f}"
    )


if __name__ == "__main__":
    main()