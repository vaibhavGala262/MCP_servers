import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()

async def main():
    # Define client with the same name ("langgraph") and URL
    client = MultiServerMCPClient(
        {
            "langgraph": {
                "url": "http://localhost:8000/mcp",  #  default FastMCP URL
                "transport": "streamable_http",      # important transport
            }
        }
    )
   

    tools = await client.get_tools()  # Get tools from the MCP server
    
    model = os.getenv("model")
    api_key = os.getenv("grok_api_key")
    llm = ChatGroq(model_name=model, api_key=api_key)

    agent = create_react_agent(llm, tools)
   
    # Now interact with the tools exposed by your server
    response = await agent.ainvoke({"messages": [{"role": "user", "content": "Tell me a joke on teacher"}]})
    print("Hello")

    print("🤖", response['messages'][-1].content)

asyncio.run(main())
