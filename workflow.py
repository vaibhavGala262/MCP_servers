from mcp.server.fastmcp import FastMCP
from typing_extensions import Literal
from langgraph.graph import StateGraph , START , END
from langchain_groq import ChatGroq
from typing import TypedDict

from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os

load_dotenv()
mcp = FastMCP('langgraph' , port = 8000)




model = os.getenv("model")
api_key = os.getenv("grok_api_key")
llm = ChatGroq(model_name = model , api_key = api_key)  # initialize llm 

class Route(BaseModel):
    step : Literal['joke' , 'story' , 'poem' , 'none']= Field(None , description="The  next step to take in the routing process")

# always note router is also a llm with structured output 



router = llm.with_structured_output(Route)  #gives structured output 

class State(TypedDict):
    input :str 
    decision: str 
    output: str 

def get_joke(state: State)->str:
    """
    Get a joke about the topic
    """

    msg = llm.invoke(f"Write a joke about {state['input']}")
    return {'output': msg.content}


def get_story(state: State)->str:
    """
    Get a story about the topic
    """

    msg = llm.invoke(f"Write a story about {state['input']}")
    return {'output': msg.content}

def get_poem(state: State)->str:
    """
    Get a poem about the topic
    """
    msg = llm.invoke(f"Write a poem about {state['input']}")
    return {'output': msg.content}

def fallback(state : State)->str :
    """If any category does not match """

    msg = llm.invoke(f"You are a helpful assistant , reply accordingly to {state['input']}")
    return {'output': msg.content}


def route(state:State)->str:
    """Route the input to appropriate node"""

    instruction = (
        "You are a routing agent. "
        "Choose one of: 'joke', 'story', 'poem', or 'none'.\n"
        f"User input: {state['input']}\n"
        "If the input does not clearly ask for a joke, story, or poem, return 'none'."
    )

    route_node = router.invoke(instruction)

    return {'decision': route_node.step}


def route_decision(state: State)->str:

    """Return the node name you want to visit next"""

    if state["decision"] == "story":
        return "story"
    elif state["decision"] == "joke":
        return "joke"
    elif state["decision"] == "poem":
        return "poem"
    elif state["decision"] == "none":
        return "fallback"




graph_builder  = StateGraph(State)

# add nodes
graph_builder.add_node("route" , route)
graph_builder.add_node("get_joke" , get_joke)
graph_builder.add_node("get_story" , get_story)
graph_builder.add_node("get_poem" , get_poem)
graph_builder.add_node("fallback" , fallback)

# add edges 
graph_builder.add_edge(START , "route")  # permanent edge

graph_builder.add_edge("get_joke", END)
graph_builder.add_edge("get_story", END)
graph_builder.add_edge("get_poem", END)
graph_builder.add_edge("fallback", END)

graph_builder.add_conditional_edges(
    'route' , 
    route_decision , # use this function to decide next node 
    {
        'joke': 'get_joke',   # if decision is joke , go to get_joke                
        'story': 'get_story', # if decision is story , go to get_story
        'poem': 'get_poem' ,  # if decision is poem , go to get_poem 
        'fallback': 'fallback'        


    }
)

graph = graph_builder.compile()

@mcp.tool()
def run_langgraph(input: str) -> str:

    """
    Run the langgraph workflow with the given input to get a joke , story , poem or none
    """
    print(" Invoking LangGraph with input:", input)
    try:
        state = graph.invoke({'input': input})
        print(" LangGraph output:", state['output'])
        return state['output']
    except Exception as e:
        print(" Error in run_langgraph:", e)
        return "Something went wrong."


# Start the MCP server (hypothetical)
if __name__ == "__main__":
    # Hypothetical server start command (replace with actual FastMCP method)

    mcp.run( transport = "stdio" )  # Example: Start server on port 8000





