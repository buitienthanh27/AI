# PyTorch Integration — Đề Xuất Kỹ Thuật Cho AI-Native Platform

## Tổng Quan: PyTorch Phục Vụ Tầng Nào?

```
User Input
    ↓
[Layer 1] Intake ──────────────── 🔥 PyTorch #5: Document Understanding (LayoutLM)
    ↓
[Layer 2] AI Extraction ────────── 🔥 PyTorch #3: NER Model (PhoBERT)
    ↓
[Layer 3] Knowledge/RAG ────────── 🔥 PyTorch #1: Custom Embedding (sentence-transformers)
    ↓
[Layer 4] Agent Orchestration ──── 🔥 PyTorch #2: Domain Classifier (BERT fine-tuned)
    ↓
[Layer 5] Rule Engine ──────────── 🔥 PyTorch #4: Anomaly Detection (Autoencoder)
    ↓
[Layer 6] Tool/Action
    ↓
[Layer 7] Human Approval
    ↓
[Layer 8-13] State, Audit, Eval...
```

> [!IMPORTANT]
> **Nguyên tắc:** PyTorch dùng cho các task **deterministic, repeatable, offline** — không thay thế LLM cho task cần reasoning/generation. Kết hợp PyTorch + LLM API = hybrid AI stack mạnh nhất.

---

## Phương Án 1: Custom Vietnamese Embedding Model (Tầng 3 — RAG)

### Vấn đề hiện tại
File `rag.py` đang dùng OpenAI Embeddings API (`text-embedding-004`). Nếu không có API key hoặc offline, nó fallback về `_stable_fallback_embedding` (hash-based, không hiểu ngữ nghĩa).

### Giải pháp PyTorch
Dùng **sentence-transformers** (built on PyTorch) chạy local, hỗ trợ tiếng Việt tốt.

### Models đề xuất

| Model | Size | Tiếng Việt | Use case |
|-------|------|-----------|----------|
| `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | ~470MB | ✅ Tốt | General RAG, lightweight |
| `VoVanPhuc/sup-SimCSE-VietNamese-phobert-base` | ~540MB | ✅ Rất tốt | Vietnamese-specific similarity |
| `BAAI/bge-m3` | ~2.2GB | ✅ Xuất sắc | Multi-lingual, SOTA quality |
| `intfloat/multilingual-e5-small` | ~470MB | ✅ Tốt | Balanced size/quality |

### Code tích hợp

```python
# backend/app/core/pytorch_embeddings.py

import torch
import numpy as np
from typing import List, Optional
from functools import lru_cache


class PyTorchEmbeddingService:
    """
    Local embedding service dùng sentence-transformers (PyTorch).
    Không cần API key, chạy offline, hỗ trợ tiếng Việt.
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        device: Optional[str] = None,
        batch_size: int = 32,
    ):
        self.model_name = model_name
        self.batch_size = batch_size

        # Auto-detect device: CUDA > MPS (Mac) > CPU
        if device:
            self.device = device
        elif torch.cuda.is_available():
            self.device = "cuda"
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            self.device = "mps"
        else:
            self.device = "cpu"

        self._model = None
        self._tokenizer = None

    def _load_model(self):
        """Lazy load model — chỉ load khi cần lần đầu."""
        if self._model is not None:
            return

        from sentence_transformers import SentenceTransformer

        print(f"[PyTorch] Loading embedding model: {self.model_name} on {self.device}")
        self._model = SentenceTransformer(self.model_name, device=self.device)
        print(f"[PyTorch] Model loaded. Embedding dim: {self._model.get_sentence_embedding_dimension()}")

    @property
    def dimensions(self) -> int:
        self._load_model()
        return self._model.get_sentence_embedding_dimension()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed nhiều documents cùng lúc (batched)."""
        self._load_model()
        with torch.no_grad():
            embeddings = self._model.encode(
                texts,
                batch_size=self.batch_size,
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=True,  # L2 normalize → cosine = dot product
            )
        return embeddings.tolist()

    def embed_query(self, query: str) -> List[float]:
        """Embed single query."""
        self._load_model()
        with torch.no_grad():
            embedding = self._model.encode(
                query,
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=True,
            )
        return embedding.tolist()


