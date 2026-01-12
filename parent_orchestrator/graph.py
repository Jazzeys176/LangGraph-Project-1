from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
import sys
import os

# Add parent directory to sys.path to import subgraphs
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from parent_orchestrator.logic import llm, tools
import sqlite3

class ParentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    request: str # Keep request if needed for initial input, but messages is primary for ToolNode

def router_node(state: ParentState):
    request = state.get('request')
    messages = state.get('messages', [])
    
    messages_to_send = list(messages)
    messages_to_return = []
    
    # Legacy support: If messages are empty but request exists, construct initial message.
    # Ideally, clients should pass 'messages' with HumanMessage directly.
    if not messages and request:
        from langchain_core.messages import HumanMessage
        initial_msg = HumanMessage(content=request)
        messages_to_send.append(initial_msg)
        messages_to_return.append(initial_msg)
    
    # Bind tools to LLM
    llm_with_tools = llm.bind_tools(tools)
    response = llm_with_tools.invoke(messages_to_send)
    messages_to_return.append(response)
    
    return {"messages": messages_to_return}

# Build Parent Graph
builder = StateGraph(ParentState)

builder.add_node("router", router_node)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "router")
builder.add_conditional_edges("router", tools_condition)
builder.add_edge("tools", "router") # Loop back to router to handle result (or end if done)

# Persistence
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) # get the directory of the current file
DATA_DIR = os.path.join(BASE_DIR, "../data") # Defines a path to the data folder
DB_PATH = os.path.join(DATA_DIR, "checkpoints.sqlite") # Defines a full path to SQlite database

os.makedirs(DATA_DIR, exist_ok=True)
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
memory = SqliteSaver(conn)

parent_graph = builder.compile(checkpointer=memory)
