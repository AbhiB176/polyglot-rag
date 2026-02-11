import os
import sys
# Set stdout to utf-8 just in case
sys.stdout.reconfigure(encoding='utf-8')

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

def test_api():
    print("1. Loading .env file...")
    loaded = load_dotenv()
    print(f"   load_dotenv() returned: {loaded}")
    
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        print("ERROR: OPENROUTER_API_KEY not found in environment.")
        return
    
    masked_key = key[:4] + "..." + key[-4:] if len(key) > 8 else "***"
    print(f"   Key found: {masked_key}")
    
    print("\n2. Initializing ChatOpenAI...")
    try:
        llm = ChatOpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=key,
            model="anthropic/claude-3.5-sonnet",
            temperature=0.1,
        )
        print("   Initialization successful.")
    except Exception as e:
        print(f"ERROR initializing LLM: {e}")
        return

    print("\n3. Sending test message...")
    try:
        response = llm.invoke([HumanMessage(content="Hello, are you working?")])
        print(f"SUCCESS! Response: {response.content}")
    except Exception as e:
        print(f"ERROR sending message: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_api()
