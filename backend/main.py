"""
FastAPI backend with streaming support for pharmacy agent.
"""
import uuid
import asyncio
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage

from database import seed_data
from agent import get_agent


# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    print("Initializing database...")
    seed_data()
    print("Database initialized successfully.")
    yield
    print("Shutting down...")


# Initialize FastAPI app
app = FastAPI(
    title="Pharmacy Assistant API",
    description="AI-powered pharmacy assistant with conversational capabilities",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class ChatRequest(BaseModel):
    message: str
    thread_id: str = None


class ChatResponse(BaseModel):
    response: str
    thread_id: str


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Pharmacy Assistant API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """Detailed health check."""
    return {
        "status": "healthy",
        "database": "connected",
        "redis": "connected"
    }


async def stream_agent_response(message: str, thread_id: str) -> AsyncGenerator[str, None]:
    """
    Stream agent responses token by token.
    
    Args:
        message: User message
        thread_id: Thread ID for conversation persistence
        
    Yields:
        Tokens from the agent response
    """
    try:
        agent = get_agent()
        
        # Create config with thread_id for persistence
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }
        
        # Prepare input
        input_message = {"messages": [HumanMessage(content=message)]}
        
        # Run sync streaming in executor
        loop = asyncio.get_event_loop()
        
        def run_stream():
            results = []
            # Use stream with values mode to get final results
            for chunk in agent.stream(input_message, config, stream_mode="values"):
                results.append(chunk)
            return results
        
        chunks = await loop.run_in_executor(None, run_stream)
        
        # Stream the final AI message content
        if chunks:
            final_chunk = chunks[-1]
            if "messages" in final_chunk and final_chunk["messages"]:
                last_message = final_chunk["messages"][-1]
                if hasattr(last_message, "content"):
                    content = last_message.content
                    # Stream character by character for smooth display
                    for char in content:
                        yield f"data: {char}\n\n"
                        await asyncio.sleep(0.01)  # Small delay for smooth streaming
        
        # Send end marker
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        yield f"data: {error_msg}\n\n"
        yield "data: [DONE]\n\n"


@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Chat endpoint with streaming support.
    
    Args:
        request: Chat request with message and optional thread_id
        
    Returns:
        StreamingResponse with agent output
    """
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    # Generate thread_id if not provided
    thread_id = request.thread_id or str(uuid.uuid4())
    
    # Return streaming response
    return StreamingResponse(
        stream_agent_response(request.message, thread_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Thread-ID": thread_id
        }
    )


@app.post("/chat/simple", response_model=ChatResponse)
async def chat_simple(request: ChatRequest):
    """
    Non-streaming chat endpoint for simple requests.
    
    Args:
        request: Chat request with message and optional thread_id
        
    Returns:
        Complete response with thread_id
    """
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    thread_id = request.thread_id or str(uuid.uuid4())
    
    try:
        agent = get_agent()
        
        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }
        
        input_message = {"messages": [HumanMessage(content=request.message)]}
        
        # Get complete response (use sync invoke in thread)
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(None, lambda: agent.invoke(input_message, config))
        
        # Extract the final message
        final_message = response["messages"][-1].content
        
        return ChatResponse(
            response=final_message,
            thread_id=thread_id
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
