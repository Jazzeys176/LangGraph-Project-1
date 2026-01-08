from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
import sys
import os

# Add parent directory to sys.path to import subgraphs
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from subgraph_finance.graph import finance_graph, FinanceState
from subgraph_hr.graph import hr_graph, HRState
from subgraph_it.graph import it_graph, ITState
from parent_orchestrator.logic import route_request
import sqlite3

class ParentState(TypedDict):
    request: str
    subgraph_output: dict

def router_node(state: ParentState):
    request = state['request']
    destination = route_request(request)
    return {"subgraph_output": {"destination": destination}}

def call_finance_node(state: ParentState):
    print("LOG: [Parent] Routing to Finance Sub-Graph")
    # In a real scenario, we might invoke the subgraph here. 
    # For LangGraph, we can just compile the subgraph and invoke it.
    result = finance_graph.invoke({"request": state['request']})
    return {"subgraph_output": result}

def call_hr_node(state: ParentState):
    print("LOG: [Parent] Routing to HR Sub-Graph")
    result = hr_graph.invoke({"request": state['request']})
    return {"subgraph_output": result}

def call_it_node(state: ParentState):
    print("LOG: [Parent] Routing to IT Sub-Graph")
    result = it_graph.invoke({"request": state['request']})
    return {"subgraph_output": result}

def handle_unknown_node(state: ParentState):
    print("LOG: [Parent] Unknown destination.")
    return {"subgraph_output": {"error": "Unknown destination"}}

# Build Parent Graph
builder = StateGraph(ParentState)

builder.add_node("router", router_node)
builder.add_node("finance", call_finance_node)
builder.add_node("hr", call_hr_node)
builder.add_node("it", call_it_node)
builder.add_node("unknown", handle_unknown_node)

builder.add_edge(START, "router")

def route_condition(state: ParentState):
    dest = state['subgraph_output'].get('destination')
    if dest == "finance":
        return "finance"
    elif dest == "hr":
        return "hr"
    elif dest == "it":
        return "it"
    else:
        return "unknown"

builder.add_conditional_edges("router", route_condition)
builder.add_edge("finance", END)
builder.add_edge("hr", END)
builder.add_edge("it", END)
builder.add_edge("unknown", END)

# Persistence
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # get the directory of the current file
DATA_DIR = os.path.join(BASE_DIR, "../data") # Defines a path to the data folder
DB_PATH = os.path.join(DATA_DIR, "checkpoints.sqlite") # Defines a full path to SQlite database

os.makedirs(DATA_DIR, exist_ok=True)
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
memory = SqliteSaver(conn)

parent_graph = builder.compile(checkpointer=memory)
