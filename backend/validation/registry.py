from typing import Dict, Type, Any

# Delay import to avoid circular dependencies if needed, or rely on explicit registration
# For now, we'll store class references.

class EvaluatorRegistry:
    _evaluators: Dict[str, Type[Any]] = {}

    @classmethod
    def register(cls, name: str):
        def decorator(evaluator_cls):
            cls._evaluators[name] = evaluator_cls
            return evaluator_cls
        return decorator

    @classmethod
    def get(cls, name: str) -> Type[Any]:
        if name not in cls._evaluators:
            raise ValueError(f"Evaluator '{name}' not found in registry.")
        return cls._evaluators[name]

class ToolRegistry:
    _tools: Dict[str, Type[Any]] = {}

    @classmethod
    def register(cls, name: str):
        def decorator(tool_cls):
            cls._tools[name] = tool_cls
            return tool_cls
        return decorator

    @classmethod
    def get(cls, name: str) -> Type[Any]:
        if name not in cls._tools:
            raise ValueError(f"Tool '{name}' not found in registry.")
        return cls._tools[name]
        
    @classmethod
    def list_tools(cls) -> Dict[str, Type[Any]]:
        return cls._tools

class PromptRegistry:
    @classmethod
    def get_prompt(cls, domain_id: str, prompt_name: str) -> str:
        import os
        
        # Map domain_id to domain pack folder
        domain_folder = domain_id
        if "agriculture" in domain_id:
            domain_folder = "agriculture"
            
        # Path: backend/domain_packs/{domain_folder}/prompts/validation/{prompt_name}.md
        # Assuming current working dir or relative path is managed by the app
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        prompt_path = os.path.join(
            base_dir, "domain_packs", domain_folder, "prompts", "validation", f"{prompt_name}.md"
        )
        
        if not os.path.exists(prompt_path):
            raise FileNotFoundError(f"Prompt file not found: {prompt_path}")
            
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read()
