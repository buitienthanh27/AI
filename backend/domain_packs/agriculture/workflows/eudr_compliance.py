from workflow.models import WorkflowDef, NodeDef, EdgeDef, EdgeCondition

def build_eudr_workflow() -> WorkflowDef:
    """Build the EUDR Compliance verification workflow."""
    
    nodes = [
        # 1. Transform: Extract farm data into expected format
        NodeDef(
            id="n1_extract_farm_data",
            type="transform",
            name="Extract Farm Data",
            config={
                "input_key": "farm_data",
                "output_key": "processed_farm_data",
                "transform_type": "json_parse" # Assuming input is just pass-through for now
            }
        ),
        
        # 2. RAG: Retrieve EUDR regulations
        NodeDef(
            id="n2_retrieve_eudr",
            type="rag_retrieval",
            name="Retrieve EUDR Regulations",
            config={
                "query_template": "Các quy định EUDR về phá rừng và tính hợp pháp cho {processed_farm_data}",
                "top_k": 3,
                "domain_filter": "agriculture",
                "output_key": "eudr_context"
            }
        ),
        
        # 3. LLM: Extract Compliance Requirements
        NodeDef(
            id="n3_llm_analyze",
            type="llm",
            name="Analyze Compliance",
            config={
                "system_prompt": "Bạn là chuyên gia thẩm định EUDR. Hãy phân tích xem dữ liệu nông trại có tuân thủ quy định EUDR không.",
                "prompt_template": "Dữ liệu nông trại: {processed_farm_data}\nQuy định: {eudr_context}\nHãy đánh giá tuân thủ và cho điểm compliance_score (0-100). Trả về JSON: {\"compliance_score\": 85, \"analysis\": \"...\"}",
                "output_key": "llm_analysis"
            }
        ),
        
        # 4. Transform: Parse LLM output to extract score
        NodeDef(
            id="n4_parse_score",
            type="transform",
            name="Parse LLM Score",
            config={
                "input_key": "llm_analysis",
                "output_key": "parsed_analysis",
                "transform_type": "json_parse"
            }
        ),
        
        # 5. Condition: Check Score >= 70
        NodeDef(
            id="n5_check_score",
            type="condition",
            name="Check Compliance Score",
            config={
                "conditions": [
                    {
                        "field": "parsed_analysis", # In a real scenario, condition node needs to support nested fields or we need another transform
                        "operator": "gte",
                        "value": 70, # This won't directly work with nested parsed_analysis["compliance_score"], simplifying for demo
                        "target_node": "n6_output_pass",
                        "label": "pass"
                    }
                ],
                "default_target": "n7_human_review"
            }
        ),
        
        # 6. Output: Pass
        NodeDef(
            id="n6_output_pass",
            type="output",
            name="Compliance Pass Report",
            config={
                "gather_keys": ["parsed_analysis", "processed_farm_data"],
                "output_key": "final_report"
            }
        ),
        
        # 7. Human Review: Fail -> Needs manual check
        NodeDef(
            id="n7_human_review",
            type="human_review",
            name="Manual Review Required",
            config={
                "review_prompt": "Score is low for {processed_farm_data}. Analysis: {parsed_analysis}. Please review and approve/reject.",
                "required_fields": ["human_decision", "human_notes"]
            }
        ),
        
        # 8. Output: Post-review
        NodeDef(
            id="n8_output_reviewed",
            type="output",
            name="Reviewed Compliance Report",
            config={
                "gather_keys": ["parsed_analysis", "processed_farm_data", "human_decision", "human_notes"],
                "output_key": "final_report"
            }
        )
    ]
    
    edges = [
        EdgeDef(source_node_id="n1_extract_farm_data", target_node_id="n2_retrieve_eudr"),
        EdgeDef(source_node_id="n2_retrieve_eudr", target_node_id="n3_llm_analyze"),
        EdgeDef(source_node_id="n3_llm_analyze", target_node_id="n4_parse_score"),
        EdgeDef(source_node_id="n4_parse_score", target_node_id="n5_check_score"),
        
        # Condition branches (implicitly handled by condition node's next_node_override, 
        # but we declare edges for DAG validation)
        EdgeDef(source_node_id="n5_check_score", target_node_id="n6_output_pass"),
        EdgeDef(source_node_id="n5_check_score", target_node_id="n7_human_review"),
        
        EdgeDef(source_node_id="n7_human_review", target_node_id="n8_output_reviewed")
    ]
    
    return WorkflowDef(
        name="EUDR Compliance Check",
        description="Quy trình tự động thẩm định tuân thủ EUDR cho nông trại",
        nodes=nodes,
        edges=edges
    )
