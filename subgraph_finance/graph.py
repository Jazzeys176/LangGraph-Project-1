from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import interrupt
import sqlite3
import os

# Define the state for the Finance sub-graph
class FinanceState(TypedDict):
    request: str
    status: str
    approval: str

# Define nodes
def process_finance_request(state: FinanceState):
    print(f"LOG: [Finance] Processing request: {state['request']}")
    # Simulate some processing
    return {"status": "pending_approval"}

def human_approval(state: FinanceState):
    print("LOG: [Finance] Requesting human approval...")
    # Trigger HITL interrupt
    # The value returned by interrupt will be provided when the graph is resumed
    approval_result = interrupt("Approve finance request?")
    
    print(f"LOG: [Finance] Human approval received: {approval_result}")
    return {"approval": approval_result, "status": "approved" if approval_result == "yes" else "rejected"}

def finalize_finance(state: FinanceState):
    print(f"LOG: [Finance] Finalizing request. Status: {state['status']}")
    return {}

# Build the graph
builder = StateGraph(FinanceState)

builder.add_node("process_request", process_finance_request)
builder.add_node("human_approval", human_approval)
builder.add_node("finalize", finalize_finance)

builder.add_edge(START, "process_request")
builder.add_edge("process_request", "human_approval")
builder.add_edge("human_approval", "finalize")
builder.add_edge("finalize", END)

# Persistence
# Ensure the data directory exists relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")
DB_PATH = os.path.join(DATA_DIR, "checkpoints.sqlite")

os.makedirs(DATA_DIR, exist_ok=True)
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
memory = SqliteSaver(conn)

# Compile the graph
finance_graph = builder.compile(checkpointer=memory)
