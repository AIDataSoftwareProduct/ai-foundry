"""Council of LLMs — a minimal LangGraph example running on your local Ollama.

WHAT THIS TEACHES (read the three concepts, then read the code):
  * STATE  -> AgentState: the shared object that flows through every node.
  * NODES  -> coder_node / reviewer_node: functions that each do ONE llm call.
  * EDGES  -> the arrows that decide what runs next (Coder -> Reviewer -> END).

Flow:  START -> Coder (writes code) -> Reviewer (critiques it) -> END

Backend: your already-running Ollama (no model files to download). The old
llama.cpp version is kept as council_of_llms.llamacpp.bak.py.

Run:  ./.venv/Scripts/python.exe Dex/LangGraph/council_of_llms.py
"""
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_ollama import ChatOllama
import operator


# --- STATE -------------------------------------------------------------------
# One shared dict flows through the graph. `messages` is a list, and the
# Annotated[..., operator.add] means: when a node returns messages, ADD them
# to the list instead of replacing it. That is how the conversation grows.
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], operator.add]


# --- MODEL -------------------------------------------------------------------
# Points at your local Ollama. qwen2.5-coder:7b is already pulled and is a
# strong coding model. temperature low = more deterministic.
llm = ChatOllama(model="qwen2.5-coder:7b", temperature=0.1)


# --- NODES -------------------------------------------------------------------
# A node takes the current state and returns the piece of state it changed.
def coder_node(state: AgentState):
    print("\n[Council] Coder is writing the code...")
    sys_msg = SystemMessage(content=(
        "You are an expert Python developer. Write clean, correct code for the "
        "request. Return the code and a one-line explanation."))
    response = llm.invoke([sys_msg] + state["messages"])
    return {"messages": [response]}


def reviewer_node(state: AgentState):
    print("\n[Council] Reviewer is checking the code...")
    # The Coder's answer is the last message. Chat models reply to the *human*
    # turn, so we hand the code to the reviewer AS a human request rather than
    # leaving an assistant message as the final turn (which yields an empty reply).
    code = state["messages"][-1].content
    sys_msg = SystemMessage(content=(
        "You are a strict QA reviewer. Review the code for bugs, edge cases, "
        "and improvements. If it is solid, say so briefly."))
    ask = HumanMessage(content=f"Review this code:\n\n{code}")
    response = llm.invoke([sys_msg, ask])
    return {"messages": [response]}


# --- GRAPH -------------------------------------------------------------------
workflow = StateGraph(AgentState)
workflow.add_node("Coder", coder_node)
workflow.add_node("Reviewer", reviewer_node)

workflow.add_edge(START, "Coder")       # entry
workflow.add_edge("Coder", "Reviewer")  # coder output feeds the reviewer
workflow.add_edge("Reviewer", END)      # done

council = workflow.compile()


if __name__ == "__main__":
    task = ("Write a python function that reads a CSV and returns the average "
            "of the 'Sales' column. Handle missing/empty files.")
    print(f"TASK: {task}")

    final_state = council.invoke({"messages": [HumanMessage(content=task)]})

    print("\n================ CODER DRAFT ================\n")
    print(final_state["messages"][1].content)
    print("\n================ REVIEWER NOTES ================\n")
    print(final_state["messages"][-1].content)