# Singleton instance
pytorch_embeddings = PyTorchEmbeddingService()
```

### Tích hợp vào `rag.py` hiện tại

```python
# Trong rag.py, sửa __init__ của SimpleVectorDB:

def __init__(self, ...):
    # ... existing code ...
    self.embeddings_model = self._init_embeddings()

def _init_embeddings(self):
    # Priority: API key → PyTorch local → fallback
    if os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY"):
        return self._init_api_embeddings()  # existing code

    # Fallback: PyTorch local embeddings
    try:
        from app.core.pytorch_embeddings import pytorch_embeddings
        print("[RAG] Using PyTorch local embeddings")
        return pytorch_embeddings
    except ImportError:
        print("[RAG] No embedding model available, using hash fallback")
        return None
```

### Trade-off

| Tiêu chí | API (hiện tại) | PyTorch Local |
|----------|---------------|---------------|
| Quality tiếng Việt | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ (với model phù hợp) |
| Latency | ~200-500ms/batch | ~20-50ms/batch (GPU) |
| Cost | Tốn API credits | Free |
| Offline | ❌ | ✅ |
| Setup | Dễ | Cần download model (~500MB) |
| Hackathon pitch | "Dùng cloud AI" | **"Chạy local, không phụ thuộc cloud"** ← ấn tượng hơn |

---

## Phương Án 2: Domain/Case Classifier (Tầng 4 — Orchestration)

### Vấn đề hiện tại
`graph.py` nhận `domain_id` từ user chọn trên UI. Chưa có khả năng **tự động phân loại** khi user nhập text tự do.

### Giải pháp PyTorch
Fine-tune BERT/PhoBERT classifier để auto-detect domain từ input text.

### Architecture

```
User input text
    ↓
┌──────────────────────────────┐
│ PyTorch Domain Classifier    │
│ (PhoBERT fine-tuned)         │
│                              │
│ Input: raw text              │
│ Output: {                    │
│   domain_id,                 │
│   confidence,                │
│   case_type                  │
│ }                            │
└──────────────────────────────┘
    ↓
Domain Router → đúng specialist config
```

### Code

```python
# backend/app/core/domain_classifier.py

import os
import torch
import torch.nn as nn
from typing import Dict, List, Optional, Tuple


# Domain labels mapping
DOMAIN_LABELS = {
    0: "01-healthcare",
    1: "02-education",
    2: "03-disaster-response",
    3: "04-innovation",
    4: "05-sme-productivity",
    5: "06-smart-government",
    6: "07-agriculture-eudr",
}


class DomainClassifier(nn.Module):
    """
    Fine-tuned classifier cho domain routing.
    Architecture: Pre-trained encoder → Linear classifier
    """

    def __init__(self, num_classes: int = 7, hidden_size: int = 768):
        super().__init__()
        self.classifier = nn.Sequential(
            nn.Linear(hidden_size, 256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes),
        )

    def forward(self, embeddings: torch.Tensor) -> torch.Tensor:
        return self.classifier(embeddings)


