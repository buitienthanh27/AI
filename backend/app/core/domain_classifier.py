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

    def __init__(self, num_classes: int = 7, hidden_size: int = 384):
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
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            self.device = "mps"
        
        self._encoder = None
        self._classifier = None
        
        # Ensure we have a models directory
        self._model_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "models")
        os.makedirs(self._model_dir, exist_ok=True)
        
        self._model_path = model_path or os.path.join(self._model_dir, "domain_classifier.pt")
        self._is_trained = False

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
            self._is_trained = True
            print(f"[DomainClassifier] Loaded trained model from {self._model_path}")
        else:
            self._is_trained = False
            print("[DomainClassifier] No trained model found. Classifier head initialized for training.")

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
        if not os.path.exists(self._model_path):
            return self._keyword_fallback(text)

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
            "model_status": "trained" if self._is_trained else "untrained",
        }

    def _keyword_fallback(self, text: str) -> Dict[str, any]:
        normalized = text.lower()
        keyword_map = {
            "01-healthcare": ["patient", "benh nhan", "bệnh nhân", "ho so y te", "hồ sơ y tế", "clinic", "hospital"],
            "02-education": ["student", "hoc vien", "học viên", "learning", "course", "lop hoc", "lớp học"],
            "03-disaster-response": ["flood", "bao", "bão", "disaster", "rescue", "cuu ho", "cứu hộ", "evacuation"],
            "04-innovation": ["innovation", "sang kien", "sáng kiến", "idea", "portfolio", "r&d"],
            "05-sme-productivity": ["sme", "hr", "recruit", "tuyen dung", "tuyển dụng", "salary", "operations"],
            "06-smart-government": ["government", "public service", "cong dan", "công dân", "dossier", "thu tuc", "thủ tục"],
            "07-agriculture-eudr": ["eudr", "coffee", "cà phê", "ca phe", "farm", "geojson", "traceability", "lot", "farmer"],
        }

        raw_scores = {}
        for domain_id, keywords in keyword_map.items():
            raw_scores[domain_id] = sum(1 for keyword in keywords if keyword in normalized)

        top_domain = max(raw_scores, key=raw_scores.get)
        top_score = raw_scores[top_domain]
        if top_score == 0:
            top_domain = "05-sme-productivity"

        total = sum(raw_scores.values()) or 1
        all_scores = {
            domain_id: round(score / total, 4) if total else 0
            for domain_id, score in raw_scores.items()
        }
        if raw_scores[top_domain] == 0:
            all_scores = {domain_id: 0.0 for domain_id in DOMAIN_LABELS.values()}
            all_scores[top_domain] = 0.35

        return {
            "domain_id": top_domain,
            "confidence": all_scores[top_domain],
            "all_scores": all_scores,
            "auto_detected": True,
            "model_status": "keyword_fallback",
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
        torch.save(self._classifier.state_dict(), self._model_path)
        print(f"[Train] Model saved to {self._model_path}")

        self._classifier.eval()


# Singleton
domain_classifier = DomainClassificationService()
