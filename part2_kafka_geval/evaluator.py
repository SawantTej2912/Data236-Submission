import argparse
import json
from typing import Dict, Optional

import requests
from kafka import KafkaConsumer

from shared import BOOTSTRAP_SERVERS, JUDGE_MODEL, OLLAMA_URL, TOPIC_DRAFTS, TOPIC_FINAL, TOPIC_TASKS, loads


def fetch_by_correlation(topic: str, correlation_id: str, timeout_ms: int = 20000) -> Optional[Dict]:
    consumer = KafkaConsumer(
        topic,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        consumer_timeout_ms=timeout_ms,
    )
    found: Optional[Dict] = None
    for msg in consumer:
        data = loads(msg.value)
        if data.get("correlation_id") == correlation_id:
            found = data
    consumer.close()
    return found


def judge_score(prompt: str) -> float:
    schema_prompt = (
        "You are an evaluation judge. Return only JSON in this exact format: "
        '{"score": 0.00}. Score must be a float between 0 and 1.\n\n'
        f"{prompt}"
    )
    payload = {
        "model": JUDGE_MODEL,
        "messages": [{"role": "user", "content": schema_prompt}],
        "stream": False,
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=180)
    response.raise_for_status()
    text = response.json()["message"]["content"].strip()
    try:
        parsed = json.loads(text)
        score = float(parsed["score"])
    except Exception:
        score = 0.5
    return max(0.0, min(1.0, score))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--correlation-id", required=True, help="Correlation id printed by producer.py")
    args = parser.parse_args()

    plan_msg = fetch_by_correlation(TOPIC_TASKS, args.correlation_id)
    draft_msg = fetch_by_correlation(TOPIC_DRAFTS, args.correlation_id)
    final_msg = fetch_by_correlation(TOPIC_FINAL, args.correlation_id)

    if not plan_msg or not draft_msg or not final_msg:
        print("ERROR: Missing one or more stage messages for correlation_id:", args.correlation_id)
        return

    question = final_msg["question"]
    planner_plan = plan_msg["content"]
    writer_draft = draft_msg["content"]
    reviewer_final = final_msg["content"]

    plan_quality_score = judge_score(
        "Metric: Plan Quality.\n"
        "Evaluate whether the planner output is structured, relevant to the question, and actionable.\n\n"
        f"Question:\n{question}\n\nPlanner Plan:\n{planner_plan}"
    )
    writer_helpfulness_score = judge_score(
        "Metric: Helpfulness.\n"
        "Evaluate if the writer answer is accurate, clear, complete, and helpful.\n\n"
        f"Question:\n{question}\n\nWriter Draft:\n{writer_draft}"
    )
    reviewer_helpfulness_score = judge_score(
        "Metric: Helpfulness.\n"
        "Evaluate if the reviewer answer is accurate, clear, complete, and helpful.\n\n"
        f"Question:\n{question}\n\nReviewer Final:\n{reviewer_final}"
    )
    final_vs_draft_score = judge_score(
        "Metric: Final-vs-Draft Improvement.\n"
        "Compare writer draft vs reviewer final. Score high only if final clearly improves "
        "clarity, correctness, and completeness.\n\n"
        f"Question:\n{question}\n\nWriter Draft:\n{writer_draft}\n\nReviewer Final:\n{reviewer_final}"
    )

    result = {
        "correlation_id": args.correlation_id,
        "question": question,
        "scores": {
            "plan_quality": plan_quality_score,
            "writer_helpfulness": writer_helpfulness_score,
            "reviewer_helpfulness": reviewer_helpfulness_score,
            "final_vs_draft_improvement": final_vs_draft_score,
        },
        "artifacts": {
            "planner_plan": planner_plan,
            "writer_draft": writer_draft,
            "reviewer_final": reviewer_final,
        },
    }

    out_file = f"geval_results_{args.correlation_id}.json"
    with open(out_file, "w", encoding="utf-8") as fp:
        json.dump(result, fp, indent=2)

    print("\n=== GEval Scores ===")
    print(f"Plan Quality: {plan_quality_score:.3f}")
    print(f"Writer Helpfulness: {writer_helpfulness_score:.3f}")
    print(f"Reviewer Helpfulness: {reviewer_helpfulness_score:.3f}")
    print(f"Final-vs-Draft Improvement: {final_vs_draft_score:.3f}")
    print("Saved:", out_file)


if __name__ == "__main__":
    main()
