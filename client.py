from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq

from dotenv import load_dotenv


load_dotenv()
import asyncio

async def main():
    
    client = MultiServerMCPClient(
        {
            'math': {
                "command": "python" , 
                "args":["mathserver.py"], 
                "transport": "stdio",
            },

            'weather': {
                "url": "http://localhost:8000/mcp",
                "transport": "streamable_http",
            }
        }
    )

  


    import os 
    api_key = os.getenv("grok_api_key")
   
    try:
        tools = await client.get_tools()
        print("✅ Tools:", tools)
    except Exception as e:
        print("❌ Failed to load tools:", e)

    print("hello")
    model = os.getenv("model")
    llm = ChatGroq(model=model , api_key= api_key)

    agent = create_react_agent(llm, tools )


    math_response = await agent.ainvoke({"messages": [{"role": "user", "content": "What is sum of  10 + 20?"}]})
    print("Math Response: ", math_response['messages'][-1].content)

 
asyncio.run(main())