class DomainClassificationService:
    """
    Service phân loại domain tự động từ text.
    Dùng sentence-transformers làm encoder + custom classifier head.
    """

    def __init__(self, model_path: Optional[str] = None):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._encoder = None
        self._classifier = None
        self._model_path = model_path or os.getenv(
            "DOMAIN_CLASSIFIER_PATH", "models/domain_classifier.pt"
        )

    def _load(self):
        if self._encoder is not None:
            return

        from sentence_transformers import SentenceTransformer

        # Encoder: multilingual model
        self._encoder = SentenceTransformer(
            "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
            device=self.device,
        )

        # Classifier head
        self._classifier = DomainClassifier(
            num_classes=len(DOMAIN_LABELS),
            hidden_size=self._encoder.get_sentence_embedding_dimension(),
        )

        # Load trained weights nếu có
        if os.path.exists(self._model_path):
            state_dict = torch.load(self._model_path, map_location=self.device)
            self._classifier.load_state_dict(state_dict)
            print(f"[DomainClassifier] Loaded trained model from {self._model_path}")
        else:
            print("[DomainClassifier] No trained model found. Using random weights (demo mode).")

        self._classifier.to(self.device)
        self._classifier.eval()

    def predict(self, text: str) -> Dict[str, any]:
        """
        Predict domain_id từ input text.

        Returns:
            {
                "domain_id": "07-agriculture-eudr",
                "confidence": 0.87,
                "all_scores": {"01-healthcare": 0.02, ...},
                "case_type_hint": "eudr_traceability_case"
            }
        """
        self._load()

        with torch.no_grad():
            # Encode text
            embedding = self._encoder.encode(
                text, convert_to_tensor=True, device=self.device
            )

            # Classify
            logits = self._classifier(embedding.unsqueeze(0))
            probabilities = torch.softmax(logits, dim=-1).squeeze()

            # Get top prediction
            top_idx = torch.argmax(probabilities).item()
            confidence = probabilities[top_idx].item()

        domain_id = DOMAIN_LABELS[top_idx]
        all_scores = {
            DOMAIN_LABELS[i]: round(probabilities[i].item(), 4)
            for i in range(len(DOMAIN_LABELS))
        }

        return {
            "domain_id": domain_id,
            "confidence": round(confidence, 4),
            "all_scores": all_scores,
            "auto_detected": True,
        }

    def train_from_mock_data(self, domain_packs_dir: str, epochs: int = 50):
        """
        Train classifier từ mock-data.json của mỗi domain pack.
        Dùng cho demo — production cần dataset lớn hơn.
        """
        import json
        from pathlib import Path

        self._load()

        texts, labels = [], []
        for label_idx, domain_id in DOMAIN_LABELS.items():
            mock_file = Path(domain_packs_dir) / domain_id / "mock-data.json"
            if not mock_file.exists():
                continue

            with open(mock_file, "r", encoding="utf-8") as f:
                mock_data = json.load(f)

            for case in mock_data.get("cases", [mock_data]):
                input_text = case.get("inputText", "")
                if input_text:
                    texts.append(input_text)
                    labels.append(label_idx)

        if not texts:
            print("[Train] No training data found.")
            return

        # Encode all texts
        with torch.no_grad():
            embeddings = self._encoder.encode(
                texts, convert_to_tensor=True, device=self.device
            )

        labels_tensor = torch.tensor(labels, device=self.device)

        # Train classifier head
        self._classifier.train()
        optimizer = torch.optim.Adam(self._classifier.parameters(), lr=1e-3)
        loss_fn = nn.CrossEntropyLoss()

        for epoch in range(epochs):
            logits = self._classifier(embeddings)
            loss = loss_fn(logits, labels_tensor)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            if (epoch + 1) % 10 == 0:
                acc = (logits.argmax(dim=-1) == labels_tensor).float().mean()
                print(f"[Train] Epoch {epoch+1}/{epochs} — loss: {loss.item():.4f}, acc: {acc.item():.2%}")

        # Save model
        os.makedirs(os.path.dirname(self._model_path), exist_ok=True)
        torch.save(self._classifier.state_dict(), self._model_path)
        print(f"[Train] Model saved to {self._model_path}")

        self._classifier.eval()


# Singleton
domain_classifier = DomainClassificationService()
```

### Tích hợp vào endpoints.py

```python
# Thêm API endpoint mới:

@router.post("/classify-domain")
async def classify_domain(req: dict):
    """Auto-detect domain từ input text bằng PyTorch classifier."""
    text = req.get("text", "")
    if not text.strip():
        raise HTTPException(400, "Text is required")

    from app.core.domain_classifier import domain_classifier
    result = domain_classifier.predict(text)
    return result


@router.post("/train-classifier")
async def train_classifier():
    """Train domain classifier từ mock data (demo only)."""
    from app.core.domain_classifier import domain_classifier
    domain_classifier.train_from_mock_data(str(_domain_root()))
    return {"status": "trained"}
