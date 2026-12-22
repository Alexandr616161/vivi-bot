import os

import httpx
from fastapi import FastAPI, HTTPException, Request, Response

app = FastAPI()

VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "")
WA_TOKEN = os.getenv("WA_TOKEN", "")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID", "")

GRAPH_URL = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"


@app.get("/")
async def root():
    return {"status": "server is running"}


@app.get("/webhook")
async def verify_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN and VERIFY_TOKEN:
        return Response(content=challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification failed")


@app.post("/webhook")
async def receive_message(request: Request):
    data = await request.json()
    print("INCOMING:", data)

    try:
        value = data["entry"][0]["changes"][0]["value"]
        messages = value.get("messages")
        if messages:
            msg = messages[0]
            sender = msg["from"]
            await send_text(sender, "Привет!")
    except Exception as e:
        print("ERROR:", e)

    return {"status": "ok"}


async def send_text(to: str, text: str):
    headers = {
        "Authorization": f"Bearer {WA_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(GRAPH_URL, headers=headers, json=payload)
        print("SEND:", r.status_code, r.text)
       @app.get("/test")
async def test_send():
    headers = {
        "Authorization": f"Bearer {WA_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": "77059990108",
        "type": "template",
        "template": {"name": "hello_world", "language": {"code": "en_US"}},
    }
    async with httpx.AsyncClient() as client:
        r = await client.post(GRAPH_URL, headers=headers, json=payload)
    return {"status": r.status_code, "response": r.json()} 
