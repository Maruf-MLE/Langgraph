import os
from dotenv import load_dotenv
load_dotenv()
from langgraph.prebuilt import ToolNode
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.graph import StateGraph,START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
import sqlite3
import requests
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

# ── Gemini compatibility fix ──────────────────────────────────────────────────
# MCP servers sometimes return incomplete tool schemas, e.g.:
#   {"date": {"title": "Date"}}  ← missing "type"
#   {"amount": None}             ← None value
# Gemini's Pydantic validator requires every property to be a valid Schema
# object with a "type". We sanitize the entire schema tree recursively.
import langchain_google_genai._function_utils as _genai_utils
_orig_dict_to_genai_schema = _genai_utils._dict_to_genai_schema

def _sanitize_property(prop):
    """Ensure a property dict has at least a 'type' field."""
    if prop is None:
        return {"type": "string"}
    if not isinstance(prop, dict):
        return {"type": "string"}
    if "type" not in prop and "$ref" not in prop and "anyOf" not in prop and "allOf" not in prop:
        prop = dict(prop)
        prop["type"] = "string"
    return _sanitize_schema(prop)

def _sanitize_schema(schema_dict):
    """Recursively fix invalid/incomplete JSON Schema dicts for Gemini."""
    if not isinstance(schema_dict, dict):
        return schema_dict
    result = {}
    for key, value in schema_dict.items():
        if key == 'properties' and isinstance(value, dict):
            result[key] = {k: _sanitize_property(v) for k, v in value.items()}
        elif isinstance(value, dict):
            result[key] = _sanitize_schema(value)
        elif isinstance(value, list):
            result[key] = [_sanitize_schema(i) if isinstance(i, dict) else i for i in value]
        else:
            result[key] = value
    return result

def _fixed_dict_to_genai_schema(schema_dict, **kwargs):
    schema_dict = _sanitize_schema(schema_dict)
    return _orig_dict_to_genai_schema(schema_dict, **kwargs)

_genai_utils._dict_to_genai_schema = _fixed_dict_to_genai_schema
# ─────────────────────────────────────────────────────────────────────────────

llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite')

client = MultiServerMCPClient(
{

    # "arith": {
    #     "transport": "stdio",
    #     "command": "python3",
    #     "args": ["/Users/nitish/Desktop/mcp-math-server/main.py"],

    # },
    "expense": {
        "transport": "streamable_http",
        "url": "https://splendid-gold-dingo.fastmcp.app/mcp"
        }
    }
)










class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]



async def build_graph():

    tools = await client.get_tools()
    llm_with_tools = llm.bind_tools(tools)

    async def chat_node(state:ChatState):
        messages = state['messages']
        response = await llm_with_tools.ainvoke(messages)
        return {'messages':[response]}

        conn = sqlite3.connect(database='chatbot.db',check_same_thread = False)

        checkpointer = SqliteSaver(conn=conn)



    async def should_use_tool(state: ChatState):
        last_message = state['messages'][-1]
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return 'tool_node'
        return END

    tool_node = ToolNode(tools)

    graph = StateGraph(ChatState)
    graph.add_node('chat_node', chat_node)
    graph.add_node('tool_node', tool_node)
    graph.add_edge(START, 'chat_node')
    graph.add_conditional_edges('chat_node', should_use_tool)
    graph.add_edge('tool_node', 'chat_node')

    chatbot = graph.compile()

    return chatbot

async def  main():
    chatbot = await build_graph()


    result = await chatbot.ainvoke({"messages": [HumanMessage(content="Add an expense  rupise 500 for a udemy course on 10th novembor")]})

    print(result['messages'][-1].content)

if __name__ == '__main__':
    asyncio.run(main())









# def retrieve_all_thread():
#     all_thread = set()
#     for checkpoint in checkpointer.list(None):
#         all_thread.add(checkpoint.config['configurable']['thread_id'])

    # return list(all_thread)
# for message_chunk,metadata in chatbot.stream(
#     {'messages': [HumanMessage(content = 'what is RAG')]},
#     {'configurable':{'thread_id': 'thread_1'}},
#     stream_mode = 'messages'
# ):
#     if message_chunk.content:
#         print(message_chunk.content, end = ' ', flush = True)










# %%
# initial_state = {
#     'messages':HumanMessage(content='what is the capital city of bangladesh')
# }
# result = chatbot.invoke(initial_state)
# result

# %%
# result['messages'][-1].content[0]['text']

# %%
# thread_id = '1'
# while True:
#     user_massege = input('type here')
#     print('User:',user_massege)
#     if user_massege.strip().lower() in ['exit','quit','bye']:
#         break
#     config = {'configurable':{'thread_id': thread_id}}
#     response = chatbot.invoke({'messages':HumanMessage(content=user_massege)} ,config=config)
    
#     print('AI:',response['messages'][-1].content[0]['text'])

# # %%
# chatbot.get_state(config=config)

# # %%



