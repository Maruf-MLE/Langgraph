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



llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite')



@tool
def calculator(first_num: float, second_num: float, operation: str) -> dict:
    """
    Perform a basic arithmetic operation on two numbers.
    Supported operations: add, sub, mul, div
    """
    try:
        if operation == "add":
            result = first_num + second_num
        elif operation == "sub":
            result = first_num - second_num
        elif operation == "mul":
            result = first_num * second_num
        elif operation == "div":
            if second_num == 0:
                return {"error": "Division by zero is not allowed"}
            result = first_num / second_num
        else:
            return {"error": f"Unsupported operation '{operation}'"}
        
        return {"first_num": first_num, "second_num": second_num, "operation": operation, "result": result}
    except Exception as e:
        return {"error": str(e)}







tools = [ calculator]
llm_with_tools = llm.bind_tools(tools)


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]



def build_graph():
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
    chatbot = build_graph()


    result = await chatbot.ainvoke({"messages": [HumanMessage(content="Find the modulus of 132354 and 23 and give answer like a cricket commentator.")]})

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



