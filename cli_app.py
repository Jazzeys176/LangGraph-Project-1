
import sys
import os
import uuid
from langgraph.types import Command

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
            
            # Initial run
            # We use a loop to handle potential multiple interrupts or steps, though our graph is simple.
            # In LangGraph, when we hit an interrupt, the stream stops.
            # We need to check the state to see if we are interrupted.
            
            events = parent_graph.stream({"request": user_input}, config=config)
            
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
        # We can print intermediate events if desired, but our nodes print LOG: messages directly.
        pass
    
    # Check state after stream finishes
    snapshot = parent_graph.get_state(config)
    
    if snapshot.tasks:
        # Check for interrupts
        # snapshot.tasks is a tuple of PregelTask
        # If there are interrupts, we need to handle them.
        # Note: In newer LangGraph, checking for interrupts usually implies looking at snapshot.next or similar.
        # But if we stream() and it returns, and next is not empty, it might be paused.
        
        if snapshot.next:
            # We are likely paused at an interrupt
             # For this simple graph, we know the interrupt is for approval.
             # We should theoretically inspect the interrupt details.
             # Let's assume ANY pause is an approval request for this demo.
             
             print("\n>>> HITL INTERRUPT: The system requires your input.")
             
             # In a robust app, we'd read the interrupt value.
             # For now, we just prompt.
             approval = input("(Approve? yes/no): ").strip().lower()
             
             print(f"LOG: [System] Resuming with '{approval}'...")
             
             # Resume
             resume_events = parent_graph.stream(Command(resume=approval), config=config)
             handle_events(resume_events, config)
    else:
        # Graph finished
        pass

if __name__ == "__main__":
    run_interactive_cli()
