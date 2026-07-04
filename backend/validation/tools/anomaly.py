import torch
import torch.nn as nn
import numpy as np
from typing import Dict, List, Optional, Any
from .base import BaseTool
from ..registry import ToolRegistry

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

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        latent = self.encoder(x)
        reconstructed = self.decoder(latent)
        return reconstructed

class AnomalyDetectionService:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model: Optional[AnomalyAutoencoder] = None
        self.threshold = 0.5
        self.feature_stats = {}

    def detect(self, record: Dict[str, float], feature_names: List[str]) -> Dict[str, Any]:
        if self.model is None:
            return {"is_anomaly": False, "anomaly_score": 0, "message": "Model chưa trained"}

        # Normalize
        values = [float(record.get(f, 0)) for f in feature_names]
        normalized = [
            (v - m) / (s + 1e-8)
            for v, m, s in zip(values, self.feature_stats.get("mean", [0]*len(values)), self.feature_stats.get("std", [1]*len(values)))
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

# Global singleton for the service
anomaly_detector_service = AnomalyDetectionService()

@ToolRegistry.register("anomaly")
class AnomalyTool(BaseTool):
    async def execute(self, data: Dict[str, Any], config: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        feature_names = config.get("feature_names", ["totalWeightKg", "farmersCount", "plotsCount", "yieldPerHa", "pricePerKg"])
        
        try:
            anomaly_result = anomaly_detector_service.detect(record=data, feature_names=feature_names)
            
            if anomaly_result.get("is_anomaly"):
                return {
                    "success": False,
                    "is_anomaly": True,
                    "message": f"AI phát hiện dữ liệu bất thường (score: {anomaly_result.get('anomaly_score')})",
                    "details": anomaly_result
                }
            return {
                "success": True,
                "is_anomaly": False,
                "details": anomaly_result
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Anomaly detection error: {str(e)}"
            }
