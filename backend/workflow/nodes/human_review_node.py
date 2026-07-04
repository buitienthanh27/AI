from typing import Dict, Any, List
from ..interfaces import BaseNode, NodeResult
from ..context import WorkflowContext
from ..registry import NodeRegistry

@NodeRegistry.register("human_review")
class HumanReviewNode(BaseNode):
    """Pause workflow, chờ human approval."""
    
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        # Check if we already received human input
        # The engine injects human input into context with source "human_input" before resuming
        # We can check a specific flag or just assume if it's running again, it has input
        
        is_resume = context.get("_is_resume", False)
        
        if not is_resume:
            # First time hitting this node -> Pause for review
            review_prompt = context.render_template(config.get("review_prompt", "Please review."))
            
            return NodeResult(
                success=True,
                output={"review_prompt": review_prompt},
                needs_human_review=True
            )
        else:
            # Resumed -> Validate input
            required_fields = config.get("required_fields", [])
            for field in required_fields:
                if not context.has(field):
                    return NodeResult(success=False, error=f"Missing required human input: {field}")
                    
            # Reset resume flag
            context.set("_is_resume", False)
            
            return NodeResult(
                success=True,
                output={"human_reviewed": True}
            )
            
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        return []
