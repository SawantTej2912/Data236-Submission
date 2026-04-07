"""
Writer Agent
- Reads from: tasks
- Sends to:   drafts
- Role: Uses LangChain + Ollama (llama3) to write a short answer based on the plan
"""

import asyncio
import json
import os
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# LangChain LLM setup — uses local Ollama, no API key needed
llm = ChatOllama(
    model=OLLAMA_MODEL,
    base_url=OLLAMA_BASE_URL,
    temperature=0.7
)

SYSTEM_PROMPT = (
    "You are a Writer Agent. Your job is to write a clear, concise, and accurate "
    "answer to a question. You are given the question and a TODO plan created by "
    "a Planner Agent. Use the plan as your guide. "
    "Keep your answer under 150 words. Be informative and direct."
)


async def write_answer(question: str, plan: list) -> str:
    """Call LangChain/Claude to generate a written answer."""
    plan_text = "\n".join(plan)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=(
            f"Question: {question}\n\n"
            f"Plan to follow:\n{plan_text}\n\n"
            f"Write a short, clear answer to the question:"
        ))
    ]

    print(f"[WRITER] Calling LangChain (Ollama/{OLLAMA_MODEL}) to generate answer...")
    response = await llm.ainvoke(messages)
    return response.content


async def main():
    consumer = AIOKafkaConsumer(
        "tasks",
        bootstrap_servers=KAFKA_BOOTSTRAP,
        group_id="writer-group",
        auto_offset_reset="earliest",
        enable_auto_commit=True
    )
    producer = AIOKafkaProducer(bootstrap_servers=KAFKA_BOOTSTRAP)

    await consumer.start()
    await producer.start()

    print("[WRITER] Ready — listening on 'tasks' topic")

    try:
        async for msg in consumer:
            data = json.loads(msg.value.decode())
            question = data.get("question", "")
            plan = data.get("plan", [])

            print(f"\n[WRITER] Received from 'tasks': {json.dumps(data, indent=2)}")
            print(f"[WRITER] Question: '{question}'")
            print(f"[WRITER] Plan has {len(plan)} steps")

            answer = await write_answer(question, plan)

            print(f"[WRITER] Answer generated:\n{answer}")
            print("[WRITER] Sending draft to 'drafts' topic...")

            output = {
                "question": question,
                "plan": plan,
                "answer": answer
            }

            await producer.send_and_wait("drafts", json.dumps(output).encode())

            print("[WRITER] Draft sent to 'drafts' successfully")

    finally:
        await consumer.stop()
        await producer.stop()


if __name__ == "__main__":
    asyncio.run(main())
