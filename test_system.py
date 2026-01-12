
import sys
import os
import time

# Add current directory to sys.path
sys.path.append(os.getcwd())

from parent_orchestrator.graph import parent_graph
from langgraph.types import Command

def run_test():
    print("LOG: [Test] Starting End-to-End Test")
    
    # Test Case 1: IT Request
    user_request = "Can you help me reset my password?"
    print(f"LOG: [Test] Sending request: '{user_request}'")
    
    import uuid
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    # Initial run - should pause at interrupt
    print("LOG: [Test] Invoking graph (expecting interrupt)...")
    try:
        # We need to stream or invoke. For HITL with interrupt, invoke might return the interrupt information 
        # or we might need to handle it differently depending on exact langgraph version.
        # But typically invoke() will raise GraphInterrupt if configured, or return a snapshot if using checkpointer + interrupt.
        # Let's inspect the state after invoke.
        
        # Actually, standard behavior with interrupt() is that the execution stops. 
        # If running locally without a server, we usually iterate over the graph.
        
        for event in parent_graph.stream({"request": user_request}, config=config):
            # print(f"DEBUG: {event}")
            pass
            
        print("LOG: [Test] Graph execution paused (stream finished). Checking state...")
        
        # Check current state
        state_snapshot = parent_graph.get_state(config)
        print(f"LOG: [Test] Current tasks: {state_snapshot.tasks}")
        
        if state_snapshot.next:
            print(f"LOG: [Test] Next step: {state_snapshot.next}")
            # Identify if we are at an interrupt
            # In the new LangGraph, we resume by running the command with the input.
            
            print("LOG: [Test] Resuming with approval 'yes'...")
            # Resume
            # We need to find the interrupt request details if possible, but we know it's a simple input.
            
            # resume the execution
            final_result = None
            for event in parent_graph.stream(Command(resume="yes"), config=config):
                final_result = event
                # print(f"DEBUG: {event}")
            
            print("LOG: [Test] Graph execution resumed and completed.")
            print(f"LOG: [Test] Final Output: {final_result}")
            
    except Exception as e:
        print(f"LOG: [Test] Exception occurred: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_test()
