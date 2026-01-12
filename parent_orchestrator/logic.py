from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from typing import Annotated, Literal
import os
from dotenv import load_dotenv
import sys

# Subgraph imports
# We rely on sys.path being set up correctly by the caller (graph.py) or environment
try:
    from subgraph_finance.graph import finance_graph
    from subgraph_hr.graph import hr_graph
    from subgraph_it.graph import it_graph
except ImportError:
    # Construct absolute path for imports if running standalone (fallback)
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    from subgraph_finance.graph import finance_graph
    from subgraph_hr.graph import hr_graph
    from subgraph_it.graph import it_graph

load_dotenv()

# Initialize Gemini 
# Testing gemini-3-flash-preview as requested by user (corrected from gemini-3-flash)
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0)

@tool
def finance_department(request: str) -> dict:
    """
    Route the request to the Finance Department. 
    Use this tool for requests related to budget, expenses, reimbursements, or financial planning.
    
    Args:
        request: The user's original request or specific task for finance.
    """
    print(f"LOG: [Parent] Invoking Finance Subgraph with request: {request}")
    return finance_graph.invoke({"request": request})

@tool
def hr_department(request: str) -> dict:
    """
    Route the request to the HR Department.
    Use this tool for requests related to hiring, onboarding, employee benefits, or workplace issues.

    Args:
        request: The user's original request or specific task for HR.
    """
    print(f"LOG: [Parent] Invoking HR Subgraph with request: {request}")
    return hr_graph.invoke({"request": request})

@tool
def it_department(request: str) -> dict:
    """
    Route the request to the IT Department.
    Use this tool for requests related to software, hardware, network, passwords, or technical support.

    Args:
        request: The user's original request or specific task for IT.
    """
    print(f"LOG: [Parent] Invoking IT Subgraph with request: {request}")
    return it_graph.invoke({"request": request})

tools = [finance_department, hr_department, it_department]
