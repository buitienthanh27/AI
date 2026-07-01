import os
from typing import Type, TypeVar

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel

load_dotenv()

T = TypeVar("T", bound=BaseModel)


class LLMService:
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
        self.gemini_base_url = os.getenv(
            "GEMINI_OPENAI_BASE_URL",
            "https://generativelanguage.googleapis.com/v1beta/openai/",
        )

        if self.openai_key:
            self.provider = "openai"
            self.llm = ChatOpenAI(
                model=self.openai_model,
                temperature=0,
                api_key=self.openai_key,
                request_timeout=30,
                max_retries=1,
            )
        elif self.gemini_key:
            self.provider = "gemini"
            self.llm = ChatOpenAI(
                model=self.gemini_model,
                temperature=0,
                api_key=self.gemini_key,
                base_url=self.gemini_base_url,
                request_timeout=30,
                max_retries=1,
            )
        else:
            self.provider = "offline"
            self.llm = None

    def extract_structured_data(self, text: str, schema: Type[T], system_prompt: str) -> T:
        if self.llm is None:
            print("LLM is not configured. Returning empty structured result.")
            return schema.model_construct()

        try:
            structured_llm = self.llm.with_structured_output(schema)
            prompt = ChatPromptTemplate.from_messages(
                [
                    ("system", system_prompt),
                    ("user", "Hãy phân tích nội dung sau và trích xuất dữ liệu theo schema:\n\n{text}"),
                ]
            )
            chain = prompt | structured_llm
            return chain.invoke({"text": text})
        except Exception as e:
            print(f"Error in extract_structured_data with provider={self.provider}, model={self.model_name}: {e}")
            return schema.model_construct()

    @property
    def model_name(self) -> str:
        if self.provider == "openai":
            return self.openai_model
        if self.provider == "gemini":
            return self.gemini_model
        return "offline"


llm_service = LLMService()