```

### Pitch value
```
"Hệ thống tự động nhận diện domain từ text đầu vào bằng PyTorch classifier,
không cần user chọn thủ công. Confidence score: 87%."
```

---

## Phương Án 3: NER — Trích Xuất Thực Thể (Tầng 2 — Extraction)

### Vấn đề hiện tại
`extract_node()` gọi LLM API để trích xuất structured JSON. Tốn token, phụ thuộc API, và đôi khi LLM hallucinate field.

### Giải pháp PyTorch
Dùng **PhoBERT + Token Classification** cho NER tiếng Việt. PyTorch NER trích xuất entities trước → LLM chỉ cần "fill in the gaps".

### Architecture — Hybrid Extraction

```
Input text
    ↓
┌──────────────────────────┐
│ PyTorch NER              │  ← Fast, deterministic, free
│ (PhoBERT fine-tuned)     │
│                          │
│ Output: [                │
│   ("Đà Nẵng", LOCATION), │
│   ("12-15 triệu", MONEY),│
│   ("2 nhân viên", COUNT), │
│   ("sales", POSITION)    │
│ ]                        │
└──────────────────────────┘
    ↓
┌──────────────────────────┐
│ LLM Structured Output   │  ← Chỉ map entities → schema
│ (Gemini/GPT)             │     Ít token hơn, ít hallucinate
│                          │
│ Input: NER entities +    │
│        raw text (short)  │
│ Output: structured JSON  │
└──────────────────────────┘
```

### Code

```python
# backend/app/core/ner_extractor.py

import torch
from typing import Dict, List, Tuple, Optional


# Entity types cho AI-native platform
ENTITY_LABELS = [
    "O",            # Outside
    "B-PERSON",     # Tên người
    "I-PERSON",
    "B-LOCATION",   # Địa điểm
    "I-LOCATION",
    "B-ORG",        # Tổ chức
    "I-ORG",
    "B-MONEY",      # Tiền tệ
    "I-MONEY",
    "B-DATE",       # Ngày tháng
    "I-DATE",
    "B-QUANTITY",   # Số lượng
    "I-QUANTITY",
    "B-PRODUCT",    # Sản phẩm/hàng hóa
    "I-PRODUCT",
    "B-DOCUMENT",   # Chứng từ/tài liệu
    "I-DOCUMENT",
    "B-GEO",        # Tọa độ/vùng địa lý
    "I-GEO",
]


class NERExtractor:
    """
    Named Entity Recognition cho tiếng Việt.
    Trích xuất entities trước khi gọi LLM → giảm hallucination.
    """

    def __init__(self, model_name: str = "vinai/phobert-base-v2"):
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._model = None
        self._tokenizer = None

    def _load(self):
        if self._model is not None:
            return

        from transformers import AutoTokenizer, AutoModelForTokenClassification

        self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)

        # Nếu đã fine-tune → load model fine-tuned
        # Nếu chưa → dùng pretrained + random NER head (demo)
        self._model = AutoModelForTokenClassification.from_pretrained(
            self.model_name,
            num_labels=len(ENTITY_LABELS),
            ignore_mismatched_sizes=True,
        ).to(self.device)

        self._model.eval()
        print(f"[NER] Loaded {self.model_name} on {self.device}")

    def extract_entities(self, text: str) -> List[Dict[str, str]]:
        """
        Extract named entities from Vietnamese text.

        Returns:
            [
                {"text": "Đà Nẵng", "label": "LOCATION", "start": 45, "end": 53},
                {"text": "12-15 triệu", "label": "MONEY", "start": 70, "end": 81},
                ...
            ]
        """
        self._load()

        # Tokenize
        inputs = self._tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=512,
            return_offsets_mapping=True,
        )

        offset_mapping = inputs.pop("offset_mapping")[0]
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        # Predict
        with torch.no_grad():
            outputs = self._model(**inputs)
            predictions = torch.argmax(outputs.logits, dim=-1)[0]

        # Decode entities
        entities = []
        current_entity = None

        for idx, (pred_id, offset) in enumerate(zip(predictions, offset_mapping)):
            label = ENTITY_LABELS[pred_id.item()]
            start, end = offset.tolist()

            if start == 0 and end == 0:  # Special token
                continue

            if label.startswith("B-"):
                if current_entity:
                    entities.append(current_entity)
                current_entity = {
                    "text": text[start:end],
                    "label": label[2:],
                    "start": start,
                    "end": end,
                }
            elif label.startswith("I-") and current_entity:
                current_entity["text"] = text[current_entity["start"]:end]
                current_entity["end"] = end
            else:
                if current_entity:
                    entities.append(current_entity)
                    current_entity = None

        if current_entity:
            entities.append(current_entity)

        return entities

    def entities_to_pre_extraction(
        self, entities: List[Dict], schema_fields: List[Dict]
    ) -> Dict[str, any]:
        """
        Map NER entities → extraction schema fields.
        Giúp LLM chỉ cần verify thay vì extract từ đầu.
        """
        # Mapping entity label → likely schema field types
        label_to_field_hint = {
            "PERSON": ["name", "supplier", "farmer", "officer", "contact"],
            "LOCATION": ["location", "city", "province", "region", "address"],
            "ORG": ["company", "organization", "department", "supplier"],
            "MONEY": ["salary", "budget", "cost", "price", "amount"],
            "DATE": ["date", "start_date", "deadline", "period"],
            "QUANTITY": ["headcount", "count", "weight", "quantity", "area"],
            "PRODUCT": ["commodity", "product", "lot", "item"],
            "DOCUMENT": ["document", "certificate", "receipt", "invoice"],
            "GEO": ["coordinates", "polygon", "geojson", "farm_plot"],
        }

        pre_extracted = {}
        for entity in entities:
            hints = label_to_field_hint.get(entity["label"], [])
            for field in schema_fields:
                field_name = field.get("name", "").lower()
                if any(hint in field_name for hint in hints):
                    pre_extracted[field["name"]] = entity["text"]
                    break

        return pre_extracted


