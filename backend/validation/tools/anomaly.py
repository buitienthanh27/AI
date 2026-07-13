from typing import Any, Dict, List, Optional

from .base import BaseTool
from ..registry import ToolRegistry

try:
    import torch
    import torch.nn as nn

    TORCH_AVAILABLE = True
except ImportError:
    torch = None
    nn = None
    TORCH_AVAILABLE = False


if TORCH_AVAILABLE:

    class AnomalyAutoencoder(nn.Module):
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

        def forward(self, x):
            latent = self.encoder(x)
            return self.decoder(latent)


class AnomalyDetectionService:
    def __init__(self):
        self.enabled = TORCH_AVAILABLE
        self.device = "cuda" if TORCH_AVAILABLE and torch.cuda.is_available() else "cpu"
        self.model: Optional["AnomalyAutoencoder"] = None
        self.threshold = 0.5
        self.feature_stats = {}

    def detect(self, record: Dict[str, float], feature_names: List[str]) -> Dict[str, Any]:
        if not self.enabled:
            return {
                "is_anomaly": False,
                "anomaly_score": 0,
                "message": "Anomaly detection disabled because torch is not installed.",
            }

        if self.model is None:
            return {"is_anomaly": False, "anomaly_score": 0, "message": "Model is not trained."}

        values = [float(record.get(field, 0)) for field in feature_names]
        normalized = [
            (value - mean) / (std + 1e-8)
            for value, mean, std in zip(
                values,
                self.feature_stats.get("mean", [0] * len(values)),
                self.feature_stats.get("std", [1] * len(values)),
            )
        ]

        tensor_input = torch.tensor([normalized], dtype=torch.float32, device=self.device)

        with torch.no_grad():
            reconstructed = self.model(tensor_input)
            per_feature_error = ((reconstructed - tensor_input) ** 2).squeeze(0)
            if per_feature_error.dim() == 0:
                per_feature_error = per_feature_error.unsqueeze(0)
            total_error = per_feature_error.mean().item()

        is_anomaly = total_error > self.threshold
        suspicious = []
        for name, value, error in zip(feature_names, values, per_feature_error.tolist()):
            if error > self.threshold * 0.8:
                suspicious.append(
                    {
                        "field": name,
                        "value": value,
                        "error_score": round(error, 4),
                    }
                )

        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": round(total_error, 4),
            "threshold": round(self.threshold, 4),
            "suspicious_fields": suspicious,
        }


anomaly_detector_service = AnomalyDetectionService()


@ToolRegistry.register("anomaly")
class AnomalyTool(BaseTool):
    async def execute(
        self,
        data: Dict[str, Any],
        config: Dict[str, Any],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        feature_names = config.get(
            "feature_names",
            ["totalWeightKg", "farmersCount", "plotsCount", "yieldPerHa", "pricePerKg"],
        )

        try:
            anomaly_result = anomaly_detector_service.detect(record=data, feature_names=feature_names)

            if anomaly_result.get("is_anomaly"):
                return {
                    "success": False,
                    "is_anomaly": True,
                    "message": f"AI detected anomalous data (score: {anomaly_result.get('anomaly_score')})",
                    "details": anomaly_result,
                }
            return {
                "success": True,
                "is_anomaly": False,
                "details": anomaly_result,
            }
        except Exception as exc:
            return {
                "success": False,
                "message": f"Anomaly detection error: {exc}",
            }
