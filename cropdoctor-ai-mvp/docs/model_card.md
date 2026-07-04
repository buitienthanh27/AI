# CropDoctor AI — Model Card

## Model Information

| Field | Detail |
|-------|--------|
| **Model name** | `mesabo/agri-plant-disease-resnet50` |
| **Backbone** | ResNet-50 (pretrained on ImageNet → fine-tuned on PlantVillage) |
| **Task** | Image classification — 38 plant disease classes |
| **Input** | RGB leaf image (224×224 min) |
| **Output** | Top-K class labels + softmax confidence |
| **License** | Apache 2.0 |
| **Framework** | PyTorch 2.x + HuggingFace Transformers |

## Usage

```python
from app.services.vision_service import predict_disease
result = predict_disease(image, top_k=3)
```

## Status

**pretrained_baseline** — MVP sử dụng model đã được pre-trained từ HuggingFace.
Phase 2 sẽ fine-tune trên dataset riêng và cập nhật metric vào `/api/model/report`.

## Why ResNet-50?

- Cấu trúc baseline có thể giải thích trước giám khảo.
- Dễ chuyển qua Grad-CAM/Grad-CAM++ cho explainability.
- 38 class PlantVillage đủ cover demo mà không cần label thêm.
