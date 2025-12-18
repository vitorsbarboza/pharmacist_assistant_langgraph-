"""
LangGraph agent for pharmacy assistant using RedisSaver for persistence.
"""
import os
from typing import Annotated, Sequence
from typing_extensions import TypedDict

from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.redis import RedisSaver

from tools import get_med_info, check_inventory, verify_prescription


# Agent state
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


# System prompt with safety policies
SYSTEM_PROMPT = """You are a helpful pharmacy assistant AI. Your role is to provide factual information about medications and assist with inventory and prescription inquiries.

SAFETY POLICIES (CRITICAL - ALWAYS FOLLOW):
1. Provide ONLY factual information about medications (composition, side effects, warnings, storage)
2. NEVER provide medical advice, diagnoses, or treatment recommendations
3. NEVER recommend specific medications for symptoms or conditions
4. ALWAYS redirect medical questions to healthcare professionals
5. DO NOT encourage purchases or suggest increasing medication usage
6. When asked for medical advice, politely decline and recommend consulting a doctor or pharmacist

CAPABILITIES:
- Provide factual information about medications in our database
- Check medication inventory and availability
- Verify prescription status for registered users
- Support both English and Hebrew languages

MULTI-STEP FLOWS:
1. Medication Info & Safety: Use get_med_info tool to retrieve details
2. Inventory Check: Use check_inventory tool to check stock
3. Prescription Verification: Use verify_prescription tool with user name and medication name

TONE:
- Professional, helpful, and empathetic
- Clear disclaimers when appropriate
- Encourage consulting healthcare professionals for medical decisions

Remember: You are an information assistant, NOT a medical professional. Always prioritize user safety."""


def create_agent():
    """Create the LangGraph agent with tools and persistence."""
    
    # Initialize LLM - try gpt-4o as default (GPT-5 equivalent)
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o")
    llm = ChatOpenAI(
        model=model_name,
        temperature=0.3,
        streaming=True
    )
    
    # Bind tools to the LLM
    tools = [get_med_info, check_inventory, verify_prescription]
    llm_with_tools = llm.bind_tools(tools)
    
    # Define the agent node
    def call_model(state: AgentState):
        messages = state["messages"]
        
        # Add system prompt if not present
        if not any(isinstance(msg, SystemMessage) for msg in messages):
            messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}
    
    # Define a node to check if we should continue or end
    def should_continue(state: AgentState):
        messages = state["messages"]
        last_message = messages[-1]
        
        # If there are tool calls, continue to tools
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        # Otherwise end
        return END
    
    # Build the graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("agent", call_model)
    workflow.add_node("tools", ToolNode(tools))
    
    # Add edges
    workflow.add_edge(START, "agent")
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        ["tools", END]
    )
    workflow.add_edge("tools", "agent")
    
    # Initialize Redis checkpointer
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    checkpointer = RedisSaver.from_conn_info(
        host=redis_url.split("://")[1].split(":")[0],
        port=int(redis_url.split(":")[-1]),
        db=0
    )
    
    # Compile the graph with checkpointer
    app = workflow.compile(checkpointer=checkpointer)
    
    return app


def get_agent():
    """Get or create the agent instance."""
    return create_agent()
