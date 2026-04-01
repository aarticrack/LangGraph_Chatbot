import streamlit as st
import requests

API_URL = "http://localhost:8000/chat"  # FastAPI server

CONFIG = {'configurable': {'thread_id': 'thread-1'}}

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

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

    # Calling FastAPI instead of backend directly becoz now api is the midator
    try:
        res = requests.post(API_URL, json={"messages": user_input})
        res.raise_for_status()
        ai_message = res.json()["response"]
    except requests.exceptions.ConnectionError:
        ai_message = "Error: Could not connect to the API. Is FastAPI running?"
    except Exception as e:
        ai_message = f"Error: {str(e)}"

    # Showing assistant message
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    with st.chat_message('assistant'):
        st.text(ai_message)