# Singleton
ner_extractor = NERExtractor()
```

### Tích hợp vào `graph.py` — Hybrid Extraction

```python
def extract_node(state: AgentState) -> Dict[str, Any]:
    # ... existing setup code ...

    # STEP 1: PyTorch NER pre-extraction (fast, deterministic)
    pre_extracted = {}
    try:
        from app.core.ner_extractor import ner_extractor
        entities = ner_extractor.extract_entities(source_text)
        pre_extracted = ner_extractor.entities_to_pre_extraction(
            entities, config["extractionSchema"].get("fields", [])
        )
        logs.append({
            "timestamp": now(),
            "step": "ner_extraction",
            "agent_name": "PyTorch NER",
            "message": f"NER trích xuất {len(entities)} entities: {[e['label'] for e in entities]}",
            "model_used": "vinai/phobert-base-v2",
            "duration_ms": 0,  # measure actual
        })
    except Exception as e:
        logs.append({"timestamp": now(), "step": "ner_extraction",
                      "message": f"NER skipped: {e}"})

    # STEP 2: LLM structured extraction (fill gaps + verify)
    # Truyền NER results vào prompt để LLM chỉ cần confirm/correct
    enhanced_prompt = system_prompt
    if pre_extracted:
        enhanced_prompt += (
            f"\n\nNER đã pre-extract các field sau, hãy verify và bổ sung:\n"
            f"{pre_extracted}"
        )

    result = llm_service.extract_structured_data(source_text, extraction_model, enhanced_prompt)
    extracted = result.model_dump()

    # Merge: NER fills missing, LLM overrides when confident
    for key, value in pre_extracted.items():
        if extracted.get(key) in [None, "", [], {}]:
            extracted[key] = value

    return {
        "extracted_data": extracted,
        "ner_entities": entities if 'entities' in dir() else [],
        # ... rest
    }
```

---

## Phương Án 4: Anomaly Detection (Tầng 5 — Rule Engine)

### Vấn đề hiện tại
`rules_engine.py` chỉ kiểm tra rule đơn giản (is_empty, >, <). Không phát hiện được **anomaly phức tạp** như sản lượng bất thường.

### Giải pháp PyTorch
Autoencoder phát hiện data point bất thường trong EUDR (yield per hectare quá cao/thấp so với historical data).

### Code

```python
# backend/app/core/anomaly_detector.py

