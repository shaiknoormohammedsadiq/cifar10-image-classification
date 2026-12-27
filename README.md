# DeepVision: Automated Image Classification using CNN on CIFAR-10

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.22-orange?logo=tensorflow&logoColor=white)
![Keras](https://img.shields.io/badge/Keras-3.11-red?logo=keras&logoColor=white)
![LaTeX](https://img.shields.io/badge/Report-LaTeX-008080?logo=latex&logoColor=white)
![Accuracy](https://img.shields.io/badge/Test%20Accuracy-82.67%25-brightgreen)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

**Continuous Evaluation – Live Project (30 Marks)**  
**Course Code:** `22DS52E1OJ`  
**Institution:** Koneru Lakshmaiah Education Foundation (KLEF), Vaddeswaram

---

## 👤 Author Details

| Field | Details |
|---|---|
| **Student Name** | Shaik Noor Mohammed Sadiq |
| **Roll Number** | 25924080018 |
| **Faculty Guide** | Dr. G. Muni NagaMani |
| **Department** | School of Management / Data Science |
| **Project Title** | DeepVision — End-to-End CNN Framework for Automated Image Classification & Visual Intelligence |

---

## 📌 Project Overview

**DeepVision** is a complete, reproducible deep learning pipeline that classifies 32×32 RGB images into 10 object categories using a custom Convolutional Neural Network (CNN) trained from scratch in TensorFlow/Keras.

Rather than relying on a generic black-box pretrained model, this project builds and evaluates the full workflow:
**Data Ingestion → EDA → Preprocessing & Augmentation → Custom CNN → Training Callbacks → Test Evaluation → Qualitative Error Analysis → Business/Deployment Roadmap.**

From a managerial perspective, the project demonstrates how low-cost, auditable computer vision pipelines can automate visual inspection, content tagging, and quality control with measurable accuracy and governance-ready artifacts.

---

## 🏆 Key Results (Test Set — 10,000 Unseen Images)

| Metric | Value |
|---|---|
| **Test Accuracy** | **82.67%** |
| **Test Loss (Sparse Categorical CE)** | **0.5141** |
| **Macro Precision** | **83.06%** |
| **Macro Recall** | **82.67%** |
| **Macro F1-Score** | **82.68%** |
| **Best Validation Accuracy** | **83.14%** |
| **Total Epochs Trained** | 40 |
| **Model Parameters** | ~690k (lightweight, CPU-friendly) |

### Class-wise Highlights
- **Strongest classes:** Automobile (94.5%), Frog (94.3%), Truck (90.9%), Ship (90.6%), Horse (90.1%), Airplane (83.9%)
- **Challenging classes:** Cat (62.6%), Bird (68.4%), Dog (69.9%), Deer (81.5%)
- **Dominant confusions:** `cat ↔ dog`, `bird → frog`, `deer → frog`, `truck → automobile`

---

## 🗂️ Dataset — CIFAR-10

- **Total images:** 60,000 RGB (32×32×3)
- **Classes (10):** airplane, automobile, bird, cat, deer, dog, frog, horse, ship, truck (6,000/class)
- **Split used:** 45,000 Train / 5,000 Validation / 10,000 Test (stratified)
- **Source:** [CIFAR-10, University of Toronto](https://www.cs.toronto.edu/~kriz/cifar.html)

> Note: Raw pickle batch files (`data_batch_1..5`, `test_batch`, `batches.meta`) are excluded via `.gitignore` because they are large binary downloads. The notebook loads them locally from the project root.

---

## 🧠 Model Architecture

Custom 3-block CNN (~690k trainable parameters):

```text
Input (32×32×3)
 ├─ Block 1: Conv32 → BN → ReLU → Conv32 → BN → ReLU → MaxPool → Dropout(0.2)
 ├─ Block 2: Conv64 → BN → ReLU → Conv64 → BN → ReLU → MaxPool → Dropout(0.3)
 ├─ Block 3: Conv128 → BN → ReLU → MaxPool → Dropout(0.4)
 └─ Classifier: Flatten → Dense(256)+ReLU → Dropout(0.5) → Dense(10, Softmax)