"""
Question Sender (Terminal 4)
Sends one question into the 'inbox' topic to kick off the agent pipeline.
"""

import asyncio
import json
import os
from aiokafka import AIOKafkaProducer

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

QUESTION = "What are the benefits of using Kafka for distributed systems?"


async def main():
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP)
    await producer.start()

    message = {"question": QUESTION}

    print(f"[SENDER] Sending question to 'inbox' topic...")
    print(f"[SENDER] Question: '{QUESTION}'")
    print(f"[SENDER] Message: {json.dumps(message, indent=2)}")

    await producer.send_and_wait("inbox", json.dumps(message).encode())

    print("[SENDER] Question sent to 'inbox' successfully!")
    print("[SENDER] Watch your Planner, Writer, and Reviewer terminals for the pipeline to run.")

    await producer.stop()


if __name__ == "__main__":
    asyncio.run(main())
