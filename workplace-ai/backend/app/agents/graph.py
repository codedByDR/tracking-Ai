"""
LangGraph multi-agent graph definition.

Agents:
  - triage   : RequestTriageAgent  — classify category + priority
  - nlp      : NLPAgent            — voice/text intent extraction
  - vision   : VisionAgent         — image recognition & form pre-fill
  - chat     : ChatAgent           — conversational support bot

The graph routes inputs to the correct agent node based on the `agent` key.
"""

from __future__ import annotations

from typing import Any, Literal

from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from app.agents.nlp_agent import NLPAgent
from app.agents.triage_agent import TriageAgent
from app.agents.vision_agent import VisionAgent


# ── Graph State ───────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    agent: Literal["triage", "nlp", "vision", "chat"]
    inputs: dict[str, Any]
    output: dict[str, Any]


# ── Agent node wrappers ───────────────────────────────────────────────────────

async def _triage_node(state: AgentState) -> AgentState:
    agent = TriageAgent()
    result = await agent.run(state["inputs"])
    return {**state, "output": result}


async def _nlp_node(state: AgentState) -> AgentState:
    agent = NLPAgent()
    result = await agent.run(state["inputs"])
    return {**state, "output": result}


async def _vision_node(state: AgentState) -> AgentState:
    agent = VisionAgent()
    result = await agent.run(state["inputs"])
    return {**state, "output": result}


async def _chat_node(state: AgentState) -> AgentState:
    # Chat agent uses the NLP agent with a conversational prompt
    agent = NLPAgent(mode="chat")
    result = await agent.run(state["inputs"])
    return {**state, "output": result}


# ── Router ────────────────────────────────────────────────────────────────────

def _route(state: AgentState) -> str:
    return state["agent"]


# ── Build graph ───────────────────────────────────────────────────────────────

def _build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    graph.add_node("triage", _triage_node)
    graph.add_node("nlp", _nlp_node)
    graph.add_node("vision", _vision_node)
    graph.add_node("chat", _chat_node)

    graph.set_conditional_entry_point(
        _route,
        {
            "triage": "triage",
            "nlp": "nlp",
            "vision": "vision",
            "chat": "chat",
        },
    )

    graph.add_edge("triage", END)
    graph.add_edge("nlp", END)
    graph.add_edge("vision", END)
    graph.add_edge("chat", END)

    return graph.compile()


_compiled_graph = _build_graph()


# ── Public API ────────────────────────────────────────────────────────────────

async def run_agent_graph(
    agent: Literal["triage", "nlp", "vision", "chat"],
    inputs: dict[str, Any],
) -> dict[str, Any]:
    """
    Run the LangGraph agent graph for the specified agent type.

    Args:
        agent: Which agent to invoke.
        inputs: Agent-specific input dictionary.

    Returns:
        Agent output dictionary.
    """
    initial_state: AgentState = {"agent": agent, "inputs": inputs, "output": {}}
    final_state = await _compiled_graph.ainvoke(initial_state)
    return final_state["output"]
