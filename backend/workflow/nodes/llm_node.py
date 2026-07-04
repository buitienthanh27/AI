from typing import Dict, Any, List
from ..interfaces import BaseNode, NodeResult
from ..context import WorkflowContext
from ..registry import NodeRegistry

@NodeRegistry.register("llm")
class LLMNode(BaseNode):
    """Gọi LLM với prompt template."""
    
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        llm_provider = context.get("_llm_provider")
        if not llm_provider:
            return NodeResult(success=False, error="BaseLLMProvider not found in context (was it injected?)")
            
        prompt_template = config.get("prompt_template", "")
        system_prompt = config.get("system_prompt", "Bạn là một trợ lý AI thông minh.")
        output_key = config.get("output_key", "llm_output")
        
        # Render prompt with context variables
        prompt = context.render_template(prompt_template)
        
        try:
            # Generate answer
            # In real async implementation, this should be awaited. Currently providers might be sync.
            import asyncio
            
            # Temporary wrapper for sync generate if provider is not async
            if asyncio.iscoroutinefunction(llm_provider.generate):
                response = await llm_provider.generate(prompt=prompt, system_prompt=system_prompt)
            else:
                # Run sync generate in thread pool to not block event loop
                response = await asyncio.to_thread(llm_provider.generate, prompt=prompt, system_prompt=system_prompt)
                
            return NodeResult(
                success=True,
                output={output_key: response}
            )
        except Exception as e:
            return NodeResult(success=False, error=str(e))
            
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        errors = []
        if "prompt_template" not in config:
            errors.append("LLMNode requires 'prompt_template' config")
        return errors
