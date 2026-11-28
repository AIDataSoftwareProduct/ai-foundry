from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_community.chat_models import ChatLlamaCpp
import operator
import gc

# Define the State
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]

# --- MODEL MANAGEMENT ---
# We load the model directly in Python! No separate terminal needed.
# Since you have 4GB VRAM, we load one highly capable model to act as the "Brain" for all council members.
# This is much faster than swapping massive files in and out of the GPU.

print("Loading Qwen Coder into VRAM...")
llm = ChatLlamaCpp(
    model_path=r"C:\Users\Asus\.gemini\antigravity\scratch\llama.cpp\models\Qwen2.5-Coder-3B-Instruct-Q8_0.gguf",
    n_gpu_layers=-1, # Offload entirely to your RTX 3050
    n_ctx=4096,      # Context window
    max_tokens=500,
    temperature=0.1
)

# --- COUNCIL MEMBERS (NODES) ---

def coder_node(state: AgentState):
    print("\n[Council] Coder is analyzing the request...")
    messages = state["messages"]
    sys_msg = SystemMessage(content="You are an expert Python developer. Analyze the request and write the code.")
    response = llm.invoke([sys_msg] + messages)
    return {"messages": [response]}

def reviewer_node(state: AgentState):
    print("\n[Council] Reviewer is checking the code...")
    messages = state["messages"]
    sys_msg = SystemMessage(content="You are a strict QA Reviewer. Review the provided code for bugs or improvements.")
    response = llm.invoke([sys_msg] + messages)
    return {"messages": [response]}

# --- LANGGRAPH ORCHESTRATOR ---

# Build the graph
workflow = StateGraph(AgentState)
workflow.add_node("Coder", coder_node)
workflow.add_node("Reviewer", reviewer_node)

# Flow: Start -> Coder -> Reviewer -> End
workflow.set_entry_point("Coder")
workflow.add_edge("Coder", "Reviewer")
workflow.add_edge("Reviewer", END)

# Compile the council
council = workflow.compile()

if __name__ == "__main__":
    task = "Write a python script that reads a CSV and prints the average of the 'Sales' column."
    print(f"TASK: {task}\n")
    
    # Run the council!
    final_state = council.invoke({"messages": [HumanMessage(content=task)]})
    
    print("\n================ FINAL RESULT ================\n")
    print(final_state["messages"][-1].content)
