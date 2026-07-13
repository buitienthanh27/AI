import os
import sys
import json
import time
import logging
from tabulate import tabulate

# force utf-8 stdout for Windows encoding support
try:
    sys.stdout = open(sys.stdout.fileno(), mode="w", encoding="utf-8", errors="replace")
    sys.stderr = open(sys.stderr.fileno(), mode="w", encoding="utf-8", errors="replace")
except Exception:
    pass

# Setup python path
backend_root = os.path.dirname(os.path.abspath(__file__))
if backend_root not in sys.path:
    sys.path.insert(0, backend_root)

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("evaluation_runner")

from dotenv import load_dotenv
load_dotenv(os.path.join(backend_root, ".env"))

from core.dependencies import get_llm_provider
from rag.evaluation.llm_judge import LLMJudgeEvaluator
from registries.capability_registry import get_capability_registry

def run_evaluations(prompt_version="v2"):
    dataset_path = os.path.join(backend_root, "rag", "evaluation", "golden_dataset.json")
    
    if not os.path.exists(dataset_path):
        logger.error(f"Golden dataset not found at {dataset_path}")
        return

    with open(dataset_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)
        
    logger.info(f"Loaded {len(dataset)} evaluation questions.")
    
    registry = get_capability_registry()
    evaluator = LLMJudgeEvaluator(llm=get_llm_provider(), registry=registry)
    
    results = []
    
    for i, item in enumerate(dataset):
        query = item["query"]
        context = item["context"]
        domain = item.get("domain", "default")
        
        logger.info(f"--- Question {i+1}/{len(dataset)}: {query} ---")
        
        # Use actual RAG API logic to evaluate the REAL system
        from api.v1.rag import get_rag_context as _get_ctx
        ctx = _get_ctx()
        agent = ctx["domain_registry"].get_agent(domain)
        
        if not agent:
            logger.error(f"Agent for domain {domain} not found. Skipping.")
            continue
            
        start_time = time.time()
        answer = agent.ask(query, session_id="eval_session", tenant_id="eval_tenant")
        latency = time.time() - start_time
        
        logger.info(f"Generated Answer: {answer[:100]}...")
        
        # Evaluate
        eval_result = evaluator.evaluate(
            query=query,
            answer=answer,
            context=context,
            domain=domain,
            prompt_version=prompt_version,
            latency=latency
        )
        
        if eval_result:
            results.append({
                "Question": query[:50] + "...",
                "Domain": domain,
                "Faithfulness": eval_result["faithfulness_score"],
                "Relevance": eval_result["relevance_score"],
                "Latency (s)": round(latency, 2)
            })
            
        logger.info("Sleeping for 2 seconds to avoid rate limits...")
        time.sleep(2)
            
    # Print Overall Report
    if results:
        print("\n=== OVERALL EVALUATION REPORT ===")
        print(f"Prompt Version: {prompt_version}")
        print(tabulate(results, headers="keys", tablefmt="grid"))
        
        avg_faithfulness = sum(r["Faithfulness"] for r in results) / len(results)
        avg_relevance = sum(r["Relevance"] for r in results) / len(results)
        avg_latency = sum(r["Latency (s)"] for r in results) / len(results)
        
        print("\n--- SUMMARY ---")
        print(f"Average Faithfulness: {avg_faithfulness:.2f}/10")
        print(f"Average Relevance:    {avg_relevance:.2f}/10")
        print(f"Average Latency:      {avg_latency:.2f}s")
    else:
        logger.warning("No evaluation results generated.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run AI Evaluations")
    parser.add_argument("--version", type=str, default="v2", help="Prompt version to evaluate")
    args = parser.parse_args()
    
    run_evaluations(prompt_version=args.version)
