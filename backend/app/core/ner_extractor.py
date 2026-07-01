import os
import re

import torch
from typing import Dict, List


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
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            self.device = "mps"
            
        self._model = None
        self._tokenizer = None
        self._use_experimental_model = os.getenv("ENABLE_EXPERIMENTAL_PHOBERT_NER", "").lower() == "true"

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
        """
        if not self._use_experimental_model:
            return self._regex_entities(text)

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

    def _regex_entities(self, text: str) -> List[Dict[str, str]]:
        patterns = [
            ("MONEY", r"\b\d+(?:[.,]\d+)?\s*(?:triá»‡u|trieu|tá»·|ty|vnd|usd|eur|Ä‘á»“ng|dong)\b"),
            ("DATE", r"\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b"),
            ("QUANTITY", r"\b\d+(?:[.,]\d+)?\s*(?:kg|ha|táº¥n|tan|hectare|nhĂ¢n viĂªn|nhan vien|ngÆ°á»i|nguoi)\b"),
            ("GEO", r"\b-?\d{1,3}\.\d+,\s*-?\d{1,3}\.\d+\b"),
        ]
        entities: List[Dict[str, str]] = []
        for label, pattern in patterns:
            for match in re.finditer(pattern, text, flags=re.IGNORECASE):
                entities.append(
                    {
                        "text": match.group(0),
                        "label": label,
                        "start": match.start(),
                        "end": match.end(),
                    }
                )
        return sorted(entities, key=lambda item: item["start"])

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
            "ORG": ["company", "organization", "department", "supplier", "org"],
            "MONEY": ["salary", "budget", "cost", "price", "amount", "money"],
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
                    # We might overwrite if multiple matched, but for demo it's ok
                    pre_extracted[field["name"]] = entity["text"]
                    break

        return pre_extracted


# Singleton
ner_extractor = NERExtractor()
