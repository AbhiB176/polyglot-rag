import httpx
import json
import asyncio

async def test_stream():
    url = "http://localhost:8000/query"
    query = "How do I make a GET request in Python?"
    
    print(f"Connecting to {url} with query: '{query}'...")
    
    async with httpx.AsyncClient() as client:
        try:
            async with client.stream("POST", url, json={"query": query}, timeout=60.0) as val:
                print("Connected! Reading stream...")
                async for line in val.aiter_lines():
                    if line:
                        print(f"Received chunk: {line}")
                        try:
                            data = json.loads(line)
                            if data.get("type") == "answer":
                                print("\n--- FINAL ANSWER RECEIVED ---")
                        except json.JSONDecodeError:
                            print("Error decoding JSON chunk")
        except httpx.ConnectError:
            print("Could not connect to backend. Is it running?")
        except httpx.ReadTimeout:
            print("Read timeout waiting for stream.")

if __name__ == "__main__":
    asyncio.run(test_stream())
