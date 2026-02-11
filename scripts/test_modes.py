import asyncio
import sys
import os

# Make sure we can import backend
sys.path.append(os.getcwd())

from langchain_core.messages import HumanMessage
from backend.agent_logic import agent

async def test_modes():
    print("Testing stream_mode=['events', 'values']...")
    input_message = HumanMessage(content="What is 2+2?")
    
    try:
        # Try to stream with multiple modes
        async for chunk in agent.astream(
            {"messages": [input_message]},
            stream_mode=["events", "values"]
        ):
            # chunk should be (mode, data)
            print(f"Chunk type: {type(chunk)}")
            if isinstance(chunk, tuple):
                mode, data = chunk
                print(f"Mode: {mode}")
                if mode == "values":
                    # data is the state
                    msgs = data.get("messages", [])
                    print(f"  Value messages count: {len(msgs)}")
                    if msgs:
                        print(f"  Last msg: {msgs[-1]}")
                elif mode == "events":
                    # data is the event
                    event = data
                    print(f"  Event: {event.get('event')} - {event.get('name')}")
            else:
                print(f"Unexpected chunk: {chunk}")
                
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_modes())
