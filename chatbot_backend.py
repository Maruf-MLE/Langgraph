import os
from dotenv import load_dotenv
load_dotenv()

from langgraph.graph import StateGraph,START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph.message import add_messages


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage],add_messages]


llm = ChatGoogleGenerativeAI(model='gemini-3.1-flash-lite')


def chat_node(state:ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {'messages':[response]}


checkpointer = MemorySaver()


graph = StateGraph(ChatState)
graph.add_node('chat_node', chat_node)
graph.add_edge(START,'chat_node')
graph.add_edge('chat_node',END)

chatbot = graph.compile(checkpointer=checkpointer)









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



