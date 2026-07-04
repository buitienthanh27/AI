import os
from dotenv import load_dotenv

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-v4-pro")
VISION_MODEL_ID = os.getenv("VISION_MODEL_ID", "mesabo/agri-plant-disease-resnet50")
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"
