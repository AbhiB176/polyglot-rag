import asyncio
import sys
import os

# Froce UTF-8 stdout
sys.stdout.reconfigure(encoding='utf-8')

# Add project root to python path
sys.path.append(os.getcwd())

from backend.agent_logic import run_agent

async def main():
    query = "How do I make a GET request in Python?"
    print(f"Running query: '{query}'")
    
    try:
        result = await run_agent(query)
        print("\n--- FINAL ANSWER ---")
        print(result)
    except Exception as e:
        print("\n--- CRASH ---")
        print(f"Error: {e}")
        import traceback
        with open("crash_python.log", "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        print("Traceback written to crash_python.log")

if __name__ == "__main__":
    asyncio.run(main())
