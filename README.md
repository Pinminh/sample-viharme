# ViHarMe: Vietnamese Harmful Meme Dataset

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 📋 Overview

**ViHarMe** (Vietnamese Harmful Meme Dataset) is the first comprehensive benchmark dataset for harmful meme detection in Vietnamese, addressing a critical gap in multimodal content moderation for low-resource languages. The dataset comprises **535 manually annotated multimodal images** collected from popular Vietnamese social media platforms including Facebook, Reddit, X (Twitter), Pinterest, and Google Images.

This repository accompanies the research paper **"ViHarMe: Vietnamese Harmful Meme Dataset"** (Data Mining CO3029, HCMUT, November 2025) and provides baseline implementations for harmful meme detection using multiple approaches.

## 🎯 Key Features

- **First Vietnamese multimodal harmful content dataset** with fine-grained annotations
- **535 rigorously annotated memes** with multi-stage quality control (Fleiss' Kappa: 0.63)
- **Fine-grained taxonomy** including harm types (11 categories), targets (5 categories), and topics (12 categories)
- **Multiple baseline implementations**: mBERT, ResNet-152, MemeCLIP, and Qwen2.5-VL
- **Comprehensive evaluation metrics**: Accuracy, Precision, Recall, F1-score, and AUROC

## 📊 Dataset Statistics

| Split | Total | Harmless | Harmful | Ratio |
|-------|-------|----------|---------|-------|
| Train | 350   | 250      | 100     | 2.5:1 |
| Dev   | 85    | 61       | 24      | 2.5:1 |
| Test  | 100   | 72       | 28      | 2.8:1 |
| **Total** | **535** | **383** | **152** | **2.5:1** |

### Harm Types (11 categories)
- Regionalism, Racism, Ableism, Sexist, Body-shaming
- Religious offense, Propaganda, Sexual, Self-harm
- Violence, General offense

### Harm Targets (5 categories)
- Individual, Organization, Community, Local, Society

### Topics (12 categories)
- Life, Expression, Education, Politics, Entertainment
- Culture, Health, Gender, Sports, Technology, Religion, Others

## 🚀 Baseline Results

| Model | Modality | Accuracy | Precision | Recall | F1 | AUROC |
|-------|----------|----------|-----------|--------|-----|-------|
| **mBERT** | Text | 71.00% | 47.83% | 39.29% | **43.14%** | 68.75% |
| **ResNet-152** | Image | 56.00% | 32.61% | 53.57% | **40.54%** | 54.41% |
| **MemeCLIP** | Multimodal | 72.00% | 55.12% | 72.00% | **61.60%** | 51.78% |
| **Qwen2.5-VL** | Multimodal | **76.00%** | **82.00%** | **76.00%** | **68.71%** | **68.75%** |

**Key Finding**: Multimodal approaches substantially outperform unimodal baselines (18.46% F1 improvement), confirming the necessity of joint text-image analysis for harmful meme detection.

## 🏗️ Repository Structure

```
├── mBERT/                      # Text-only baseline (BERT multilingual)
│   ├── config.py               # Training configuration
│   ├── dataset.py              # Text dataset loader
│   ├── model.py                # Model architecture
│   ├── main.py                 # Training script
│   └── notebooks/              # Jupyter notebooks
│
├── ResNet/                     # Image-only baseline (ResNet-152)
│   ├── dataset.py              # Image dataset loader
│   ├── model.py                # ResNet model
│   ├── main.py                 # Training script
│   └── notebooks/              # Jupyter notebooks
│
├── MemeCLIP/                   # Multimodal fusion framework
│   ├── code/
│   │   ├── MemeCLIP.py         # Main model implementation
│   │   ├── configs.py          # Configuration settings
│   │   ├── datasets.py         # Dataset and collator
│   │   ├── models.py           # Helper models (adapters, classifiers)
│   │   └── main.py             # Training/testing script
│   └── notebooks/              # Google Colab notebook
│
├── Qwen2.5-VL-7B-Instruct/    # Vision-Language Model with prompting
│   ├── configs.py              # Path configurations
│   ├── model.py                # Model loading
│   ├── prompts.py              # Instruction prompts (Vietnamese)
│   ├── helpers.py              # Processing utilities
│   ├── infer.py                # Inference script
│   ├── eval.py                 # Evaluation script
│   └── notebooks/              # Performance analysis
│
└── README.md                   # This file
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- CUDA-compatible GPU (recommended)
- 16GB+ RAM

### Dependencies

```bash
# For mBERT
pip install torch transformers scikit-learn matplotlib

# For ResNet
pip install torch torchvision scikit-learn matplotlib pillow

# For MemeCLIP
pip install yacs lightning openai-clip

# For Qwen2.5-VL
pip install torch>=2.0.0 transformers>=4.49.0 qwen-vl-utils==0.0.8 flash-attn>=2.8.3
```

## 📖 Usage

### 1. mBERT (Text-Only Baseline)

```python
from mBERT.config import TrainConfig
from mBERT.main import main

# Configure and train
config = TrainConfig()
config.epochs = 15
config.batch_size = 16
config.learning_rate = 2e-5

main(config)
```

**Performance**: 71% Accuracy, 43.14% F1

### 2. ResNet-152 (Image-Only Baseline)

```python
from ResNet.main import main

# Train with default configuration
main(
    annotation_dir="path/to/annotations",
    image_dir="path/to/images",
    epochs=50,
    batch_size=16,
    learning_rate=1e-3,
    pretrained=True
)
```

**Performance**: 56% Accuracy, 40.54% F1

### 3. MemeCLIP (Multimodal Fusion)

```bash
cd MemeCLIP/code
python main.py
```

**Key Features**:
- CLIP ViT-L/14 vision-language representations
- Feature adapters with residual connections
- Cosine classifier for class imbalance
- Dual projection layers for multimodal fusion

**Performance**: 72% Accuracy, 61.60% F1

### 4. Qwen2.5-VL (Vision-Language Model)

```python
from Qwen2_5_VL_7B_Instruct.infer import main
from Qwen2_5_VL_7B_Instruct.eval import compute_metrics

# Run inference
main()

# Evaluate results
compute_metrics()
```

**Key Features**:
- Few-shot prompting with Vietnamese instructions
- Chain-of-Thought reasoning (4-step evaluation)
- 8-shot examples (7 harmful + 1 harmless)
- Multilingual OCR for text extraction

**Performance**: **76% Accuracy, 68.71% F1** (Best)

## 📝 Dataset Construction

### Collection Process
1. **Data Sources**: Facebook, Reddit, X, Pinterest, Google Images
2. **Exclusion Criteria**:
   - Resolution < 64×64 pixels
   - Non-Vietnamese text
   - Unimodal content (image-only or text-only)
   - NSFW/explicit content
   - Incomplete or fragmentary text

### Annotation Protocol
1. **Pilot Runs** (3 iterations, 12 hours)
   - 6 annotators (Gen Z university students)
   - Fleiss' Kappa progression: 49% → 63%
   
2. **Main Annotation**
   - Random pairing of annotators
   - Pairwise Cohen's Kappa: 0.68-0.88
   
3. **Consolidation**
   - Reassignment for disagreements
   - Majority voting (>2/4 votes)

## 🔬 Experimental Insights

### Key Findings

1. **Multimodal Superiority**: Multimodal models outperform unimodal baselines by 18.46% F1-score, demonstrating that harmful content emerges from text-image interaction.

2. **Text vs Image**: Text-only (mBERT: 43.14% F1) outperforms image-only (ResNet: 40.54% F1), suggesting Vietnamese memes carry more explicit harmful signals in text.

3. **VLM Promise**: Qwen2.5-VL achieves best performance (68.71% F1) through:
   - Large-scale pretraining on diverse multimodal data
   - Few-shot prompting with cultural context
   - Explicit step-by-step evaluation instructions

4. **Class Imbalance Challenge**: 2.5:1 harmless-to-harmful ratio requires careful handling through weighted metrics and class-balanced training.

## 🤝 Contributing

We welcome contributions to improve ViHarMe! Areas of interest:

- **Dataset Expansion**: Collecting more samples to reach 5,000+ images
- **Balanced Sampling**: Addressing class imbalance through data augmentation
- **Multi-task Learning**: Incorporating fine-grained type and target classification
- **Cross-lingual Transfer**: Exploring transfer learning from other languages
- **Cultural Analysis**: Studying Vietnamese-specific harmful content patterns

## ⚠️ Ethical Considerations

**Content Warning**: This dataset contains harmful content including hate speech, offensive language, and discriminatory material. It is intended **strictly for research purposes** to improve content moderation systems.

**Usage Guidelines**:
- Use only for academic and safety research
- Do not redistribute memes publicly
- Respect privacy of individuals in images
- Follow institutional review board (IRB) protocols
- Consider potential misuse in system development

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Instructor**: Thanh-Thai Do, MSc. in CS
- **Institution**: Ho Chi Minh City University of Technology (HCMUT), VNU-HCM
- **Annotation Team**: 6 Gen Z university students familiar with Vietnamese internet culture

## 📧 Contact

For questions, dataset access requests, or collaboration inquiries:

- **Authors**: Hong-Minh Nguyen (2212059), Quang-Huy Tran (2211287)
- **Institution**: HCMC University of Technology, VNU-HCM
- **Course**: Data Mining (CO3029), Semester 251, Class L02, Group 22

---

**Note**: The ViHarMe dataset is currently in experimental and development stage. A sample portion is available on [Google Drive](https://drive.google.com/drive/folders/1JcQkzuV1EZHkxYpkA3Q8Uw3EKTwhqdKk?usp=sharing).

**Disclaimer**: This research contributes to the important goal of making online spaces safer for Vietnamese-speaking communities by enabling better detection and moderation of harmful content.
