from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, START, END
from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

load_dotenv()  # Load environment variables from .env file
class ChatBotState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

llm=ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0.7)

def chat_node(state:ChatBotState):
    messages=state['messages']
    response=llm.invoke(messages)
    return {'messages': [response]}

conn=sqlite3.connect(database="checkpoints.db",check_same_thread=False)
checkpointer = SqliteSaver(conn=conn)

graph=StateGraph(ChatBotState)
graph.add_node('chat_node', chat_node)
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

chatbot=graph.compile(checkpointer=checkpointer)

def get_thread_fromDB():
    all_threads=set()
    
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
        
    return list(all_threads)
#response=chatbot.invoke({'messages':"capital of india?"}, config={'configurable': {'thread_id': 'thread-1'}})

#print(response)