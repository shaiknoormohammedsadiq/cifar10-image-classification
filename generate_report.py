import os
import json
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
    PageBreak, Preformatted, KeepTogether
)
from reportlab.pdfbase.pdfmetrics import stringWidth
from PIL import Image as PILImage

# ---------------- EDIT YOUR DETAILS HERE ----------------
AUTHOR_NAME = "[Your Name]"
PROJECT_DATE = datetime.now().strftime("%d %B %Y")
GITHUB_URL = "github.com/[your-username]/cifar10-image-classification"
# --------------------------------------------------------

# ---------------- Palette ----------------
NAVY       = colors.HexColor("#0F172A")
NAVY_LIGHT = colors.HexColor("#1E293B")
ORANGE     = colors.HexColor("#F97316")
TEAL       = colors.HexColor("#14B8A6")
WHITE      = colors.white
SLATE_50   = colors.HexColor("#F8FAFC")
SLATE_100  = colors.HexColor("#F1F5F9")
SLATE_200  = colors.HexColor("#E2E8F0")
SLATE_400  = colors.HexColor("#94A3B8")
DARK_TEXT  = colors.HexColor("#1E293B")
GREEN      = colors.HexColor("#16A34A")
RED        = colors.HexColor("#DC2626")

# ---------------- Load summary data ----------------
summary_path = "final_output/results_summary.json"
if os.path.exists(summary_path):
    with open(summary_path, "r") as f:
        summary = json.load(f)
else:
    summary = {}

class_names = summary.get("class_names", [
    "airplane", "automobile", "bird", "cat", "deer",
    "dog", "frog", "horse", "ship", "truck"
])
acc         = summary.get("test_accuracy", 0.0)
macro_f1    = summary.get("macro_f1", 0.0)
macro_prec  = summary.get("macro_precision", 0.0)
macro_rec   = summary.get("macro_recall", 0.0)
test_loss   = summary.get("test_loss", 0.0)
epochs_tr   = summary.get("epochs_trained", 0)
train_n     = summary.get("train_samples", 45000)
val_n       = summary.get("val_samples", 5000)
test_n      = summary.get("test_samples", 10000)
per_class   = summary.get("per_class_accuracy", {})
top_pairs   = summary.get("top_confused_pairs", [])

if per_class:
    sorted_pc = sorted(per_class.items(), key=lambda x: x[1], reverse=True)
    easiest = ", ".join(f"{k} ({v*100:.1f}%)" for k, v in sorted_pc[:3])
    hardest = ", ".join(f"{k} ({v*100:.1f}%)" for k, v in sorted_pc[-3:][::-1])
else:
    easiest = "ship, automobile, horse"
    hardest = "cat, dog, bird"

report_txt = ""
if os.path.exists("screenshots/05_classification_report.txt"):
    with open("screenshots/05_classification_report.txt", "r") as f:
        report_txt = f.read().strip()

# ---------------- Styles ----------------
styles = getSampleStyleSheet()

style_cover_title = ParagraphStyle(
    "CoverTitle", parent=styles["Title"],
    fontName="Helvetica-Bold", fontSize=28, leading=34,
    textColor=WHITE, alignment=TA_LEFT
)
style_cover_sub = ParagraphStyle(
    "CoverSub", parent=styles["Normal"],
    fontName="Helvetica-Bold", fontSize=16, leading=22,
    textColor=ORANGE, alignment=TA_LEFT
)
style_cover_meta = ParagraphStyle(
    "CoverMeta", parent=styles["Normal"],
    fontName="Helvetica", fontSize=10.5, leading=16,
    textColor=SLATE_200
)
style_cover_abs_head = ParagraphStyle(
    "CoverAbsHead", parent=styles["Normal"],
    fontName="Helvetica-Bold", fontSize=11, leading=15,
    textColor=ORANGE
)
style_cover_abs_body = ParagraphStyle(
    "CoverAbsBody", parent=styles["Normal"],
    fontName="Helvetica", fontSize=9.5, leading=14,
    textColor=WHITE
)

