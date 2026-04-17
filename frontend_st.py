import streamlit as st
from langchain_core.messages import HumanMessage
from backend import chatbot


CONFIG = {'configurable': {'thread_id': 'thread-1'}}
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

    
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

def extract_text(message_chunk):
    #print(message_chunk)  # Debug: print the raw message chunk
    content=message_chunk.content

    if isinstance(content,list) and len(content)>0:
        return content[0]['text']

    # Case 3: raw string
    if isinstance(content, str):
        return content

    return "..."
    
user_input = st.chat_input("Type your message here...")
if user_input:
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=CONFIG)
    
    # ai_message = response['messages'][-1].content
    # st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    with st.chat_message('assistant'):
        ai_message = st.write_stream(
            message_chunk for message_chunk,metadata in chatbot.stream(
                {'messages': [HumanMessage(content=user_input)]}, 
                config=CONFIG,
                stream_mode='messages'
            )
        )
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
