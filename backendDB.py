from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph, START, END
from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.prebuilt import ToolNode, tools_condition
load_dotenv()  # Load environment variables from .env file
class ChatBotState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

llm=ChatGoogleGenerativeAI(model="gemini-3-flash-preview", temperature=0.7)

#************TOOLS*************#
search_tools=DuckDuckGoSearchRun()
@tool
def calculator(first_number:float,second_number:float,operator:str)->dict:
  """
  This tool is being used for simple arithematic calculation
  """
  res=0.0
  if operator=="+":
    res=first_number+second_number
  if operator=="-":
    res=first_number-second_number

  return {'first_number':first_number,'second_number':second_number,'operator':operator,'result':res}

tools_list=[search_tools,calculator]
llm_with_tools=llm.bind_tools(tools_list)
#**************TOOLS*****************#

#**************NODES****************#
def chat_node(state:ChatBotState):
    messages=state['messages']
    response=llm_with_tools.invoke(messages)
    return {'messages': [response]}

tool_node=ToolNode(tools_list)
#**************NODES****************#

#**************DB****************
conn=sqlite3.connect(database="checkpoints.db",check_same_thread=False)
checkpointer = SqliteSaver(conn=conn)
#**************DB****************

#**************GRAPH****************#
graph=StateGraph(ChatBotState)
graph.add_node('chat_node', chat_node)
graph.add_node('tools', tool_node)
graph.add_edge(START, 'chat_node')
graph.add_conditional_edges('chat_node', tools_condition)
graph.add_edge('tools', 'chat_node')

chatbot=graph.compile(checkpointer=checkpointer)
#**************GRAPH****************#


def get_thread_fromDB():
    all_threads=set()
    
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
        
    return list(all_threads)
