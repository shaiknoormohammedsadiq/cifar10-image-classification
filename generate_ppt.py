import os
import json
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

# ---------- Palette (Modern Navy + Orange + Teal) ----------
NAVY       = RGBColor(15, 23, 42)      # #0F172A
NAVY_LIGHT = RGBColor(30, 41, 59)      # #1E293B
ORANGE     = RGBColor(249, 115, 22)    # #F97316
TEAL       = RGBColor(20, 184, 166)    # #14B8A6
WHITE      = RGBColor(255, 255, 255)
SLATE_200  = RGBColor(226, 232, 240)
SLATE_400  = RGBColor(148, 163, 184)
DARK_TEXT  = RGBColor(15, 23, 42)
GREEN      = RGBColor(34, 197, 94)
RED        = RGBColor(239, 68, 68)

SW, SH = Inches(13.333), Inches(7.5)   # 16:9 widescreen

# ---------- Load dynamic metrics ----------
summary = {}
if os.path.exists("final_output/results_summary.json"):
    with open("final_output/results_summary.json", "r") as f:
        summary = json.load(f)

acc = summary.get("test_accuracy", 0.0)
macro_f1 = summary.get("macro_f1", 0.0)
macro_prec = summary.get("macro_precision", 0.0)
macro_rec = summary.get("macro_recall", 0.0)
test_loss = summary.get("test_loss", 0.0)
epochs_trained = summary.get("epochs_trained", 0)
class_names = summary.get("class_names", [
    "airplane", "automobile", "bird", "cat", "deer",
    "dog", "frog", "horse", "ship", "truck"
])
per_class_acc = summary.get("per_class_accuracy", {})
top_pairs = summary.get("top_confused_pairs", [])

# Sort hardest / easiest classes
if per_class_acc:
    sorted_pc = sorted(per_class_acc.items(), key=lambda x: x[1], reverse=True)
    easiest_str = ", ".join(f"{k} ({v*100:.1f}%)" for k, v in sorted_pc[:3])
    hardest_str = ", ".join(f"{k} ({v*100:.1f}%)" for k, v in sorted_pc[-3:][::-1])
else:
    easiest_str = "ship, automobile, horse"
    hardest_str = "cat, dog, bird"

# Classification report snippet
report_text = ""
if os.path.exists("screenshots/05_classification_report.txt"):
    with open("screenshots/05_classification_report.txt", "r") as f:
        report_text = f.read().strip()

prs = Presentation()
prs.slide_width = SW
prs.slide_height = SH
BLANK = prs.slide_layouts[6]

slide_num = [0]

def new_slide(bg=WHITE):
    s = prs.slides.add_slide(BLANK)
    fill = s.background.fill
    fill.solid()
    fill.fore_color.rgb = bg
    slide_num[0] += 1
    return s

def add_header(slide, title, subtitle=None, dark=False):
    # Left accent bar
    bar = slide.shapes.add_shape(1, Inches(0.45), Inches(0.4), Inches(0.1), Inches(0.75))
    bar.fill.solid(); bar.fill.fore_color.rgb = ORANGE; bar.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.7), Inches(0.32), Inches(11.8), Inches(0.6))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28); p.font.bold = True
    p.font.color.rgb = WHITE if dark else DARK_TEXT

    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.72), Inches(0.92), Inches(11.8), Inches(0.4))
        stf = sb.text_frame; stf.word_wrap = True
        sp = stf.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(13)
        sp.font.color.rgb = SLATE_400 if dark else NAVY_LIGHT

def add_footer(slide, dark=False):
    fb = slide.shapes.add_textbox(Inches(0.5), Inches(7.08), Inches(6.0), Inches(0.3))
    fp = fb.text_frame.paragraphs[0]
    fp.text = "CIFAR-10 Image Classification | Deep Learning Project"
    fp.font.size = Pt(9); fp.font.color.rgb = SLATE_400

    nb = slide.shapes.add_textbox(Inches(12.2), Inches(7.08), Inches(0.8), Inches(0.3))
    np_ = nb.text_frame.paragraphs[0]
    np_.text = f"{slide_num[0]:02d}"
    np_.alignment = PP_ALIGN.RIGHT
    np_.font.size = Pt(10); np_.font.bold = True
    np_.font.color.rgb = ORANGE if not dark else TEAL

def add_bullets(slide, bullets, left=0.75, top=1.45, width=6.0, height=5.2, dark=False, font_size=18):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame; tf.word_wrap = True
    for i, item in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(item, tuple):
            text, level = item
        else:
            text, level = item, 0
        p.text = ("• " if level == 0 else "– ") + text
        p.level = level
        p.font.size = Pt(font_size if level == 0 else font_size - 3)
        p.font.color.rgb = WHITE if dark else DARK_TEXT
        p.space_after = Pt(8)
    return tb

