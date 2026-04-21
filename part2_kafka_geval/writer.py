from kafka import KafkaConsumer, KafkaProducer

from llm_utils import ollama_chat
from shared import BOOTSTRAP_SERVERS, TOPIC_DRAFTS, TOPIC_TASKS, dumps, loads, make_payload


SYSTEM_PROMPT = (
    "You are a writer agent. Use the provided plan to produce a helpful, clear answer. "
    "Keep it structured and practical."
)


def main() -> None:
    consumer = KafkaConsumer(
        TOPIC_TASKS,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        auto_offset_reset="latest",
        group_id="writer-group",
        enable_auto_commit=True,
    )
    producer = KafkaProducer(bootstrap_servers=BOOTSTRAP_SERVERS)

    print("Writer listening on topic:", TOPIC_TASKS)
    for msg in consumer:
        payload = loads(msg.value)
        question = payload["question"]
        correlation_id = payload["correlation_id"]
        plan = payload["content"]

        draft = ollama_chat(
            SYSTEM_PROMPT,
            f"Question:\n{question}\n\nPlanner Plan:\n{plan}\n\nWrite a complete draft answer.",
        )
        out = make_payload(
            role="writer",
            correlation_id=correlation_id,
            question=question,
            content=draft,
            planner_plan=plan,
        )
        producer.send(TOPIC_DRAFTS, dumps(out))
        producer.flush()
        print(f"[writer] sent draft for {correlation_id}")


if __name__ == "__main__":
    main()
