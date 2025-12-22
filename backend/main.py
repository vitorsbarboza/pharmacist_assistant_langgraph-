from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
import os
import uuid
from agent import PharmacyAgent
from database import Database


# Initialize database instance
db = None
agent = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown."""
    global db, agent
    
    # Startup: Initialize database and seed data
    print("Starting up... Initializing database and agent")
    db_path = os.getenv("DATABASE_PATH", "data/pharmacy.db")
    db = Database(db_path)
    db.seed_data()
    
    # Initialize the agent
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    agent = PharmacyAgent(redis_url=redis_url)
    
    print("Application started successfully!")
    
    yield
    
    # Shutdown: Close database connection
    print("Shutting down... Closing database connection")
    if db:
        db.close()


# Create FastAPI app
app = FastAPI(
    title="Pharmacy Assistant API",
    description="Conversational AI pharmacy agent for medication information and prescription verification",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class ChatRequest(BaseModel):
    message: str
    thread_id: str | None = None


class ChatResponse(BaseModel):
    response: str
    thread_id: str


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Pharmacy Assistant API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "database": "connected" if db else "disconnected",
        "agent": "initialized" if agent else "not initialized"
    }


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Chat endpoint with streaming response.
    
    Args:
        request: ChatRequest with message and optional thread_id
        
    Returns:
        StreamingResponse with agent's response
    """
    if not agent:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    # Generate thread_id if not provided
    thread_id = request.thread_id or str(uuid.uuid4())
    
    async def generate_response():
        """Generator for streaming response."""
        try:
            # Send thread_id as first chunk
            yield f'data: {{"thread_id": "{thread_id}"}}\n\n'
            
            # Stream the agent's response
            async for chunk in agent.astream_events(request.message, thread_id):
                if chunk:
                    # Format as Server-Sent Events (SSE)
                    # Escape any special characters in the chunk
                    escaped_chunk = chunk.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
                    yield f'data: {{"content": "{escaped_chunk}"}}\n\n'
            
            # Send completion signal
            yield f'data: {{"done": true}}\n\n'
            
        except Exception as e:
            error_msg = str(e).replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
            yield f'data: {{"error": "{error_msg}"}}\n\n'
    
    return StreamingResponse(
        generate_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"  # Disable buffering for nginx
        }
    )


@app.get("/medications")
async def list_medications():
    """List all available medications."""
    if not db:
        raise HTTPException(status_code=503, detail="Database not initialized")
    
    try:
        result = db.conn.execute("SELECT name, type, stock_quantity FROM medications").fetchall()
        medications = [
            {"name": row[0], "type": row[1], "stock_quantity": row[2]}
            for row in result
        ]
        return {"medications": medications}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