import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Optional


class AnomalyAutoencoder(nn.Module):
    """
    Autoencoder đơn giản cho anomaly detection.
    Reconstruction error cao = dữ liệu bất thường.
    """

    def __init__(self, input_dim: int = 5, latent_dim: int = 2):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 16),
            nn.ReLU(),
            nn.Linear(16, latent_dim),
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 16),
            nn.ReLU(),
            nn.Linear(16, input_dim),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        latent = self.encoder(x)
        reconstructed = self.decoder(latent)
        return reconstructed


class AnomalyDetectionService:
    """
    Phát hiện dữ liệu bất thường trong EUDR và các domain khác.

    Ví dụ EUDR:
    - Sản lượng/ha bất thường
    - Số lượng nông hộ/diện tích không hợp lý
    - Giá thu mua ngoài khoảng bình thường
    """

    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model: Optional[AnomalyAutoencoder] = None
        self.threshold = 0.5
        self.feature_stats = {}  # mean, std cho normalize

    def train_from_historical(self, data: List[Dict[str, float]], feature_names: List[str]):
        """
        Train autoencoder từ historical data.
        Data = list of records, mỗi record có các numeric fields.
        """
        # Extract features
        features = []
        for record in data:
            row = [float(record.get(f, 0)) for f in feature_names]
            features.append(row)

        features = np.array(features, dtype=np.float32)

        # Normalize
        self.feature_stats = {
            "mean": features.mean(axis=0).tolist(),
            "std": (features.std(axis=0) + 1e-8).tolist(),
        }
        normalized = (features - np.array(self.feature_stats["mean"])) / np.array(self.feature_stats["std"])

        # Train
        tensor_data = torch.tensor(normalized, device=self.device)
        self.model = AnomalyAutoencoder(input_dim=len(feature_names)).to(self.device)
        optimizer = torch.optim.Adam(self.model.parameters(), lr=1e-3)
        loss_fn = nn.MSELoss()

        self.model.train()
        for epoch in range(200):
            reconstructed = self.model(tensor_data)
            loss = loss_fn(reconstructed, tensor_data)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

        # Set threshold = 95th percentile reconstruction error
        self.model.eval()
        with torch.no_grad():
            reconstruction = self.model(tensor_data)
            errors = ((reconstruction - tensor_data) ** 2).mean(dim=1)
            self.threshold = float(torch.quantile(errors, 0.95))

        print(f"[Anomaly] Trained. Threshold: {self.threshold:.4f}")

    def detect(
        self,
        record: Dict[str, float],
        feature_names: List[str],
    ) -> Dict[str, any]:
        """
        Detect anomaly trong 1 record.

        Returns:
            {
                "is_anomaly": True,
                "anomaly_score": 0.87,
                "threshold": 0.5,
                "suspicious_fields": ["yield_per_ha"],
                "explanation": "Sản lượng 8.5 tấn/ha vượt ngưỡng bình thường (2-4 tấn/ha)"
            }
        """
        if self.model is None:
            return {"is_anomaly": False, "anomaly_score": 0, "message": "Model chưa trained"}

        # Normalize
        values = [float(record.get(f, 0)) for f in feature_names]
        normalized = [
            (v - m) / s
            for v, m, s in zip(values, self.feature_stats["mean"], self.feature_stats["std"])
        ]

        tensor_input = torch.tensor([normalized], dtype=torch.float32, device=self.device)

        with torch.no_grad():
            reconstructed = self.model(tensor_input)
            per_feature_error = ((reconstructed - tensor_input) ** 2).squeeze()
            total_error = per_feature_error.mean().item()

        is_anomaly = total_error > self.threshold

        # Find which features are suspicious
        suspicious = []
        for i, (name, error) in enumerate(zip(feature_names, per_feature_error.tolist())):
            if error > self.threshold * 0.8:
                suspicious.append({
                    "field": name,
                    "value": values[i],
                    "error_score": round(error, 4),
                })

        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": round(total_error, 4),
            "threshold": round(self.threshold, 4),
            "suspicious_fields": suspicious,
        }