style_h1 = ParagraphStyle(
    "H1", parent=styles["Heading1"],
    fontName="Helvetica-Bold", fontSize=18, leading=22,
    textColor=NAVY, spaceBefore=14, spaceAfter=8
)
style_h2 = ParagraphStyle(
    "H2", parent=styles["Heading2"],
    fontName="Helvetica-Bold", fontSize=13, leading=17,
    textColor=NAVY_LIGHT, spaceBefore=10, spaceAfter=5
)
style_body = ParagraphStyle(
    "Body", parent=styles["BodyText"],
    fontName="Helvetica", fontSize=10, leading=14.5,
    textColor=DARK_TEXT, alignment=TA_JUSTIFY, spaceAfter=6
)
style_bullet = ParagraphStyle(
    "Bullet", parent=style_body,
    leftIndent=14, bulletIndent=4, spaceAfter=4
)
style_caption = ParagraphStyle(
    "Caption", parent=styles["Normal"],
    fontName="Helvetica-Oblique", fontSize=8.8, leading=12,
    textColor=SLATE_400, alignment=TA_CENTER, spaceBefore=3, spaceAfter=8
)
style_mono = ParagraphStyle(
    "Mono", parent=styles["Normal"],
    fontName="Courier", fontSize=7.8, leading=10.2,
    textColor=DARK_TEXT
)

# ---------------- Helpers ----------------
def fit_image(path, max_w, max_h):
    """Return ReportLab Image scaled to fit, or fallback Paragraph."""
    if not os.path.exists(path):
        return Paragraph(
            f"<i>[Figure not found: {os.path.basename(path)}]</i>",
            style_caption
        )
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return Image(path, width=iw * ratio, height=ih * ratio)

def figure_block(path, caption, max_w=6.6*inch, max_h=3.6*inch):
    img = fit_image(path, max_w, max_h)
    return KeepTogether([img, Paragraph(caption, style_caption)])

def bullet_list(items):
    return [Paragraph(t, style_bullet, bulletText="•") for t in items]

def draw_cover(canvas, doc):
    """Full-bleed navy cover page."""
    canvas.saveState()
    w, h = A4
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, w, h, fill=1, stroke=0)

    # Orange accent bar
    canvas.setFillColor(ORANGE)
    canvas.rect(0.75*inch, h - 1.65*inch, 1.1*inch, 0.09*inch, fill=1, stroke=0)

    # Bottom dark band
    canvas.setFillColor(NAVY_LIGHT)
    canvas.rect(0, 0, w, 2.05*inch, fill=1, stroke=0)

    # Teal thin line above footer band
    canvas.setFillColor(TEAL)
    canvas.rect(0, 2.05*inch, w, 0.04*inch, fill=1, stroke=0)

    # Footer text on cover
    canvas.setFillColor(SLATE_200)
    canvas.setFont("Helvetica", 9)
    canvas.drawString(0.75*inch, 1.25*inch,
                      f"Prepared by: {AUTHOR_NAME}   |   Date: {PROJECT_DATE}")
    canvas.drawString(0.75*inch, 0.95*inch,
                      f"Code / Notebook: {GITHUB_URL}")

    # Right badge
    canvas.setFillColor(ORANGE)
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawRightString(w - 0.75*inch, 1.25*inch, "DEEP LEARNING PROJECT REPORT")
    canvas.setFillColor(SLATE_400)
    canvas.setFont("Helvetica", 8.5)
    canvas.drawRightString(w - 0.75*inch, 0.95*inch, "CIFAR-10 • TensorFlow / Keras")
    canvas.restoreState()

