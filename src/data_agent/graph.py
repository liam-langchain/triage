"""
Reproduces KeyError: 'event' bug in langgraph_runtime_postgres/ops.py:2876

This is the exact code from GitHub issue #5880 that triggers the bug when deployed 
on LangGraph Platform with PostgreSQL runtime.

Bug occurs when calling: /threads/{thread_id}/runs/wait with stream_mode: "values"
"""

import json
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langchain.chat_models import init_chat_model
from langchain_core.runnables import RunnableConfig
from data_agent.configuration import Configuration
from data_agent.state import InputState, State, OutputState


async def search_data(state: InputState, config: RunnableConfig):
    """
    This function reproduces the exact conditions that cause:
    KeyError: 'event' in langgraph_runtime_postgres/ops.py:2876
    
    The error occurs during the 'join' operation when the runtime tries to 
    access an 'event' key that doesn't exist in the data structure.
    """
    configuration = Configuration.from_runnable_config(config)
    provider, model = configuration.model.split("/", maxsplit=1)
    model = init_chat_model(model, model_provider=provider)
    system_message = SystemMessage(content=configuration.data_prompt.format(domain=state['domain']))
    response = await model.ainvoke([system_message])
    
    try:
        data = response.content
        return {"messages": response, "data": json.loads(data)}
    except Exception:
         return {"messages": response, "data": []}


# Build the graph exactly as in the original issue
builder = StateGraph(State, input=InputState, output=OutputState)

# Define the two nodes we will cycle between
builder.add_node("search_data", search_data)

# Define the edges
builder.add_edge(START, "search_data")
builder.add_edge("search_data", END)

graph = builder.compile()