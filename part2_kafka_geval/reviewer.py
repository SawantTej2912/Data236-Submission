from kafka import KafkaConsumer, KafkaProducer

from llm_utils import ollama_chat
from shared import BOOTSTRAP_SERVERS, TOPIC_DRAFTS, TOPIC_FINAL, dumps, loads, make_payload


SYSTEM_PROMPT = (
    "You are a reviewer agent. Improve the draft for correctness, clarity, completeness, "
    "and concise style. Return only the improved final answer."
)


def main() -> None:
    consumer = KafkaConsumer(
        TOPIC_DRAFTS,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        auto_offset_reset="latest",
        group_id="reviewer-group",
        enable_auto_commit=True,
    )
    producer = KafkaProducer(bootstrap_servers=BOOTSTRAP_SERVERS)

    print("Reviewer listening on topic:", TOPIC_DRAFTS)
    for msg in consumer:
        payload = loads(msg.value)
        question = payload["question"]
        correlation_id = payload["correlation_id"]
        draft = payload["content"]
        plan = payload.get("planner_plan", "")

        final_answer = ollama_chat(
            SYSTEM_PROMPT,
            f"Question:\n{question}\n\nPlanner Plan:\n{plan}\n\nWriter Draft:\n{draft}",
        )
        out = make_payload(
            role="reviewer",
            correlation_id=correlation_id,
            question=question,
            content=final_answer,
            writer_draft=draft,
            planner_plan=plan,
        )
        producer.send(TOPIC_FINAL, dumps(out))
        producer.flush()
        print(f"[reviewer] sent final for {correlation_id}")


if __name__ == "__main__":
    main()