# Singleton
anomaly_detector = AnomalyDetectionService()
```

### Tích hợp vào `rules_engine.py`

```python
# Thêm vào validate_rules():

def validate_rules(domain_id, data, business_rules):
    # ... existing rule validation ...

    # PyTorch Anomaly Detection (EUDR specific)
    if domain_id == "07-agriculture-eudr":
        try:
            from app.core.anomaly_detector import anomaly_detector
            anomaly_result = anomaly_detector.detect(
                record=data,
                feature_names=["totalWeightKg", "farmersCount", "plotsCount",
                               "yieldPerHa", "pricePerKg"],
            )
            if anomaly_result.get("is_anomaly"):
                risk_flags.append({
                    "id": "ANOMALY_DETECTION",
                    "domain_id": domain_id,
                    "name": "Phát hiện dữ liệu bất thường",
                    "severity": "high",
                    "message": f"AI phát hiện dữ liệu bất thường (score: {anomaly_result['anomaly_score']})",
                    "suggested_action": "Kiểm tra lại dữ liệu sản lượng và diện tích vùng trồng",
                    "detection_method": "pytorch_autoencoder",
                    "details": anomaly_result,
                })
        except Exception:
            pass  # Graceful fallback

    # ... return results ...
```

---

## Phương Án 5: Document Understanding (Tầng 1 — Intake)

### Vấn đề
Hiện chỉ nhận text. Chưa đọc được PDF, ảnh chứng từ, Excel.

### Giải pháp PyTorch
Dùng **LayoutLMv3** hoặc **TrOCR** cho document parsing.

### Code (lightweight approach)

```python
# backend/app/core/document_parser.py

import torch
from typing import Dict, Optional
from pathlib import Path


class DocumentParser:
    """
    Parse uploaded documents thành text.
    Hỗ trợ: PDF (text), images (OCR), CSV, Excel.
    PyTorch dùng cho OCR khi cần.
    """

    def __init__(self):
        self._ocr_model = None

    def parse(self, file_path: str, file_type: str) -> Dict[str, any]:
        """
        Parse file → structured text output.
        """
        path = Path(file_path)

        if file_type in ["csv", "text/csv"]:
            return self._parse_csv(path)
        elif file_type in ["xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"]:
            return self._parse_excel(path)
        elif file_type in ["pdf", "application/pdf"]:
            return self._parse_pdf(path)
        elif file_type in ["png", "jpg", "jpeg", "image/png", "image/jpeg"]:
            return self._parse_image_ocr(path)
        elif file_type in ["geojson", "application/geo+json"]:
            return self._parse_geojson(path)
        else:
            return self._parse_text(path)

    def _parse_csv(self, path: Path) -> Dict:
        import csv
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        return {
            "type": "csv",
            "text": "\n".join([str(row) for row in rows[:50]]),
            "row_count": len(rows),
            "columns": list(rows[0].keys()) if rows else [],
            "data": rows,
        }

    def _parse_excel(self, path: Path) -> Dict:
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        sheets = {}
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            rows = []
            for row in ws.iter_rows(values_only=True, max_row=100):
                rows.append([str(cell) if cell is not None else "" for cell in row])
            sheets[sheet_name] = rows
        return {
            "type": "excel",
            "text": "\n".join(["\t".join(row) for rows in sheets.values() for row in rows[:50]]),
            "sheets": sheets,
            "sheet_names": list(sheets.keys()),
        }

    def _parse_image_ocr(self, path: Path) -> Dict:
        """OCR dùng TrOCR (PyTorch) hoặc fallback pytesseract."""
        try:
            return self._pytorch_ocr(path)
        except ImportError:
            return self._tesseract_ocr(path)

    def _pytorch_ocr(self, path: Path) -> Dict:
        """PyTorch-based OCR với TrOCR."""
        from transformers import TrOCRProcessor, VisionEncoderDecoderModel
        from PIL import Image

        if self._ocr_model is None:
            self._ocr_processor = TrOCRProcessor.from_pretrained(
                "microsoft/trocr-base-printed"
            )
            self._ocr_model = VisionEncoderDecoderModel.from_pretrained(
                "microsoft/trocr-base-printed"
            )
            if torch.cuda.is_available():
                self._ocr_model = self._ocr_model.cuda()

        image = Image.open(path).convert("RGB")
        pixel_values = self._ocr_processor(image, return_tensors="pt").pixel_values

        if torch.cuda.is_available():
            pixel_values = pixel_values.cuda()

        with torch.no_grad():
            generated_ids = self._ocr_model.generate(pixel_values, max_length=512)

        text = self._ocr_processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

        return {
            "type": "image_ocr",
            "text": text,
            "method": "pytorch_trocr",
        }

    def _parse_pdf(self, path: Path) -> Dict:
        """PDF text extraction."""
        try:
            import fitz  # PyMuPDF
            doc = fitz.open(path)
            pages_text = [page.get_text() for page in doc]
            return {
                "type": "pdf",
                "text": "\n\n".join(pages_text),
                "page_count": len(pages_text),
            }
        except ImportError:
            return {"type": "pdf", "text": "", "error": "PyMuPDF not installed"}

    def _parse_geojson(self, path: Path) -> Dict:
        import json
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        features = data.get("features", [])
        return {
            "type": "geojson",
            "text": f"GeoJSON with {len(features)} features",
            "feature_count": len(features),
            "data": data,
        }

    def _parse_text(self, path: Path) -> Dict:
        text = path.read_text(encoding="utf-8")
        return {"type": "text", "text": text}


