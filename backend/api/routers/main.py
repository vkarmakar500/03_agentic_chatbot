from fastapi import FastAPI, WebSocket, Depends, HTTPException

app = FastAPI(title="Enterprise AI Chatbot API")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.websocket("/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    # TODO: Validate Supabase Token from init payload
    # TODO: Connect to LangGraph Orchestrator
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Echo from Orchestrator: {data}")
    except Exception as e:
        print(f"WebSocket Error: {e}")
        await websocket.close()
