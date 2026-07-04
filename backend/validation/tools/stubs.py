from typing import Any, Dict
from .base import BaseTool
from ..registry import ToolRegistry

@ToolRegistry.register("ocr")
class OCRTool(BaseTool):
    async def execute(self, data: Dict[str, Any], config: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        return {"success": True, "message": "OCR check passed (Stub)"}

@ToolRegistry.register("geospatial")
class GeospatialTool(BaseTool):
    async def execute(self, data: Dict[str, Any], config: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        return {"success": True, "message": "Geospatial check passed (Stub)"}

@ToolRegistry.register("qr")
class QRTool(BaseTool):
    async def execute(self, data: Dict[str, Any], config: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        return {"success": True, "message": "QR validation passed (Stub)"}
