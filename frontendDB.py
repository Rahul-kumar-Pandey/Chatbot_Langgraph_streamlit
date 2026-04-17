import streamlit as st
from langchain_core.messages import HumanMessage
from backendDB import chatbot, get_thread_fromDB
import uuid

# ************************Utility function***********************
def generate_thread_id():
    return str(uuid.uuid4())

def reset_chat():
    st.session_state["message_history"] = []
    st.session_state["thread_id"] = generate_thread_id()
    add_thread_to_list(st.session_state["thread_id"])

def add_thread_to_list(thread_id):
    if thread_id not in st.session_state['thread_list']:
        st.session_state['thread_list'].append(thread_id)

def load_messages_for_thread(thread_id):
    state=chatbot.get_state({'configurable': {'thread_id': thread_id}})
    #st.text(state)  # Debugging line to check the state from get_state
    return state.values.get('messages', [])

def extract_text_from_message(content):
    if isinstance(content, list):
        return " ".join(
            block.get("text", "") for block in content if isinstance(block, dict)
        )
    return str(content)
# ***********************Utility function***********************

# ***********************Session-setup***********************
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id() 

if 'thread_list' not in st.session_state:
    st.session_state['thread_list'] = get_thread_fromDB()

add_thread_to_list(st.session_state["thread_id"])
# ***********************Session-setup***********************
    
# ************************side bar UI***********************
st.sidebar.title("LangGraph Chatbot")
if st.sidebar.button("New Chat"):
    reset_chat()
st.sidebar.header("My conversations")
for thread in st.session_state['thread_list']:
    if st.sidebar.button(str(thread)):
        st.session_state["thread_id"] = thread
        messages = load_messages_for_thread(thread)
        temp_messages=[]

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role='user'
            else:
                role='assistant'
            temp_messages.append({'role': role, 'content': extract_text_from_message(msg.content)})

        st.session_state['message_history'] = temp_messages
# ************************side bar UI***********************

for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

CONFIG = {'configurable': {'thread_id': st.session_state["thread_id"]}}
user_input = st.chat_input("Type your message here...")
if user_input:
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=CONFIG)
    
    ai_message = response['messages'][-1].content

    # Extract text safely
    if isinstance(ai_message, list):
        ai_text = " ".join(
            block.get("text", "") for block in ai_message if isinstance(block, dict)
        )
    else:
        ai_text = str(ai_message)
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_text})
    with st.chat_message('assistant'):
        st.text(ai_text)