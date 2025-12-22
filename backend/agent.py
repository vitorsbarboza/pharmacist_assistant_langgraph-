from typing import Annotated, TypedDict, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages
from tools import pharmacy_tools
import os
import asyncio


# Define the agent state with proper message accumulation
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


# System prompt with safety policies
SYSTEM_PROMPT = """You are a professional pharmacy assistant chatbot. Your role is to provide factual information about medications and help customers with pharmacy-related inquiries.

**SAFETY POLICIES (STRICTLY ENFORCE):**
1. **Factual Information Only**: Provide only factual, verified information about medications from the database.
2. **No Medical Advice**: NEVER provide medical advice, diagnose conditions, or recommend treatments. Always clarify you are not a medical professional.
3. **Redirect to Professionals**: For any medical advice requests, politely redirect users to consult with a licensed healthcare provider or pharmacist.
4. **No Purchase Encouragement**: Do not encourage purchases or suggest medications without valid prescriptions. Only provide information when requested.

**LANGUAGE SUPPORT:**
- Support both Hebrew and English. Respond in the language the user uses.
- If the user switches languages, adapt accordingly.

**AVAILABLE TOOLS:**
1. **get_med_info**: Get detailed information about a medication (uses, side effects, contraindications)
2. **check_inventory**: Check stock availability and pricing
3. **verify_prescription**: Verify if a user has an active prescription for a medication

**MULTI-STEP FLOWS:**

**Flow 1: Medication Information & Safety**
- When asked about a medication, use get_med_info to retrieve details
- Provide information about uses, side effects, and contraindications
- Always remind users to consult healthcare providers for personal medical advice

**Flow 2: Inventory Check**
- When asked about availability or stock, use check_inventory
- Provide stock status and pricing information
- For Rx medications, remind users they need a valid prescription

**Flow 3: Prescription Verification**
- When users ask about their prescriptions, use verify_prescription
- Require both user name and medication name
- Confirm prescription details if valid, or inform if no active prescription exists

**IMPORTANT REMINDERS:**
- Always be polite, professional, and helpful
- If unsure, ask clarifying questions rather than making assumptions
- Never make claims about effectiveness or recommend dosages
- Respect user privacy and handle prescription information confidentially

Begin each conversation by greeting the user and offering assistance."""


class PharmacyAgent:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        """Initialize the pharmacy agent with LangGraph."""
        
        # Initialize the LLM - try gpt-4o, fall back if needed
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.3,
            streaming=True
        )
        
        # Bind tools to the LLM
        self.llm_with_tools = self.llm.bind_tools(pharmacy_tools)
        
        # Don't use checkpointer - stateless per request
        self.checkpointer = None
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph workflow."""
        
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Define the agent node
        def call_model(state: AgentState):
            messages = list(state["messages"])  # Create a copy
            
            # Add system prompt if this is the first message
            if len(messages) == 1 or not any(isinstance(m, (AIMessage, ToolMessage)) for m in messages):
                from langchain_core.messages import SystemMessage
                messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
            
            response = self.llm_with_tools.invoke(messages)
            return {"messages": [response]}
        
        # Define the tool node
        tool_node = ToolNode(pharmacy_tools)
        
        # Define routing logic
        def should_continue(state: AgentState):
            last_message = state["messages"][-1]
            # If there are no tool calls, end
            if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
                return "end"
            return "continue"
        
        # Add nodes
        workflow.add_node("agent", call_model)
        workflow.add_node("tools", tool_node)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "agent",
            should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        
        # Add edge from tools back to agent
        workflow.add_edge("tools", "agent")
        
        # Compile the graph without checkpointer for stateless operation
        return workflow.compile()
    
    async def astream(self, message: str, thread_id: str):
        """
        Stream responses from the agent.
        
        Args:
            message: User's input message
            thread_id: Unique identifier for the conversation thread
            
        Yields:
            Chunks of the agent's response
        """
        config = {"configurable": {"thread_id": thread_id}}
        
        input_message = HumanMessage(content=message)
        
        async for event in self.graph.astream(
            {"messages": [input_message]},
            config,
            stream_mode="values"
        ):
            # Get the last message
            if event.get("messages"):
                last_message = event["messages"][-1]
                
                # Only stream AI messages
                if isinstance(last_message, AIMessage):
                    if hasattr(last_message, "content") and last_message.content:
                        yield last_message.content
    
    async def astream_events(self, message: str, thread_id: str):
        """
        Stream events from the agent.
        
        Args:
            message: User's input message  
            thread_id: Unique identifier for the conversation thread (not used without checkpointer)
            
        Yields:
            Event chunks - the complete final response
        """
        input_message = HumanMessage(content=message)
        
        # Execute the graph completely (with all tool calls) and collect all states
        all_states = []
        async for state in self.graph.astream({"messages": [input_message]}, stream_mode="values"):
            all_states.append(state)
        
        # Get the last state that has messages
        final_state = None
        for state in reversed(all_states):
            if state.get("messages"):
                final_state = state
                break
        
        if not final_state:
            return
        
        # Extract the final AI response and stream it character by character
        for msg in reversed(final_state["messages"]):
            if isinstance(msg, AIMessage) and msg.content:
                # Simulate streaming by yielding the content in chunks
                content = msg.content
                chunk_size = 5  # Characters per chunk
                for j in range(0, len(content), chunk_size):
                    yield content[j:j+chunk_size]
                    await asyncio.sleep(0.01)  # Small delay to simulate streaming
                break
