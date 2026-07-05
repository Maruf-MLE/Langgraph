import streamlit as st
from chatbot_backend import chatbot, retrieve_all_thread
from langchain_core.messages import HumanMessage
import uuid

# *********************************Utility funtions**********************************
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)


def load_conversation(thread_id):
    return chatbot.get_state(config={'configurable':{'thread_id': thread_id}}).values.get('messages', [])



# *********************************season Setup**********************************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] =  []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_thread()
add_thread(st.session_state['thread_id'])


# *********************************Sidebar UI**********************************
st.sidebar.title('Langgraph chatbot')
if st.sidebar.button('New Chat'):
    reset_chat()
st.sidebar.header('My Conversations')

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = 'user'
            else:
                role = 'assistant'
            content = msg.content[0]['text'] if isinstance(msg.content, list) else msg.content
            temp_messages.append({'role': role, 'content': content})
        st.session_state['message_history'] = temp_messages
        st.rerun()

# *********************************Main UI**********************************



config = {'configurable':{'thread_id': st.session_state['thread_id']}}


# loading the converslation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])



user_input = st.chat_input('Type here')



if user_input:
    st.session_state['message_history'].append({'role':'user','content':user_input})
    with st.chat_message('user'):
        st.text(user_input)

 

    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            message_chunk.content[0]['text'] for message_chunk, metadata in chatbot.stream(
                    {'messages': [HumanMessage(content = user_input)]},
                    config,
                    stream_mode = 'messages'
            )
            if isinstance(message_chunk.content, list) and message_chunk.content
        )

    st.session_state['message_history'].append({'role':'assistant','content':ai_message})





