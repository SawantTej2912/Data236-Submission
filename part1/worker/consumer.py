import asyncio
import json
import os
import re
import uuid
from aiokafka import AIOKafkaConsumer, AIOKafkaProducer

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
REQUEST_TOPIC = "user_requests"

users = {}

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_create(data):
    if not data.get("name"):
        return "name is required"
    email = data.get("email", "")
    if not email:
        return "email is required"
    if not EMAIL_RE.match(email):
        return "invalid email format"
    age = data.get("age")
    if age is None:
        return "age is required"
    if not isinstance(age, (int, float)) or age <= 0:
        return "age must be greater than 0"
    return None


def process_request(req):
    operation = req.get("operation")

    if operation == "CREATE_USER":
        error = validate_create(req)
        if error:
            return {"success": False, "message": error}

        user_id = str(uuid.uuid4())
        users[user_id] = {
            "userId": user_id,
            "name": req["name"],
            "email": req["email"],
            "age": req["age"]
        }

        print(f"[WORKER] User stored in memory: {users[user_id]}")
        return {"success": True, "userId": user_id, "message": "User created"}

    elif operation == "GET_USER":
        user_id = req.get("userId")
        if not user_id or user_id not in users:
            return {"success": False, "message": "User not found"}
        return {"success": True, "user": users[user_id]}

    else:
        return {"success": False, "message": f"Invalid operation: {operation}"}


async def main():
    consumer = AIOKafkaConsumer(
        REQUEST_TOPIC,
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
        group_id="user-worker-group",
        auto_offset_reset="earliest",
        enable_auto_commit=True
    )

    producer = AIOKafkaProducer(
        bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS
    )

    await consumer.start()
    await producer.start()

    print("Consumer is ready and listening...")
    print(f"Consuming from topic: {REQUEST_TOPIC}")

    try:
        async for msg in consumer:
            payload = json.loads(msg.value.decode())

            correlation_id = payload.get("correlation_id")
            reply_to = payload.get("reply_to")
            data = payload.get("data")

            print("\n[WORKER] Received message from user_requests topic")
            print(f"[WORKER] Topic={msg.topic}, Partition={msg.partition}, Offset={msg.offset}")
            print(f"[WORKER] Full request={json.dumps(payload, indent=2)}")
            print(f"[WORKER] correlation_id={correlation_id}")
            print(f"[WORKER] reply_to={reply_to}")

            result = process_request(data)

            response = {
                "correlation_id": correlation_id,
                "data": result
            }

            print("[WORKER] Sending response to user_responses topic")
            print(f"[WORKER] Response={json.dumps(response, indent=2)}")

            metadata = await producer.send_and_wait(
                reply_to,
                json.dumps(response).encode()
            )
            print(
                f"[WORKER] Sent to topic={metadata.topic}, "
                f"partition={metadata.partition}, offset={metadata.offset}"
            )

    finally:
        await consumer.stop()
        await producer.stop()


if __name__ == "__main__":
    asyncio.run(main())
