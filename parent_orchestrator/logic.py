from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from typing import Annotated, Literal
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Gemini 
# Testing gemini-3-flash-preview as requested by user (corrected from gemini-3-flash)
llm = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0)

@tool
def call_finance_subgraph(request: str):
    """
    Route the request to the Finance Department. 
    Use this tool for requests related to budget, expenses, reimbursements, or financial planning.
    """
    return "finance"

@tool
def call_hr_subgraph(request: str):
    """
    Route the request to the HR Department.
    Use this tool for requests related to hiring, onboarding, employee benefits, or workplace issues.
    """
    return "hr"

@tool
def call_it_subgraph(request: str):
    """
    Route the request to the IT Department.
    Use this tool for requests related to software, hardware, network, passwords, or technical support.
    """
    return "it"

tools = [call_finance_subgraph, call_hr_subgraph, call_it_subgraph]
llm_with_tools = llm.bind_tools(tools)

def route_request(request: str):
    print(f"LOG: [Parent] Routing request: {request}")
    try:
        result = llm_with_tools.invoke(request)
        if result.tool_calls:
            # Return the name of the first tool called
            # Map tool name to subgraph key
            tool_name = result.tool_calls[0]['name']
            print(f"LOG: [Parent] Gemini selected tool: {tool_name}")
            if tool_name == "call_finance_subgraph":
                return "finance"
            elif tool_name == "call_hr_subgraph":
                return "hr"
            elif tool_name == "call_it_subgraph":
                return "it"
        else:
             print("LOG: [Parent] No tool selected by Gemini, defaulting or handling error.")
             return "unknown"
    except Exception as e:
        print(f"LOG: [Parent] Error during routing: {e}")
        return "error"
