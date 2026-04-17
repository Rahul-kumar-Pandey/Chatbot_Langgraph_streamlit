from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, START, END
from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()  # Load environment variables from .env file
class ChatBotState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

llm=ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0.7)

def chat_node(state:ChatBotState):
    messages=state['messages']
    response=llm.invoke(messages)
    return {'messages': [response]}

checkpoint = InMemorySaver()

graph=StateGraph(ChatBotState)
graph.add_node('chat_node', chat_node)
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)

chatbot=graph.compile(checkpointer=checkpoint)

#response=chatbot.invoke({'messages':"capital of india?"}, config={'configurable': {'thread_id': 'thread-1'}})

#print(response)