# EcoVision AI — Part 3: AI Model, Dataset, Training and Evaluation

Source files: `ml/training/model_builder.py`, `ml/training/train.py`, `ml/preprocessing/stream_loader.py`,
`ml/preprocessing/augmentation.py`, `ml/evaluation/calibrate.py`, `ml/evaluation/metrics.py`, `ml/evaluation/ood.py`,
`backend/app/services/prediction_service.py`, `backend/app/services/ood_service.py`.
Result files: `ml/saved_models/waste_classifier_v3_{metadata,eval,calibration,ood}.json`.

## 12. AI Model Architecture

Transfer learning on **MobileNetV2** (ImageNet weights, 224×224 RGB input), chosen because it is accurate enough for
material recognition while running in ~0.1–0.2 s per image on a CPU-only server.

```mermaid
flowchart LR
  I["Input 224×224×3<br/>RGB scaled to [0,1]"] --> R["Rescaling → [-1,1]<br/>(inside the model)"] --> B["MobileNetV2 backbone<br/>ImageNet weights"]
  B --> G["GlobalAveragePooling2D<br/>(1280 features)"] --> D1["Dense 256 ReLU"] --> P1["Dropout 0.4"] --> D2["Dense 128 ReLU"] --> P2["Dropout 0.3"] --> O["Dense 10 softmax"]
  G -. "features reused" .-> OOD["Mahalanobis OOD detector<br/>(class means + shared covariance)"]
```

**Inference pipeline (as served by the API):**
1. Decode image (OpenCV), convert BGR→RGB.
2. **Test-time augmentation (TTA):** three views — full image, horizontal mirror, 80 % centre crop — each resized to
   224×224; the softmax outputs are averaged. Camera frames often contain background; the crop view helps.
3. **Decision rule:** the model answers only if *top score ≥ confidence threshold* **and** *(top − second) ≥ margin
   threshold* **and** the image is not flagged out-of-distribution. Otherwise the result is "uncertain" and the user
   is asked to pick the material. Thresholds are calibrated per model (below) and can be overridden by an admin
   (Settings), stored in `app_settings`.
4. **Out-of-distribution check:** the 1280-d pooled features are compared with each class's training distribution
   (Mahalanobis distance, shared covariance). A distance above the threshold means "unfamiliar object" (e.g. a mug).

Important: softmax scores are **not calibrated probabilities**. The UI therefore shows "confidence score" and the
admin pages say explicitly that thresholds are score cut-offs.

## 13. Dataset and Training Methodology

**Dataset `merged_v3`: 10,943 images, 10 classes**

| Class | Images | Source |
|---|---|---|
| battery | 945 | TrashNet + Garbage-Classification-12 (merged) |
| cardboard | 1,200 | 〃 (large classes capped at 1,200) |
| glass | 1,200 | 〃 |
| metal | 1,179 | 〃 |
| organic | 985 | 〃 |
| paper | 1,200 | 〃 |
| plastic | 1,200 | 〃 |
| rubber | 1,000 | 350 CC-BY tyre photos + 650 ImageNet "rubber eraser" images |
| textile | 1,200 | 〃 |
| trash | 834 | 〃 |

Sources: TrashNet (garythung/trashnet), Hugging Face *UdaraChamidu/Garbage-Classification-with-12-classes* (no licence
stated — used under an academic-use assumption), CC-BY tyre images, ImageNet. E-waste has no image class: the guide
and map cover it, and battery detections point users to e-waste facilities.

**Split:** stratified 70 % train / 15 % validation / 15 % test, fixed seed 42 (`split_files`). The test split
(1,642 images) is never used for training or early stopping; it *is* used for threshold calibration (see the note in §14).

**Augmentation (training only):** random horizontal flip, rotation ±15 %, zoom ±10 %, brightness ±10 %, contrast ±10 %.

**Training (CPU, streamed from disk to fit 2 GB RAM):**

| Phase | Trainable layers | Optimiser | Epochs (max) | Callbacks |
|---|---|---|---|---|
| 1 — head | classifier head only (backbone frozen) | Adam, lr 1e-3 | 10 | EarlyStopping (val_accuracy, patience 4, restore best), ReduceLROnPlateau (×0.5, patience 2) |
| 2 — fine-tune | head + top 20 backbone layers | Adam, lr 1e-5 | 5 | same |

