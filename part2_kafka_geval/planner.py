from kafka import KafkaConsumer, KafkaProducer

from llm_utils import ollama_chat
from shared import BOOTSTRAP_SERVERS, TOPIC_INBOX, TOPIC_TASKS, dumps, loads, make_payload


SYSTEM_PROMPT = (
    "You are a planning agent. Create a concise, structured plan with 4-6 bullet points "
    "to answer the user's question."
)


def main() -> None:
    consumer = KafkaConsumer(
        TOPIC_INBOX,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        auto_offset_reset="latest",
        group_id="planner-group",
        enable_auto_commit=True,
    )
    producer = KafkaProducer(bootstrap_servers=BOOTSTRAP_SERVERS)

    print("Planner listening on topic:", TOPIC_INBOX)
    for msg in consumer:
        payload = loads(msg.value)
        question = payload["question"]
        correlation_id = payload["correlation_id"]

        plan = ollama_chat(SYSTEM_PROMPT, f"Question:\n{question}")
        out = make_payload(
            role="planner",
            correlation_id=correlation_id,
            question=question,
            content=plan,
        )
        producer.send(TOPIC_TASKS, dumps(out))
        producer.flush()
        print(f"[planner] sent plan for {correlation_id}")


if __name__ == "__main__":
    main()