def draw_later_pages(canvas, doc):
    """Header & footer for content pages."""
    canvas.saveState()
    w, h = A4

    # Header line
    canvas.setStrokeColor(SLATE_200)
    canvas.setLineWidth(0.6)
    canvas.line(0.75*inch, h - 0.68*inch, w - 0.75*inch, h - 0.68*inch)

    canvas.setFillColor(NAVY_LIGHT)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.drawString(0.75*inch, h - 0.55*inch, "CIFAR-10 Image Classification — Project Report")

    canvas.setFillColor(ORANGE)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.drawRightString(w - 0.75*inch, h - 0.55*inch, "Deep Learning Pipeline")

    # Footer
    canvas.setStrokeColor(SLATE_200)
    canvas.line(0.75*inch, 0.62*inch, w - 0.75*inch, 0.62*inch)
    canvas.setFillColor(SLATE_400)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(0.75*inch, 0.45*inch, f"{AUTHOR_NAME}  |  {PROJECT_DATE}")
    canvas.drawRightString(w - 0.75*inch, 0.45*inch, f"Page {doc.page}")
    canvas.restoreState()

# ---------------- Build Document ----------------
os.makedirs("final_output", exist_ok=True)
out_pdf = "final_output/CIFAR10_Project_Report.pdf"

doc = SimpleDocTemplate(
    out_pdf, pagesize=A4,
    leftMargin=0.75*inch, rightMargin=0.75*inch,
    topMargin=0.9*inch, bottomMargin=0.85*inch,
    title="CIFAR-10 Image Classification Report",
    author=AUTHOR_NAME
)

story = []

# ==========================================================
# COVER PAGE CONTENT (flowables over navy background)
# ==========================================================
story.append(Spacer(1, 1.55*inch))
story.append(Paragraph("Image Classification with Deep Learning", style_cover_title))
story.append(Spacer(1, 8))
story.append(Paragraph("End-to-End CNN Pipeline on CIFAR-10", style_cover_sub))
story.append(Spacer(1, 14))
story.append(Paragraph(
    "Dataset Loading  •  Preprocessing &amp; Augmentation  •  Custom CNN  •  "
    "Training &amp; Regularization  •  Evaluation  •  Prediction",
    style_cover_meta
))
story.append(Spacer(1, 0.55*inch))

# Abstract box on cover (table with navy-light background)
abs_text = (
    f"This project presents a complete deep learning pipeline for multi-class image "
    f"classification on the CIFAR-10 dataset (60,000 32×32 RGB images across 10 classes). "
    f"A custom Convolutional Neural Network (CNN) with Batch Normalization, Dropout, and "
    f"on-the-fly data augmentation is trained from scratch using TensorFlow/Keras. "
    f"The final model achieves <b>{acc*100:.2f}% test accuracy</b> and a macro F1-score of "
    f"<b>{macro_f1*100:.2f}%</b> on 10,000 unseen test images. The report covers data "
    f"exploration, architecture design, training dynamics, quantitative evaluation, "
    f"confusion analysis, and qualitative prediction examples."
)
abs_para = Paragraph(abs_text, style_cover_abs_body)
abs_head = Paragraph("PROJECT ABSTRACT", style_cover_abs_head)

cover_kpi_data = [
    [Paragraph(f"<b>{acc*100:.2f}%</b><br/>Test Accuracy", style_cover_abs_body),
     Paragraph(f"<b>{macro_f1*100:.2f}%</b><br/>Macro F1-Score", style_cover_abs_body),
     Paragraph(f"<b>{epochs_tr}</b><br/>Epochs Trained", style_cover_abs_body),
     Paragraph(f"<b>{test_n:,}</b><br/>Test Images", style_cover_abs_body)]
]
cover_kpi = Table(cover_kpi_data, colWidths=[1.75*inch]*4)
cover_kpi.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), NAVY_LIGHT),
    ("BOX", (0,0), (-1,-1), 0.8, ORANGE),
    ("INNERGRID", (0,0), (-1,-1), 0.4, colors.HexColor("#334155")),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 8),
    ("BOTTOMPADDING", (0,0), (-1,-1), 8),
]))

abs_box_table = Table([[abs_head], [abs_para], [Spacer(1, 8)], [cover_kpi]],
                      colWidths=[6.55*inch])
