from fastapi import FastAPI, WebSocket
from pydantic import BaseModel
import redis, json, os
import threading, time
import boto3

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
r = redis.Redis.from_url(REDIS_URL, decode_responses=True)
app = FastAPI(title="Realtime Messaging POC")

class Message(BaseModel):
    channel: str = "broadcast"
    body: str

@app.on_event("startup")
def start_pubsub_listener():
    def worker():
        pubsub = r.pubsub()
        pubsub.subscribe("broadcast")
        for msg in pubsub.listen():
            # Just keep the subscription alive
            pass
    threading.Thread(target=worker, daemon=True).start()

@app.websocket("/ws")
async def ws(ws: WebSocket):
    await ws.accept()
    pubsub = r.pubsub()
    pubsub.subscribe("broadcast")
    try:
        while True:
            # recv from client
            data = await ws.receive_text()
            r.publish("broadcast", data)
            # also send back messages from Redis
            msg = pubsub.get_message(ignore_subscribe_messages=True, timeout=0.1)
            if msg and msg["type"] == "message":
                await ws.send_text(msg["data"])
            time.sleep(0.05)
    except Exception:
        await ws.close()

@app.post("/notify")
def notify(m: Message):
    r.publish(m.channel, m.body)
    # Optional AWS producers
    if os.getenv("ENABLE_AWS") == "1":
        sqs = boto3.client("sqs")
        sns = boto3.client("sns")
        if q := os.getenv("SQS_URL"):
            sqs.send_message(QueueUrl=q, MessageBody=m.body)
        if t := os.getenv("SNS_ARN"):
            sns.publish(TopicArn=t, Message=m.body)
    return {"ok": True}