# Singleton
document_parser = DocumentParser()
```

---

## So Sánh Tổng Hợp

| Phương án | Tầng | Model | Size | Complexity | Hackathon Impact |
|-----------|------|-------|------|-----------|-----------------|
| **#1 Embeddings** | RAG | MiniLM-L12 | ~470MB | ⭐ Dễ | ⭐⭐⭐ Cao — offline RAG |
| **#2 Classifier** | Orchestration | PhoBERT | ~540MB | ⭐⭐ Vừa | ⭐⭐⭐⭐ Rất cao — auto domain |
| **#3 NER** | Extraction | PhoBERT | ~540MB | ⭐⭐⭐ Khó | ⭐⭐⭐ Cao — hybrid extraction |
| **#4 Anomaly** | Rule Engine | Autoencoder | ~1MB | ⭐⭐ Vừa | ⭐⭐⭐⭐⭐ Rất cao — "AI phát hiện bất thường" |
| **#5 Doc Parser** | Intake | TrOCR | ~900MB | ⭐⭐⭐ Khó | ⭐⭐⭐ Cao — file upload |

---

## Đề Xuất Cho Hackathon

> [!TIP]
> **Nên implement theo thứ tự ưu tiên:**

### Ưu tiên 1 (Phải có) — Impact cao, effort thấp
1. **#1 Custom Embeddings** — Thay thế API embeddings, chạy offline
2. **#4 Anomaly Detection** — Câu pitch cực mạnh: *"PyTorch phát hiện sản lượng bất thường"*

### Ưu tiên 2 (Nên có) — Ấn tượng khi demo
3. **#2 Domain Classifier** — Auto-detect domain từ text

### Ưu tiên 3 (Bonus) — Nếu còn thời gian
4. **#5 Document Parser** — File upload thật
5. **#3 NER** — Hybrid extraction

### Requirements bổ sung

```txt
# Thêm vào requirements.txt
torch>=2.0.0
sentence-transformers>=2.2.0
transformers>=4.30.0
openpyxl>=3.1.0         # Excel parsing
PyMuPDF>=1.23.0         # PDF parsing
```

---

## Open Questions

> [!IMPORTANT]
> 1. **Máy bạn có GPU (NVIDIA CUDA) không?** Nếu không, tất cả vẫn chạy được trên CPU nhưng chậm hơn.
> 2. **Bạn muốn implement phương án nào trước?** (Recommend: #1 + #4)
> 3. **Dung lượng disk:** Sentence-transformers model ~500MB, PhoBERT ~540MB. Chấp nhận được?
> 4. **Bạn có dữ liệu historical cho EUDR anomaly training không?** Nếu chưa, tôi sẽ tạo synthetic data từ mock-data.json.
