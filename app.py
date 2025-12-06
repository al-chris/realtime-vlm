import asyncio
import base64
import json
from typing import Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

import model
import logging

# Reduce noisy stacktraces from the underlying `websockets` library when clients
# disconnect or time out. Keep normal logging for other modules.
logging.getLogger("websockets").setLevel(logging.WARNING)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def index():
    return FileResponse("static/index.html")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    # Single-slot buffer holding the latest frame; producer overwrites, consumer processes latest.
    latest_payload = {"image": None, "mode": "summarize"}
    payload_lock = asyncio.Lock()
    frame_event = asyncio.Event()
    stop_event = asyncio.Event()

    async def processor():
        # Consumer: processes the latest available frame; skips when none.
        while True:
            await frame_event.wait()
            frame_event.clear()

            if stop_event.is_set():
                break

            async with payload_lock:
                img_b64 = latest_payload.get("image")
                mode = latest_payload.get("mode", "summarize")
                # clear slot -- consumer took it
                latest_payload["image"] = None

            if not img_b64:
                continue

            # Strip data URL prefix if present
            try:
                if img_b64.startswith("data:"):
                    img_b64 = img_b64.split(",", 1)[1]
            except Exception:
                pass

            try:
                description = await asyncio.to_thread(model.image_summarize, img_b64, mode)
                try:
                    await websocket.send_json({"description": description})
                except Exception:
                    break
            except Exception as e:
                try:
                    await websocket.send_json({"error": str(e)})
                except Exception:
                    break

    proc_task = asyncio.create_task(processor())

    try:
        while True:
            try:
                data = await websocket.receive_text()
            except WebSocketDisconnect:
                break

            try:
                msg = json.loads(data)
                img_b64: Optional[str] = msg.get("image")
                mode: str = msg.get("mode", "summarize")
                if not img_b64:
                    try:
                        await websocket.send_json({"error": "no image provided"})
                    except Exception:
                        break
                    continue

                # Producer: store latest frame (overwrite older ones) and notify processor
                async with payload_lock:
                    latest_payload["image"] = img_b64
                    latest_payload["mode"] = mode
                frame_event.set()

            except WebSocketDisconnect:
                break
            except Exception as e:
                try:
                    await websocket.send_json({"error": str(e)})
                except Exception:
                    break
    finally:
        stop_event.set()
        frame_event.set()

        # wait for processor to finish cleanly, otherwise cancel
        try:
            await proc_task
        except Exception:
            proc_task.cancel()
            try:
                await proc_task
            except Exception:
                pass

        try:
            await websocket.close()
        except Exception:
            pass
