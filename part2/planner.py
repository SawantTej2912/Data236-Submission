"""
Planner Agent
- Reads from: inbox
- Sends to:   tasks
- Role: Breaks the incoming question into a TODO plan
"""

import asyncio
import json
import os
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")


def make_plan(question: str) -> list:
    """Generate a structured TODO plan for the given question."""
    return [
        f"1. Understand the core question: '{question}'",
        "2. Identify the key concepts involved",
        "3. Research relevant background and context",
        "4. Outline the main points to address",
        "5. Draft a clear and concise answer",
        "6. Review for accuracy and completeness"
    ]


async def main():
    consumer = AIOKafkaConsumer(
        "inbox",
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id="planner-group",
        auto_offset_reset="earliest",
        enable_auto_commit=True
    )
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP)

    await consumer.start()
    await producer.start()

    print("[PLANNER] Ready — listening on 'inbox' topic")

    try:
        async for msg in consumer:
            data = json.loads(msg.value.decode())
            question = data.get("question", "")

            print(f"\n[PLANNER] Received from 'inbox': {json.dumps(data, indent=2)}")
            print(f"[PLANNER] Building TODO plan for: '{question}'")

            plan = make_plan(question)

            output = {
                "question": question,
                "plan": plan
            }

            print(f"[PLANNER] Plan created:\n" + "\n".join(plan))
            print("[PLANNER] Sending plan to 'tasks' topic...")

            await producer.send_and_wait("tasks", json.dumps(output).encode())

            print("[PLANNER] Plan sent to 'tasks' successfully")

    finally:
        await consumer.stop()
        await producer.stop()


if __name__ == "__main__":
    asyncio.run(main())