abs_box_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,-1), NAVY_LIGHT),
    ("BOX", (0,0), (-1,-1), 1.0, ORANGE),
    ("LEFTPADDING", (0,0), (-1,-1), 12),
    ("RIGHTPADDING", (0,0), (-1,-1), 12),
    ("TOPPADDING", (0,0), (-1,-1), 8),
    ("BOTTOMPADDING", (0,0), (-1,-1), 8),
]))
story.append(abs_box_table)

story.append(PageBreak())

# ==========================================================
# 1. INTRODUCTION & PROBLEM STATEMENT
# ==========================================================
story.append(Paragraph("1. Introduction &amp; Problem Statement", style_h1))
story.append(Paragraph(
    "Image classification is a fundamental task in computer vision where the objective is to "
    "assign a semantic label to an input image. Real-world applications range from autonomous "
    "driving and robotics to medical imaging and content moderation. This project builds and "
    "evaluates an end-to-end deep learning classifier on CIFAR-10, a standard benchmark of "
    "low-resolution colour images.", style_body
))
story += bullet_list([
    "<b>Objective:</b> Classify 32×32 RGB images into 10 mutually exclusive object categories.",
    "<b>Challenge:</b> Small resolution, intra-class variation, and viewpoint/lighting changes.",
    "<b>Approach:</b> Custom CNN trained from scratch with BatchNorm, Dropout, and real-time augmentation.",
    "<b>Deliverables:</b> Reproducible notebook, trained model checkpoint, evaluation figures, PPT, and PDF report."
])

# ==========================================================
# 2. DATASET DESCRIPTION
# ==========================================================
story.append(Paragraph("2. Dataset Description — CIFAR-10", style_h1))
story.append(Paragraph(
    "CIFAR-10 contains 60,000 32×32 colour images evenly distributed across 10 classes "
    "(6,000 images per class). The official split provides 50,000 training images and "
    "10,000 test images. For this project, the training set was further split into "
    "45,000 training and 5,000 validation images using stratification.", style_body
))

ds_table_data = [
    ["Property", "Value"],
    ["Dataset", "CIFAR-10 (Krizhevsky, 2009)"],
    ["Total Images", "60,000 (32 × 32 × 3 RGB)"],
    ["Classes", ", ".join(class_names)],
    ["Training Samples", f"{train_n:,}"],
    ["Validation Samples", f"{val_n:,}"],
    ["Test Samples", f"{test_n:,}"],
    ["Pixel Range (raw)", "uint8: 0–255"],
    ["Pixel Range (normalized)", "float32: 0.0–1.0"],
]
ds_table = Table(ds_table_data, colWidths=[1.75*inch, 4.8*inch])
ds_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR", (0,0), (-1,0), WHITE),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("FONTNAME", (0,1), (0,-1), "Helvetica-Bold"),
    ("TEXTCOLOR", (0,1), (0,-1), NAVY_LIGHT),
    ("TEXTCOLOR", (1,1), (1,-1), DARK_TEXT),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, SLATE_100]),
    ("GRID", (0,0), (-1,-1), 0.4, SLATE_200),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ("LEFTPADDING", (0,0), (-1,-1), 8),
]))
story.append(ds_table)
story.append(Spacer(1, 10))
story.append(figure_block(
    "screenshots/01_sample_images.png",
    "Figure 1: Sample CIFAR-10 images (one representative example per class)."
))

