#pip install -U ddgs
from langchain_community.tools import DuckDuckGoSearchResults

#No @tool or BaseTool needed — LangChain already built this as a ready-made tool.
ddg_search = DuckDuckGoSearchResults(
    name = "web_search",
    description = "Use this tool to search the internet for current news, events, or any real-time information. A wrapper around Duck Duck Go Search. Useful for when you need to answer questions about current events. Input should be a search query."
)


#print("################################################################")
#print(ddg_search.name)         # → duckduckgo_results_json
#print(ddg_search.description)  # → A wrapper around Duck Duck Go Search. 
                               #   Useful for when you need to answer questions about current events. 
                               #   Input should be a search query.