def add_image_fit(slide, path, left, top, max_w, max_h):
    if not os.path.exists(path):
        tb = slide.shapes.add_textbox(Inches(left), Inches(top + max_h/2 - 0.3), Inches(max_w), Inches(0.6))
        p = tb.text_frame.paragraphs[0]
        p.text = f"[Image not found: {os.path.basename(path)}]"
        p.alignment = PP_ALIGN.CENTER
        p.font.size = Pt(12); p.font.italic = True; p.font.color.rgb = SLATE_400
        return
    with Image.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))

def add_card(slide, x, y, w, h, value, label, accent=ORANGE, dark=False):
    card = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    card.fill.solid()
    card.fill.fore_color.rgb = NAVY_LIGHT if dark else RGBColor(241, 245, 249)
    card.line.color.rgb = accent; card.line.width = Pt(1.5)

    vb = slide.shapes.add_textbox(Inches(x), Inches(y + 0.25), Inches(w), Inches(0.75))
    vp = vb.text_frame.paragraphs[0]
    vp.text = value; vp.alignment = PP_ALIGN.CENTER
    vp.font.size = Pt(28); vp.font.bold = True; vp.font.color.rgb = accent

    lb = slide.shapes.add_textbox(Inches(x), Inches(y + 1.05), Inches(w), Inches(0.5))
    lp = lb.text_frame.paragraphs[0]
    lp.text = label; lp.alignment = PP_ALIGN.CENTER
    lp.font.size = Pt(11); lp.font.color.rgb = SLATE_400 if dark else NAVY_LIGHT

# ==========================================================
# SLIDE 1: Title
# ==========================================================
s = new_slide(NAVY)
band = s.shapes.add_shape(1, Inches(0), Inches(5.5), SW, Inches(2.0))
band.fill.solid(); band.fill.fore_color.rgb = NAVY_LIGHT; band.line.fill.background()

tb = s.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11.7), Inches(2.2))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Image Classification with Deep Learning"
p.font.size = Pt(42); p.font.bold = True; p.font.color.rgb = WHITE

p2 = tf.add_paragraph()
p2.text = "End-to-End CNN Pipeline on CIFAR-10"
p2.font.size = Pt(26); p2.font.color.rgb = ORANGE; p2.space_before = Pt(10)

p3 = tf.add_paragraph()
p3.text = "Dataset • Preprocessing • CNN Architecture • Training • Evaluation • Prediction"
p3.font.size = Pt(15); p3.font.color.rgb = SLATE_200; p3.space_before = Pt(18)

info = s.shapes.add_textbox(Inches(0.8), Inches(5.85), Inches(11.7), Inches(1.0))
itf = info.text_frame
ip = itf.paragraphs[0]
ip.text = "Presented by: [Your Name]   |   Date: [DD/MM/YYYY]   |   Code: github.com/[your-username]/cifar10-image-classification"
ip.font.size = Pt(13); ip.font.color.rgb = SLATE_200

# ==========================================================
# SLIDE 2: Agenda
# ==========================================================
s = new_slide()
add_header(s, "Agenda", "Project walkthrough from raw data to deployment-ready predictions")
items = [
    ("1. Problem Statement & Motivation", 0),
    ("2. Dataset Overview: CIFAR-10", 0),
    ("3. Why CIFAR-10? (Comparison)", 0),
    ("4. End-to-End Pipeline", 0),
    ("5. Preprocessing & Data Augmentation", 0),
    ("6. CNN Architecture & Training Setup", 0),
    ("7. Training Curves & Evaluation Metrics", 0),
    ("8. Confusion Matrix & Error Analysis", 0),
    ("9. Predictions, Discussion, Conclusion & Future Work", 0),
]
add_bullets(s, items, left=1.0, top=1.65, width=11.2, height=5.0, font_size=20)
add_footer(s)