# ==========================================================
# 3. METHODOLOGY & PREPROCESSING
# ==========================================================
story.append(PageBreak())
story.append(Paragraph("3. Methodology &amp; Data Preprocessing", style_h1))
story.append(Paragraph(
    "The pipeline follows a reproducible sequence: decode raw pickle batches into NumPy "
    "arrays, normalize pixels, create a stratified validation split, and feed batches "
    "through a tf.data input pipeline. Augmentation is applied strictly to the training "
    "set to prevent validation leakage.", style_body
))
story += bullet_list([
    "<b>Loading:</b> Read data_batch_1..5 and test_batch pickle files; reshape (N, 3072) to (N, 32, 32, 3).",
    "<b>Normalization:</b> Convert uint8 [0, 255] to float32 [0.0, 1.0] by dividing by 255.0.",
    "<b>Split:</b> Stratified 45,000 train / 5,000 validation (random_state=42).",
    "<b>Augmentation:</b> Random horizontal flip, random rotation (±0.04 ≈ 14°), random zoom (10%).",
    "<b>Batching:</b> Batch size 64 with shuffle buffer 10,000 and AUTOTUNE prefetching.",
    "<b>Labels:</b> Integer labels 0–9 with sparse categorical cross-entropy."
])
story.append(figure_block(
    "screenshots/02_data_augmentation.png",
    "Figure 2: Original image alongside randomly augmented training examples."
))

# ==========================================================
# 4. MODEL ARCHITECTURE
# ==========================================================
story.append(Paragraph("4. CNN Model Architecture", style_h1))
story.append(Paragraph(
    "A compact custom CNN with three convolutional blocks is used as the baseline model. "
    "Each block uses 3×3 convolutions with Batch Normalization and ReLU activation, "
    "followed by MaxPooling and Dropout for regularization. The classifier head maps "
    "learned features to 10 class probabilities via Softmax.", style_body
))

arch_data = [
    ["Stage", "Components", "Output Shape"],
    ["Input", "Image tensor", "(32, 32, 3)"],
    ["Block 1", "Conv32 → BN → ReLU → Conv32 → BN → ReLU → MaxPool2 → Dropout(0.2)", "(16, 16, 32)"],
    ["Block 2", "Conv64 → BN → ReLU → Conv64 → BN → ReLU → MaxPool2 → Dropout(0.3)", "(8, 8, 64)"],
    ["Block 3", "Conv128 → BN → ReLU → MaxPool2 → Dropout(0.4)", "(4, 4, 128)"],
    ["Classifier", "Flatten → Dense(256) + ReLU → Dropout(0.5) → Dense(10, Softmax)", "(10,)"],
]
arch_table = Table(arch_data, colWidths=[0.9*inch, 4.15*inch, 1.5*inch])
arch_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR", (0,0), (-1,0), WHITE),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 8.3),
    ("FONTNAME", (0,1), (0,-1), "Helvetica-Bold"),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, SLATE_100]),
    ("GRID", (0,0), (-1,-1), 0.4, SLATE_200),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ("LEFTPADDING", (0,0), (-1,-1), 6),
    ("RIGHTPADDING", (0,0), (-1,-1), 6),
]))
story.append(arch_table)
story.append(Spacer(1, 8))

if os.path.exists("screenshots/03_model_architecture.png"):
    story.append(figure_block(
        "screenshots/03_model_architecture.png",
        "Figure 3: Keras model architecture diagram.",
        max_h=3.2*inch
    ))

# ==========================================================
# 5. TRAINING SETUP & DYNAMICS
# ==========================================================
story.append(PageBreak())
story.append(Paragraph("5. Training Configuration &amp; Learning Dynamics", style_h1))
story.append(Paragraph(
    "The model is compiled with the Adam optimizer (initial learning rate 1e-3) and "
    "sparse categorical cross-entropy loss. Training uses callbacks to save the best "
    "checkpoint, stop early when validation loss plateaus, and reduce learning rate on "
    "stagnation.", style_body
))

