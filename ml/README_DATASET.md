# EcoVision AI – Dataset Instructions

## Recommended Dataset: TrashNet

TrashNet is a publicly available waste classification dataset containing approximately 2,527 images across 6 classes (cardboard, glass, metal, paper, plastic, trash).

**Source:** https://github.com/garythung/trashnet
**License:** MIT License

### Download Instructions
1. Visit the GitHub repository: https://github.com/garythung/trashnet
2. Download `dataset-resized.zip` from the data folder
3. Extract to `ml/datasets/trashnet/`
4. Expected structure:
   ```
   ml/datasets/trashnet/
     cardboard/   (~403 images)
     glass/       (~501 images)
     metal/       (~410 images)
     paper/       (~594 images)
     plastic/     (~482 images)
     trash/       (~137 images)
   ```

## Alternative Dataset: Garbage Classification (Kaggle)

A larger dataset with more classes is available on Kaggle:
- Dataset: "Garbage Classification" by asdasdasasdas
- URL: https://www.kaggle.com/datasets/asdasdasasdas/garbage-classification
- Requires Kaggle account to download

## Note on Model Accuracy

The trained model's accuracy depends on the dataset quality and quantity.
With TrashNet and MobileNetV2 transfer learning, expect 85–92% test accuracy.

All reported accuracy figures in the application come from actual model evaluation,
not hardcoded values.