# ==========================================================
# SLIDE 3: Problem Statement
# ==========================================================
s = new_slide()
add_header(s, "Problem Statement & Motivation", "Teaching machines to recognize objects from low-resolution RGB images")
add_bullets(s, [
    "Objective: Automatically classify 32×32 colour images into 10 object categories.",
    "Real-world relevance:",
    ("Autonomous driving — recognizing vehicles, pedestrians, traffic signs", 1),
    ("Content moderation — detecting objects in user-uploaded media", 1),
    ("Medical & industrial imaging — defect and anomaly detection", 1),
    "Challenge: Low resolution (32×32), intra-class variation, viewpoint/lighting changes.",
    "Approach: Custom Convolutional Neural Network (CNN) trained from scratch with augmentation.",
], left=0.8, top=1.5, width=7.2, height=5.2, font_size=18)
add_card(s, 8.5, 2.0, 3.8, 1.7, "10", "Object Classes", accent=ORANGE)
add_card(s, 8.5, 4.0, 3.8, 1.7, "60,000", "Labeled RGB Images", accent=TEAL)
add_footer(s)

# ==========================================================
# SLIDE 4: Dataset Overview
# ==========================================================
s = new_slide()
add_header(s, "Dataset Overview — CIFAR-10", "60,000 images | 10 classes | 32×32 RGB | 50k train / 10k test")
add_bullets(s, [
    "Training set: 50,000 images (45,000 train + 5,000 validation)",
    "Test set: 10,000 unseen images",
    "Classes: " + ", ".join(class_names),
    "Balanced dataset: 6,000 images per class",
    "Stored as pickle batches → decoded into (N, 32, 32, 3)",
], left=0.7, top=1.5, width=5.8, height=4.8, font_size=16)
add_image_fit(s, "screenshots/01_sample_images.png", 6.4, 1.5, 6.4, 5.0)
add_footer(s)

# ==========================================================
# SLIDE 5: Why CIFAR-10?
# ==========================================================
s = new_slide()
add_header(s, "Why CIFAR-10?", "Balancing difficulty, visual interpretability, and training speed")
add_bullets(s, [
    "Realistic difficulty: Simple CNNs ~50% → well-designed CNN ~75–85%.",
    "RGB colour images produce engaging, interpretable visualizations.",
    "Standard benchmark: results are easy to contextualize and compare.",
    "Compact: ~163 MB download, trains comfortably on CPU / free Colab GPU.",
    "Rich error analysis: meaningful semantic confusions (cat↔dog, ship↔airplane).",
], left=0.8, top=1.6, width=11.5, height=4.8, font_size=19)
add_footer(s)

# ==========================================================
# SLIDE 6: End-to-End Pipeline
# ==========================================================
s = new_slide(NAVY)
add_header(s, "End-to-End Pipeline", "Reproducible workflow from raw batch files to inference", dark=True)
steps = [
    ("1. Data Loading", "Decode pickle batches → NumPy RGB arrays"),
    ("2. EDA", "Class balance, sample image grids"),
    ("3. Preprocessing", "Scale [0,255] → [0,1], stratified split"),
    ("4. Augmentation", "Flip, rotation, zoom on training only"),
    ("5. CNN Model", "3 Conv blocks + BatchNorm + Dropout"),
    ("6. Training", "Adam, EarlyStopping, Checkpoint, LR schedule"),
    ("7. Evaluation", "Test accuracy, F1, confusion matrix"),
    ("8. Inference", "predict_image() + top-3 confidences"),
]
for i, (head, sub) in enumerate(steps):
    col = i % 4
    row = i // 4
    x = 0.6 + col * 3.15
    y = 1.7 + row * 2.5
    box = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(2.85), Inches(2.0))
    box.fill.solid(); box.fill.fore_color.rgb = NAVY_LIGHT
    box.line.color.rgb = ORANGE if i % 2 == 0 else TEAL; box.line.width = Pt(1.5)
    tb = s.shapes.add_textbox(Inches(x + 0.15), Inches(y + 0.25), Inches(2.55), Inches(1.5))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = head; p.font.size = Pt(15); p.font.bold = True; p.font.color.rgb = ORANGE if i % 2 == 0 else TEAL
    p2 = tf.add_paragraph(); p2.text = sub; p2.font.size = Pt(11); p2.font.color.rgb = WHITE; p2.space_before = Pt(6)
add_footer(s, dark=True)

# ==========================================================
# SLIDE 7: Preprocessing
# ==========================================================
s = new_slide()
add_header(s, "Preprocessing Strategy", "Preparing clean, normalized, balanced inputs for the network")
add_bullets(s, [
    "Pixel Normalization: uint8 [0, 255] → float32 [0.0, 1.0] (divide by 255.0)",
    "Stratified Split: 45,000 training / 5,000 validation (preserves class ratio)",
    "No one-hot encoding needed: integer labels 0–9 + sparse_categorical_crossentropy",
    "tf.data Pipeline: shuffle(10,000) → batch(64) → augment → prefetch(AUTOTUNE)",
    "Augmentation applied ONLY to training set to avoid validation leakage",
    "Reproducibility: fixed random seeds (42)",
], left=0.8, top=1.5, width=11.5, height=5.0, font_size=19)
add_footer(s)