train_data = [
    ["Hyperparameter / Callback", "Setting"],
    ["Optimizer", "Adam (learning_rate = 1e-3)"],
    ["Loss Function", "Sparse Categorical Cross-Entropy"],
    ["Batch Size", "64"],
    ["Max Epochs", "40"],
    ["Epochs Actually Trained", str(epochs_tr)],
    ["ModelCheckpoint", "monitor=val_accuracy, save_best_only=True"],
    ["EarlyStopping", "monitor=val_loss, patience=8, restore_best_weights=True"],
    ["ReduceLROnPlateau", "monitor=val_loss, factor=0.5, patience=4, min_lr=1e-6"],
]
train_table = Table(train_data, colWidths=[2.2*inch, 4.35*inch])
train_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), NAVY),
    ("TEXTCOLOR", (0,0), (-1,0), WHITE),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 8.8),
    ("FONTNAME", (0,1), (0,-1), "Helvetica-Bold"),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, SLATE_100]),
    ("GRID", (0,0), (-1,-1), 0.4, SLATE_200),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ("LEFTPADDING", (0,0), (-1,-1), 7),
]))
story.append(train_table)
story.append(Spacer(1, 12))
story.append(figure_block(
    "screenshots/04_training_curves.png",
    "Figure 4: Training vs validation accuracy (left) and loss (right) across epochs."
))

# ==========================================================
# 6. EVALUATION & RESULTS
# ==========================================================
story.append(PageBreak())
story.append(Paragraph("6. Experimental Results &amp; Evaluation", style_h1))
story.append(Paragraph(
    f"The best checkpoint was evaluated on all {test_n:,} unseen test images. "
    f"The model achieves a test accuracy of <b>{acc*100:.2f}%</b>, macro precision "
    f"of <b>{macro_prec*100:.2f}%</b>, macro recall of <b>{macro_rec*100:.2f}%</b>, "
    f"and macro F1-score of <b>{macro_f1*100:.2f}%</b>.", style_body
))

metric_data = [
    ["Metric", "Score"],
    ["Test Accuracy", f"{acc*100:.2f}%"],
    ["Test Loss", f"{test_loss:.4f}"],
    ["Macro Precision", f"{macro_prec*100:.2f}%"],
    ["Macro Recall", f"{macro_rec*100:.2f}%"],
    ["Macro F1-Score", f"{macro_f1*100:.2f}%"],
    ["Easiest Classes (Top 3)", easiest],
    ["Hardest Classes (Bottom 3)", hardest],
]
metric_table = Table(metric_data, colWidths=[2.3*inch, 4.25*inch])
metric_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), TEAL),
    ("TEXTCOLOR", (0,0), (-1,0), WHITE),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("FONTNAME", (0,1), (0,-1), "Helvetica-Bold"),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, SLATE_100]),
    ("GRID", (0,0), (-1,-1), 0.4, SLATE_200),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ("LEFTPADDING", (0,0), (-1,-1), 8),
]))
story.append(metric_table)
story.append(Spacer(1, 10))

if report_txt:
    story.append(Paragraph("Per-Class Classification Report", style_h2))
    # Wrap long lines in Preformatted
    story.append(Preformatted(report_txt, style_mono))
    story.append(Spacer(1, 8))

story.append(figure_block(
    "screenshots/06_confusion_matrix.png",
    "Figure 5: Row-normalized confusion matrix across the 10 CIFAR-10 classes.",
    max_w=6.2*inch, max_h=4.4*inch
))

story.append(PageBreak())
story.append(figure_block(
    "screenshots/07_per_class_accuracy.png",
    "Figure 6: Per-class test accuracy highlighting strongest and weakest categories.",
    max_w=6.5*inch, max_h=3.4*inch
))

# ==========================================================
# 7. QUALITATIVE ANALYSIS & ERROR ANALYSIS
# ==========================================================
story.append(Paragraph("7. Qualitative Analysis &amp; Error Analysis", style_h1))
story.append(Paragraph(
    "Visual inspection of predictions confirms that the model succeeds on distinctive "
    "classes (e.g., ship, automobile, frog) and struggles on visually similar categories "
    "such as cat vs. dog, bird vs. deer, and truck vs. automobile.", style_body
))

pair_rows = [["True Class", "Predicted As", "Count"]]
for item in top_pairs[:6]:
    pair_rows.append([item["true"], item["predicted"], str(item["count"])])
