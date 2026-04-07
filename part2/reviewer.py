"""
Reviewer Agent
- Reads from: drafts
- Sends to:   final
- Role: Reviews the draft answer, checks quality, and approves it
"""

import asyncio
import json
import os
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

MIN_WORDS = 10  # Minimum word count to approve


def review(question: str, answer: str) -> dict:
    """Review the draft answer and return an approval decision."""
    word_count = len(answer.split())
    has_content = len(answer.strip()) > 0
    long_enough = word_count >= MIN_WORDS
    addresses_question = any(
        kw.lower() in answer.lower()
        for kw in question.split()
        if len(kw) > 4  # skip short stop words
    )

    approved = has_content and long_enough and addresses_question

    if approved:
        feedback = (
            f"Answer is clear and complete. "
            f"Word count: {word_count}. Addresses the question. Approved."
        )
    else:
        issues = []
        if not has_content:
            issues.append("answer is empty")
        if not long_enough:
            issues.append(f"answer is too short ({word_count} words, need {MIN_WORDS}+)")
        if not addresses_question:
            issues.append("answer does not seem to address the question")
        feedback = "Rejected: " + "; ".join(issues) + "."

    return {
        "status": "approved" if approved else "rejected",
        "question": question,
        "answer": answer,
        "feedback": feedback,
        "word_count": word_count
    }


async def main():
    consumer = AIOKafkaConsumer(
        "drafts",
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id="reviewer-group",
        auto_offset_reset="earliest",
        enable_auto_commit=True
    )
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP)

    await consumer.start()
    await producer.start()

    print("[REVIEWER] Ready — listening on 'drafts' topic")

    try:
        async for msg in consumer:
            data = json.loads(msg.value.decode())
            question = data.get("question", "")
            answer = data.get("answer", "")

            print(f"\n[REVIEWER] Received from 'drafts': {json.dumps(data, indent=2)}")
            print(f"[REVIEWER] Reviewing answer for question: '{question}'")

            result = review(question, answer)

            print(f"[REVIEWER] Decision: {result['status'].upper()}")
            print(f"[REVIEWER] Feedback: {result['feedback']}")
            print("[REVIEWER] Sending result to 'final' topic...")

            await producer.send_and_wait("final", json.dumps(result).encode())

            print("[REVIEWER] Result sent to 'final' topic successfully")
            print(f"[REVIEWER] Final message: {json.dumps(result, indent=2)}")

    finally:
        await consumer.stop()
        await producer.stop()


if __name__ == "__main__":
    asyncio.run(main())
