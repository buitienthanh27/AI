import os
from rag.interfaces.llm import BaseLLMProvider

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


class OpenAILLM(BaseLLMProvider):
    """
    LLM Provider using OpenAI API.
    Can also be used to connect to Local LLMs (like LM Studio) by changing the base_url.
    """
    
    def __init__(self, model_name: str = "gpt-4o-mini", api_key: str = None, base_url: str = None):
        if not OPENAI_AVAILABLE:
            raise ImportError("openai library is not installed. Run `pip install openai`")
            
        self.model_name = model_name
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "dummy-key")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL")
        
        # Initialize the OpenAI Client
        client_kwargs = {"api_key": self.api_key}
        if self.base_url:
            client_kwargs["base_url"] = self.base_url
            
        self.client = OpenAI(**client_kwargs)

    def generate(self, prompt: str, system_prompt: str = "Bạn là một trợ lý AI thông minh.") -> str:
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ]
            
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.0 # RAG should be deterministic
            )
            
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error generating LLM response: {e}")
            return f"Xin lỗi, có lỗi xảy ra khi kết nối tới AI: {str(e)}"
