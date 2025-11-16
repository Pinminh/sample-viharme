import torch
import numpy as np

from torch import nn
from torchvision import models, transforms

from dataset import MemeDataset


IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def build_transforms(image_size=224):
    train_transform = transforms.Compose(
        [
            transforms.Resize(256),
            transforms.RandomResizedCrop(image_size, scale=(0.5, 1.0)),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.RandomRotation(10),
            transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )
    eval_transform = transforms.Compose(
        [
            transforms.Resize(256),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ]
    )
    return train_transform, eval_transform


def build_model(num_classes, pretrained=True):
    weights = None
    if pretrained:
        try:
            weights = models.ResNet152_Weights.DEFAULT
        except AttributeError:
            weights = models.ResNet152_Weights.IMAGENET1K_V1
    model = models.resnet152(weights=weights)
    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, num_classes)
    return model


def compute_class_weights(train_dataset):
    counts = np.array(
        [train_dataset.label_counts.get(cls_id, 1) for cls_id in range(len(MemeDataset.LABEL_TO_ID))],
        dtype=np.float32,
    )
    counts[counts == 0] = 1.0
    weight_values = counts.sum() / (len(counts) * counts)
    return torch.tensor(weight_values, dtype=torch.float32)