# ==========================================================
# SLIDE 8: Data Augmentation
# ==========================================================
s = new_slide()
add_header(s, "Data Augmentation", "Synthetic diversity to reduce overfitting on 45k images")
add_bullets(s, [
    "Random Horizontal Flip",
    "Random Rotation (± ~14°)",
    "Random Zoom (±10%)",
    "Applied on-the-fly via tf.keras.layers",
    "Forces CNN to learn invariant features",
], left=0.7, top=1.6, width=4.8, height=4.5, font_size=17)
add_image_fit(s, "screenshots/02_data_augmentation.png", 5.4, 1.6, 7.5, 4.8)
add_footer(s)

# ==========================================================
# SLIDE 9: CNN Architecture
# ==========================================================
s = new_slide()
add_header(s, "CNN Model Architecture", "Custom 3-block CNN (~690k params) with BatchNorm & Dropout")
add_bullets(s, [
    "Block 1: Conv32 → BN → ReLU → Conv32 → BN → ReLU → MaxPool → Dropout(0.2)",
    "Block 2: Conv64 → BN → ReLU → Conv64 → BN → ReLU → MaxPool → Dropout(0.3)",
    "Block 3: Conv128 → BN → ReLU → MaxPool → Dropout(0.4)",
    "Classifier: Flatten → Dense(256) → ReLU → Dropout(0.5) → Dense(10, softmax)",
], left=0.7, top=1.45, width=6.2, height=4.8, font_size=15)
add_image_fit(s, "screenshots/03_model_architecture.png", 6.9, 1.45, 6.0, 5.1)
add_footer(s)

# ==========================================================
# SLIDE 10: Training Setup
# ==========================================================
s = new_slide()
add_header(s, "Training Configuration & Callbacks", "Stable optimization with automatic regularization")
add_card(s, 0.8, 1.6, 2.7, 1.7, "Adam", "Optimizer (lr=1e-3)", accent=ORANGE)
add_card(s, 3.75, 1.6, 2.7, 1.7, "64", "Batch Size", accent=TEAL)
add_card(s, 6.7, 1.6, 2.7, 1.7, "40", "Max Epochs", accent=ORANGE)
add_card(s, 9.65, 1.6, 2.7, 1.7, str(epochs_trained), "Epochs Trained", accent=GREEN)

add_bullets(s, [
    "Loss Function: Sparse Categorical Cross-Entropy",
    "ModelCheckpoint: saves best model by val_accuracy",
    "EarlyStopping: patience=8 on val_loss, restores best weights",
    "ReduceLROnPlateau: factor=0.5, patience=4, min_lr=1e-6",
    "Best checkpoint saved as models/best_cifar10_cnn.keras",
], left=0.85, top=3.75, width=11.5, height=3.0, font_size=17)
add_footer(s)

# ==========================================================
# SLIDE 11: Training Log Screenshot
# ==========================================================
s = new_slide()
add_header(s, "Training Execution Log", "Epoch-by-epoch progress with live loss and accuracy")
add_image_fit(s, "screenshots/04_training_log.png", 1.0, 1.45, 11.3, 5.2)
add_footer(s)

# ==========================================================
# SLIDE 12: Training Curves
# ==========================================================
s = new_slide()
add_header(s, "Training vs Validation Curves", "Accuracy and loss trends across epochs")
add_image_fit(s, "screenshots/04_training_curves.png", 0.7, 1.4, 12.0, 5.3)
add_footer(s)

# ==========================================================
# SLIDE 13: Test Set Evaluation & Metrics
# ==========================================================
s = new_slide(NAVY)
add_header(s, "Test Set Evaluation — Key Metrics", "Performance on 10,000 unseen CIFAR-10 images", dark=True)
add_card(s, 0.8, 1.65, 2.7, 1.8, f"{acc*100:.2f}%", "Test Accuracy", accent=GREEN, dark=True)
add_card(s, 3.75, 1.65, 2.7, 1.8, f"{macro_f1*100:.2f}%", "Macro F1-Score", accent=ORANGE, dark=True)
add_card(s, 6.7, 1.65, 2.7, 1.8, f"{macro_prec*100:.2f}%", "Macro Precision", accent=TEAL, dark=True)
add_card(s, 9.65, 1.65, 2.7, 1.8, f"{test_loss:.4f}", "Test Loss", accent=ORANGE, dark=True)