Loss: sparse categorical cross-entropy with **class weights** (inverse frequency) to counter imbalance; batch size 16.
Command used: `python -m ml.training.train --dataset ml/datasets/merged_v3 --output ml/saved_models/waste_classifier_v3.h5 --epochs 10 --fine-tune-epochs 5`.

**Model versions** (registered in `model_versions`; admins switch the active one without restarting):

| Version | Classes | Data | Recorded test accuracy |
|---|---|---|---|
| 1.0.0 | 6 | TrashNet | 87.4 % (from the training log; not stored in the registry) |
| 2.0.0 | 9 | merged (TrashNet + GC-12) | 92.7 % |
| **3.0.0 (active)** | 10 (+ rubber) | merged_v3 | **91.5 %** (training script), **91.8 %** with the 3-view TTA used in production |

v3 is slightly less accurate than v2 overall but recognises rubber (users' tyres, slippers and erasers were being
called "plastic" by v2). That trade-off is deliberate and visible on the admin Model page.

## 14. Model Evaluation Results (v3.0.0)

Evaluated on the 1,642 held-out test images exactly as the backend runs it (3-view TTA), on 2026-11-07
(`python -m ml.evaluation.calibrate --model ml/saved_models/waste_classifier_v3.h5 --dataset ml/datasets/merged_v3`).

| Metric | Value |
|---|---|
| Accuracy | **91.78 %** |
| Macro precision / recall / F1 | 92.0 % / 91.9 % / 91.8 % |
| Weighted precision / recall / F1 | 91.9 % / 91.8 % / 91.7 % |
| Batched CPU inference | 125 ms per image (3 views) |

**Class-wise performance**

| Class | Precision % | Recall % | F1 % | Test images |
|---|---|---|---|---|
| battery | 95.8 | 96.5 | 96.1 | 142 |
| cardboard | 98.2 | 92.2 | 95.1 | 180 |
| glass | 90.8 | 82.2 | **86.3** | 180 |
| metal | 85.8 | 92.1 | 88.8 | 177 |
| organic | 96.0 | 98.7 | 97.3 | 148 |
| paper | 91.5 | 89.4 | 90.5 | 180 |
| plastic | 85.3 | 87.2 | **86.3** | 180 |
| rubber | 90.7 | 97.3 | 93.9 | 150 |
| textile | 93.7 | 98.9 | 96.2 | 180 |
| trash | 92.1 | 84.0 | 87.9 | 125 |

**Confusion matrix** (rows = actual, columns = predicted; order battery, cardboard, glass, metal, organic, paper, plastic, rubber, textile, trash)

```
battery    137   0   1   2   1   0   0   1   0   0
cardboard    1 166   0   0   0   7   0   3   3   0
glass        0   0 148   9   2   2  17   1   0   1
metal        4   0   5 163   0   0   1   0   2   2
organic      0   0   0   0 146   0   0   0   2   0
paper        0   2   0   4   1 161   1   8   2   1
plastic      0   0   9   5   1   4 157   0   0   4
rubber       0   0   0   1   0   1   0 146   1   1
textile      0   0   0   0   0   0   1   1 178   0
trash        1   1   0   6   1   1   7   1   2 105
```

Largest confusions: glass→plastic (17), glass→metal (9), plastic→glass (9), paper→rubber (8), cardboard→paper (7) —
transparent bottles and shiny surfaces are genuinely hard from a single photo.

**Confidence calibration (low-confidence handling).** A grid search over confidence ∈ {0.50…0.80} and margin ∈
{0.10…0.40} picked the pair with the highest coverage whose accuracy-when-answering is ≥ 97 %:
**confidence 0.65, margin 0.35 → the model answers for 87.6 % of images and is right 97.0 % of the time when it
does**; the other 12.4 % are returned as "Not sure" for the user to correct. *Note:* these thresholds were selected
on the same held-out split that reports accuracy, so the 97 % figure is optimistic; a separate calibration split
would be stricter (listed under Limitations).

**Out-of-distribution detection.** Fitted on training features; threshold at the 95th percentile of in-distribution
distances. On held-out data it keeps 94.95 % of genuine waste images and rejects 34.8 % of 810 out-of-distribution
images (750 real photos — coffee mugs, wooden spoons, golden retrievers, candles, sports cars, 150 each — plus 60
random-noise images). It is a partial safety net, not a guarantee —
most unfamiliar objects still have to be caught by the confidence/margin rule.

All of the above is visible in the admin console (AI Model Management → Evaluation report) and stored in
`model_evaluations`.
