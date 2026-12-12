import os

from langchain.tools import tool
from tavily import TavilyClient


@tool(response_format="content_and_artifact")
def web_search(query: str):
    """Search the web for information about a company."""
    client = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])
    results = client.search(query, max_results=4)["results"]
    text = "\n\n".join(f"{r['title']}\n{r['url']}\n{r['content']}" for r in results)
    return text, [r["url"] for r in results]
