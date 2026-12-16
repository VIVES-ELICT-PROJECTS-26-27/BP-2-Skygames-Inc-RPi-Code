"""Verbindt met de webapp, ontvangt JPEG-frames, stuurt detecties terug.
pip install websockets opencv-python numpy
Gebruik: WEBAPP=wss://<jouw-webapp>.azurewebsites.net INGEST_TOKEN=... python model_client.py
"""
import asyncio, json, os
import cv2, numpy as np, websockets

URL = f"{os.environ.get('WEBAPP', 'ws://localhost:8080')}/model?token={os.environ.get('INGEST_TOKEN', 'dev-token')}"

def detecteer(frame):
    """Vervang dit door jouw model. Geef boxes terug als [x, y, w, h] genormaliseerd (0..1)."""
    return [{"label": "demo", "score": 0.99, "box": [0.4, 0.4, 0.2, 0.2]}]

async def main():
    async for ws in websockets.connect(URL, max_size=5_000_000):   # herverbindt automatisch
        try:
            print("Verbonden met", URL.split("?")[0])
            async for msg in ws:
                if isinstance(msg, str):
                    continue
                frame = cv2.imdecode(np.frombuffer(msg, np.uint8), cv2.IMREAD_COLOR)
                if frame is None:
                    continue
                await ws.send(json.dumps({"detecties": detecteer(frame)}))
        except websockets.ConnectionClosed:
            continue

asyncio.run(main())
