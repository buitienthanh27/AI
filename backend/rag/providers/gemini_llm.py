import os
from rag.interfaces.llm import BaseLLMProvider

try:
    import google.generativeai as genai
    from google.generativeai.types import HarmCategory, HarmBlockThreshold
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class GeminiLLM(BaseLLMProvider):
    """
    LLM Provider using Google Gemini API.
    Reads GEMINI_API_KEY from environment.
    """
    
    def __init__(self, model_name: str = None, api_key: str = None):
        if not GEMINI_AVAILABLE:
            raise ImportError("google-generativeai is not installed. Run `pip install google-generativeai`")
            
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            print("WARNING: GEMINI_API_KEY is not set.")
            
        genai.configure(api_key=self.api_key)
        self.model_name = model_name or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    def generate(self, prompt: str, system_prompt: str = "Bạn là một trợ lý AI thông minh.") -> str:
        try:
            # Initialize model with system instruction
            model = genai.GenerativeModel(
                model_name=self.model_name,
                system_instruction=system_prompt
            )
            
            # Configure safety settings to block none (or default)
            safety_settings = {
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            }
            
            # RAG should be deterministic, so temperature = 0.0
            generation_config = genai.types.GenerationConfig(
                temperature=0.0
            )
            
            response = model.generate_content(
                prompt,
                safety_settings=safety_settings,
                generation_config=generation_config
            )
            
            return response.text
        except Exception as e:
            print(f"Error generating LLM response from Gemini: {e}")
            return f"Xin lỗi, có lỗi xảy ra khi kết nối tới Gemini AI: {str(e)}"
