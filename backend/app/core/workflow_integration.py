from typing import Dict, Any
import datetime

from workflow.interfaces import BaseNode, NodeResult
from workflow.context import WorkflowContext
from workflow.registry import NodeRegistry
from workflow.models import WorkflowDef, NodeDef, EdgeDef

# Import the existing node functions from graph.py
from app.core.graph import extract_node, validate_node

@NodeRegistry.register("legacy_extract")
class LegacyExtractNode(BaseNode):
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        state = context.snapshot()
        try:
            result = extract_node(state)
            return NodeResult(success=True, output=result)
        except Exception as e:
            return NodeResult(success=False, error=str(e))

    def validate_config(self, config: Dict[str, Any]) -> list[str]:
        return []

@NodeRegistry.register("legacy_validate")
class LegacyValidateNode(BaseNode):
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        state = context.snapshot()
        try:
            from validation import validation_platform
            domain_config = state.get("domain_config", {})
            rules_config = domain_config.get("businessRules", {})
            
            data = state.get("extracted_data", {})
            val_context = {"domain_id": state.get("domain_id")}
            
            report = await validation_platform.validate(data, rules_config, val_context)
            
            validation_results = report.model_dump()
            validation_results["errors"] = [v["message"] for v in report.violations if v.get("severity", "high") in ["high", "critical"]]
            validation_results["warnings"] = [w["message"] for w in report.warnings]
            validation_results["readiness_score"] = report.score
            
            state["validation_results"] = validation_results
            state["risk_flags"] = [f.model_dump() for f in report.risk_flags]
            state["needs_human_review"] = len(validation_results.get("errors", [])) > 0
            
            return NodeResult(success=True, output=state)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return NodeResult(success=False, error=str(e))

    def validate_config(self, config: Dict[str, Any]) -> list[str]:
        return []

@NodeRegistry.register("legacy_human_review")
class LegacyHumanReviewNode(BaseNode):
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        # Nếu chưa có biến 'human_approval' thì có nghĩa là chưa được approve
        approval = context.get("human_approval")
        
        # 'pending' or None means we should pause
        if approval == "pending" or not approval:
            return NodeResult(
                success=True,
                output={"status": "pending_approval"},
                needs_human_review=True
            )
        else:
            # Resumed -> we have the approval decision
            logs = list(context.get("audit_logs", []))
            
            if approval in ["approved", "rejected"]:
                message = "Người phụ trách đã duyệt case." if approval == "approved" else "Người phụ trách đã từ chối case."
                logs.append({
                    "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                    "step": "human_review",
                    "message": message
                })
            
            return NodeResult(
                success=True,
                output={
                    "status": "completed", 
                    "approval_status": approval,
                    "audit_logs": logs
                }
            )

    def validate_config(self, config: Dict[str, Any]) -> list[str]:
        return []

def get_intake_workflow_def() -> WorkflowDef:
    """Tạo cấu trúc DAG dựa trên Engine Workflow mới."""
    return WorkflowDef(
        id="intake_workflow",
        name="Intake Workflow",
        description="Extract -> Validate -> Human Review",
        nodes=[
            NodeDef(id="extract", name="Extract Data", type="legacy_extract", config={}),
            NodeDef(id="validate", name="Validate Data", type="legacy_validate", config={}),
            NodeDef(id="human_review", name="Human Review", type="legacy_human_review", config={})
        ],
        edges=[
            EdgeDef(source_node_id="extract", target_node_id="validate"),
            EdgeDef(source_node_id="validate", target_node_id="human_review")
        ]
    )
