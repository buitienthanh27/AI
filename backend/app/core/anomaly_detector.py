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
