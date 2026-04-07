# pip install langchain-ollama
# pip install langchain
# tools/ 
# utils/
# utils/
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from datetime import datetime
from langchain_core.tools import tool
from my_tools import all_tools   # ← import the list directly

from dotenv import load_dotenv
import os
load_dotenv()

# LLM Configuration
LLM_MODEL = "granite4:3b" #"qwen3.5:9b"
LLM_TEMPERATURE = 0
LLM_CONTEXT_WINDOW = 16384  # You can adjust this value
LLM_ENABLE_THINKING = False  # Set to True to enable extended thinking

llm = ChatOllama(
    model=LLM_MODEL,
    temperature=LLM_TEMPERATURE,
    extra_body={
        "options": {
            "num_ctx": LLM_CONTEXT_WINDOW,
            "think": LLM_ENABLE_THINKING,
        }
    }
)

agent = create_agent(
    model=llm,
    tools=all_tools,
    system_prompt="You are a helpful assistant",
)

# Initialize session logger

if __name__ == "__main__":
    while True:
        try:
            user_prompt = input("\n📝 Enter a task for the agent (or 'exit' to quit): ").strip()
            if user_prompt.lower() in ["exit", "quit", "q"]:
                print("👋 Exiting agent...")
                break
            if not user_prompt:
                print("⚠️  Please enter a valid task")
                continue
            
            
            result = agent.invoke(
                {"messages": [{"role": "user", "content": user_prompt}]},
                #config={"callbacks": [handler]}
            )
            
            print("\n✅ Response:\n")
            print(result["messages"][-1].content)
        except KeyboardInterrupt:
            print("\n👋 Agent interrupted by user")
            break
        except Exception as e:
            #logger.error(f"Agent error: {str(e)}")
            print(f"❌ Error: {str(e)}")