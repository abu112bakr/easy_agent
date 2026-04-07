from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_react_agent, AgentExecutor
from langchain_community.tools import DuckDuckGoSearchResults
from langchain.prompts import PromptTemplate
import os

os.environ["GOOGLE_API_KEY"] = "your_api_key_here"

# LLM Configuration
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-pro",
    temperature=0,
)

# Tools
ddg_search = DuckDuckGoSearchResults()
all_tools = [ddg_search]

# Prompt
react_prompt = PromptTemplate.from_template("""Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}""")

# Agent
agent = create_react_agent(llm=llm, tools=all_tools, prompt=react_prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=all_tools,
    verbose=True,
    handle_parsing_errors=True,
)

# Main loop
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

            result = agent_executor.invoke({"input": user_prompt})

            print("\n✅ Response:\n")
            print(result.get("output"))

        except KeyboardInterrupt:
            print("\n👋 Agent interrupted by user")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")