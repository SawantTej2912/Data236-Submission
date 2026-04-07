from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.kafka_rpc import KafkaRPC

rpc = KafkaRPC()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await rpc.start()
    yield
    await rpc.stop()


app = FastAPI(title="User Management Service", lifespan=lifespan)


@app.get("/")
async def home():
    return {"message": "User Management Service running"}


@app.post("/users")
async def handle_user_operation(payload: dict):
    response = await rpc.make_request(payload)
    return response