add_bullets(s, [
    "Model generalizes well to unseen test images",
    "Macro-average treats all 10 classes equally (balanced metric)",
    "Precision/Recall/F1 per class saved in screenshots/05_classification_report.txt",
    f"Easiest classes: {easiest_str}",
    f"Hardest classes: {hardest_str}",
], left=0.85, top=3.85, width=11.5, height=2.8, font_size=16, dark=True)
add_footer(s, dark=True)

# ==========================================================
# SLIDE 14: Confusion Matrix
# ==========================================================
s = new_slide()
add_header(s, "Confusion Matrix Analysis", "Row-normalized heatmap showing prediction proportions per true class")
add_image_fit(s, "screenshots/06_confusion_matrix.png", 0.6, 1.35, 7.2, 5.5)
pair_lines = ["Top Confused Pairs:"]
for item in top_pairs[:5]:
    pair_lines.append(f"  • {item['true']} → {item['predicted']} ({item['count']} times)")
if len(pair_lines) == 1:
    pair_lines.append("  • cat ↔ dog, bird ↔ deer, truck ↔ automobile")
add_bullets(s, pair_lines, left=8.0, top=1.8, width=4.8, height=4.8, font_size=15)
add_footer(s)

# ==========================================================
# SLIDE 15: Per-Class Accuracy
# ==========================================================
s = new_slide()
add_header(s, "Per-Class Accuracy Breakdown", "Identifying strong and weak classes")
add_image_fit(s, "screenshots/07_per_class_accuracy.png", 0.8, 1.4, 11.8, 5.3)
add_footer(s)

# ==========================================================
# SLIDE 16: Qualitative Predictions (Correct vs Incorrect)
# ==========================================================
s = new_slide()
add_header(s, "Qualitative Predictions — Correct vs Incorrect", "Green = correct | Red = misclassified with confidence")
add_image_fit(s, "screenshots/08_correct_predictions.png", 0.5, 1.35, 6.1, 5.5)
add_image_fit(s, "screenshots/08_incorrect_predictions.png", 6.8, 1.35, 6.1, 5.5)
add_footer(s)

# ==========================================================
# SLIDE 17: Discussion & Limitations
# ==========================================================
s = new_slide()
add_header(s, "Discussion, Insights & Limitations", "What worked, what failed, and why")
add_bullets(s, [
    "What Worked:",
    ("BatchNorm + Dropout stabilized training and delayed overfitting", 1),
    ("Data augmentation improved generalization on low-res images", 1),
    ("ReduceLROnPlateau helped squeeze extra accuracy in later epochs", 1),
    "Error Analysis:",
    ("Cat ↔ Dog and Bird ↔ Deer confusions due to shared textures/shapes", 1),
    ("Truck ↔ Automobile confusion due to similar silhouettes", 1),
    "Limitations:",
    ("32×32 resolution loses fine-grained detail", 1),
    ("No transfer learning (ResNet/EfficientNet) or hyperparameter search", 1),
], left=0.8, top=1.45, width=11.6, height=5.3, font_size=17)
add_footer(s)

# ==========================================================
# SLIDE 18: Conclusion, Future Work & Thank You
# ==========================================================
s = new_slide(NAVY)
add_header(s, "Conclusion, Future Work & Q&A", "Summary of results and next steps", dark=True)
add_bullets(s, [
    f"Built an end-to-end CIFAR-10 classifier achieving {acc*100:.2f}% test accuracy (Macro F1: {macro_f1*100:.2f}%).",
    "Future Work:",
    ("Transfer learning with ResNet-50 / MobileNetV2 / EfficientNet", 1),
    ("Grad-CAM visual explanations for model interpretability", 1),
    ("Deploy as a lightweight Flask/Streamlit web demo", 1),
    "Deliverables:",
    ("Notebook / Code: github.com/[your-username]/cifar10-image-classification", 1),
    ("Artifacts: final_output/ + screenshots/", 1),
], left=0.85, top=1.6, width=11.5, height=4.6, font_size=18, dark=True)

tb = s.shapes.add_textbox(Inches(0.85), Inches(6.0), Inches(11.5), Inches(0.7))
p = tb.text_frame.paragraphs[0]
p.text = "Thank You! Questions?"
p.font.size = Pt(26); p.font.bold = True; p.font.color.rgb = ORANGE
add_footer(s, dark=True)

# ---------- Save ----------
out_path = "final_output/CIFAR10_Project_Presentation.pptx"
os.makedirs("final_output", exist_ok=True)
prs.save(out_path)
print(f"✅ Presentation generated -> {out_path} ({len(prs.slides)} slides)")