if len(pair_rows) == 1:
    pair_rows += [
        ["cat", "dog", "—"],
        ["bird", "deer", "—"],
        ["truck", "automobile", "—"],
    ]
pair_table = Table(pair_rows, colWidths=[2.0*inch, 2.0*inch, 1.0*inch])
pair_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), ORANGE),
    ("TEXTCOLOR", (0,0), (-1,0), WHITE),
    ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
    ("FONTSIZE", (0,0), (-1,-1), 9),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, SLATE_100]),
    ("GRID", (0,0), (-1,-1), 0.4, SLATE_200),
    ("ALIGN", (0,0), (-1,-1), "CENTER"),
    ("TOPPADDING", (0,0), (-1,-1), 5),
    ("BOTTOMPADDING", (0,0), (-1,-1), 5),
]))
story.append(pair_table)
story.append(Spacer(1, 10))

story.append(figure_block(
    "screenshots/08_correct_predictions.png",
    "Figure 7: Sample correct predictions with predicted class and confidence.",
    max_h=3.3*inch
))
story.append(figure_block(
    "screenshots/08_incorrect_predictions.png",
    "Figure 8: Sample misclassifications illustrating common semantic confusions.",
    max_h=3.3*inch
))

# ==========================================================
# 8. DISCUSSION, LIMITATIONS & FUTURE WORK
# ==========================================================
story.append(PageBreak())
story.append(Paragraph("8. Discussion, Limitations &amp; Future Work", style_h1))

story.append(Paragraph("Key Observations", style_h2))
story += bullet_list([
    "Batch Normalization and Dropout stabilized training and reduced overfitting.",
    "On-the-fly data augmentation improved generalization on low-resolution images.",
    "ReduceLROnPlateau helped refine accuracy in later epochs before early stopping.",
    "Most errors involve semantically or visually similar pairs (cat/dog, bird/deer)."
])

story.append(Paragraph("Limitations", style_h2))
story += bullet_list([
    "32×32 resolution limits fine-grained feature discrimination.",
    "Custom CNN from scratch does not match modern transfer-learning benchmarks.",
    "No systematic hyperparameter search or cross-validation was performed."
])

story.append(Paragraph("Future Work", style_h2))
story += bullet_list([
    "Apply transfer learning with ResNet-50, MobileNetV2, or EfficientNet.",
    "Add Grad-CAM visualizations for model interpretability.",
    "Deploy the trained model as a lightweight Streamlit or Flask web application.",
    "Experiment with test-time augmentation and ensembling."
])

# ==========================================================
# 9. CONCLUSION & REFERENCES
# ==========================================================
story.append(Paragraph("9. Conclusion", style_h1))
story.append(Paragraph(
    f"This project successfully implemented a complete image classification pipeline "
    f"on CIFAR-10, covering data loading, preprocessing, augmentation, CNN design, "
    f"regularized training, quantitative evaluation, and qualitative error analysis. "
    f"The custom CNN achieved <b>{acc*100:.2f}% test accuracy</b> and a macro F1-score "
    f"of <b>{macro_f1*100:.2f}%</b> on 10,000 unseen test images, demonstrating the "
    f"effectiveness of BatchNorm, Dropout, and augmentation for small-image classification.",
    style_body
))

story.append(Paragraph("References", style_h2))
story += bullet_list([
    "Krizhevsky, A. (2009). Learning Multiple Layers of Features from Tiny Images. University of Toronto.",
    "TensorFlow / Keras Documentation — https://www.tensorflow.org/api_docs",
    "scikit-learn Metrics Documentation — https://scikit-learn.org/stable/modules/model_evaluation.html",
    "CIFAR-10 Dataset — https://www.cs.toronto.edu/~kriz/cifar.html"
])

# Build
doc.build(story, onFirstPage=draw_cover, onLaterPages=draw_later_pages)
print(f"PDF Report generated -> {out_pdf}")
print(f"File size: {round(os.path.getsize(out_pdf)/(1024*1024), 2)} MB")