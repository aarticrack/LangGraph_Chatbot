import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage
import requests
import uuid  # for generating unique thread IDs

#..............................................utility functions...........................................................

def generate_thread_id():
    thread_id=uuid.uuid4()
    return str(thread_id)

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []
   
def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    # Placeholder for loading conversation history based on thread_id
    # In a real application, this would fetch data from a database or file
    return chatbot.get_state(config={'configurable': {'thread_id': thread_id}}).values['messages']


#..............................................................................................................

API_URL = "http://localhost:8000/chat"  # FastAPI server

CONFIG = {'configurable': {'thread_id': 'thread_id'}}
#CONFIG={'configurable':{'thread_id': st.session_state['thread_id']}}

#........................................session_setup.....................................................................

if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]


if 'thread_id' not in st.session_state:
    st.session_state['thread_id']=generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []  # List to store chat threads (thread_id and message history)

add_thread(st.session_state['thread_id'])
#.........................................sidebar UI.........................................................................

#for adding resume chat feature 

st.sidebar.title("Chatbot with LangGraph and FastAPI")
if st.sidebar.button("New Chat"):
    reset_chat()
st.sidebar.header("My Conversations")

for thread_id in st.session_state['chat_threads'][::-1]:
    if st.sidebar.button(thread_id):  # Display each thread ID for debugging
        st.session_state['thread_id'] = thread_id
        messages=load_conversation(thread_id)

        temp_messages =[]
        for message in messages:
            if isinstance(message,HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role': role, 'content':message.content})
        st.session_state['message_history']=temp_messages        

#..................................................Main UI.............................................................

# Loading conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type here...')

if user_input:
    # Showing message
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)


    CONFIG={'configurable':{'thread_id': st.session_state['thread_id']}}
#...............................................................................................................

    # Calling FastAPI instead of backend directly becoz now api is the midator
    # try:
    #     res = requests.post(API_URL, json={"messages": user_input})
    #     res.raise_for_status()
    #     ai_message = res.json()["response"]
    # except requests.exceptions.ConnectionError:
    #     ai_message = "Error: Could not connect to the API. Is FastAPI running?"
    # except Exception as e:
    #     ai_message = f"Error: {str(e)}"

    # # Showing assistant message
    # st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    # with st.chat_message('assistant'):
    #     st.text(ai_message)

    #for streaming response
    with st.chat_message('assistant'):
        def clean_stream():
            for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode='messages'
            ):
                content = message_chunk.content

                # If plain string
                if isinstance(content, str):
                    yield content

                    # if list ()
                elif isinstance(content, list):
                    for item in content:
                        if isinstance(item, dict):
                            yield item.get("text", " ")

        ai_message =st.write_stream(clean_stream())
    st.session_state['message_history'].append({'role': 'assistant','content': ai_message})

         
    

        