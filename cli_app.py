
import sys
import os
import uuid
from langgraph.types import Command

from langchain_core.messages import HumanMessage

# Add current directory to sys.path
sys.path.append(os.getcwd())

from parent_orchestrator.graph import parent_graph

def run_interactive_cli():
    print("="*50)
    print("Multi-Agent System CLI")
    print("Type 'exit' or 'quit' to stop.")
    print("="*50)
    
    # Generate a unique thread ID for this session
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    while True:
        try:
            user_input = input("\nUser: ").strip()
            if user_input.lower() in ["exit", "quit"]:
                print("Exiting...")
                break
            
            if not user_input:
                continue
                
            print(f"LOG: [System] Processing request with thread_id={thread_id}...")
            
            # Use HumanMessage to ensure history is updated correctly
            events = parent_graph.stream({"messages": [HumanMessage(content=user_input)]}, config=config)
            
            handle_events(events, config)
            
        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception as e:
            print(f"Error: {e}")

def handle_events(events, config):
    """
    Iterates through events. If the graph stops, checks for interrupts and prompts user.
    """
    for event in events:
        # We can print intermediate events if desired
        pass
    
    # Check state after stream finishes
    snapshot = parent_graph.get_state(config)
    
    if snapshot.tasks:
        # Check for interrupts
        # If there are interrupts, we need to handle them.
        # Check if we are paused? snapshot.next might show the next step.
        # In a generic ToolNode setup, if we hit an interrupt (e.g. from a tool or node),
        # we can check snapshot.tasks[0].interrupts
        
        # Check if there is an interrupt info available
        # Note: Depending on LangGraph version, usage varies. 
        # But generally if next is present and we returned from stream(), we might be paused.
        
        if snapshot.next:
             # We are paused.
             print("\n>>> HITL INTERRUPT: The system requires your input.")
             
             # Prompt for approval/input
             approval = input("(Approve? yes/no/input): ").strip().lower()
             
             print(f"LOG: [System] Resuming with '{approval}'...")
             
             # Resume using Command
             try:
                resume_payload = Command(resume=approval)
                resume_events = parent_graph.stream(resume_payload, config=config)
                handle_events(resume_events, config)
             except Exception as e:
                 print(f"LOG: [System] Error handling resume: {e}")
    else:
        # Graph finished
        pass

if __name__ == "__main__":
    run_interactive_cli()
