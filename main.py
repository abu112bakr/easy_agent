# main.py
# pip install langchain-ollama
# pip install langchain
# pip install fastapi
# pip install fastapi uvicorn 
# # Use this exact pattern to guarantee they match
# python -m pip install fastapi uvicorn
# pip install langchain-ollama
# pip install langchain langchain-core langchain-community
# uvicorn main:app --reload
# pip install -U ddgs

#for virtual environment
# bash# Check if venv is active — do you see (venv) in your terminal?
# # If not, activate it first:
# source venv/bin/activate

# # Then install
# pip install fastapi uvicorn

# # Then run
# uvicorn main:app --reload


from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager

from langchain_ollama import ChatOllama
from langchain.agents import create_agent
from my_tools import all_tools

from dotenv import load_dotenv
load_dotenv()

# ── LLM Configuration ─────────────────────────────────────────────────────────
LLM_MODEL = "granite4:3b"
LLM_TEMPERATURE = 0
LLM_CONTEXT_WINDOW = 16384
LLM_ENABLE_THINKING = False

# ── App & Agent Setup ──────────────────────────────────────────────────────────
# Use lifespan to initialize once at startup (not on every request)
@asynccontextmanager
async def lifespan(app: FastAPI):
    global agent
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
    yield  # App runs here
    # (optional teardown goes after yield)

app = FastAPI(title="LangChain Agent API", lifespan=lifespan)

# ── Request / Response Schemas ─────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

# ── Endpoint ───────────────────────────────────────────────────────────────────
@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": request.message}]}
        )
        return ChatResponse(response=result["messages"][-1].content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Health Check ───────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok"}


# ── THIS LETS YOU STILL USE THE TERMINAL ──
if __name__ == "__main__":
    while True:
        user_prompt = input("\n📝 Enter a task: ").strip()
        if user_prompt.lower() in ["exit", "quit", "q"]:
            break
        result = agent.invoke(
            {"messages": [{"role": "user", "content": user_prompt}]}
        )
        print("\n✅ Response:\n")
        print(result["messages"][-1].content)


#run it with
#bash pip install fastapi uvicorn
#uvicorn main:app --reload

# curl -X POST "http://localhost:8000/chat" \
#      -H "Content-Type: application/json" \
#      -d '{"message": "What is the weather today?"}'