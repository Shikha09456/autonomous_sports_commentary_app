
from langgraph.graph import StateGraph, START, END

from graph.state import SportsState

from agents.supervisor import SupervisorAgent
from agents.play_by_play import PlayByPlayAgent
from agents.analyst_agent import AnalystAgent
from agents.qa_agent import QAAgent

from database.stats_tools import (
    fetch_match_deliveries,
    summarize_match
)


supervisor = SupervisorAgent()
play_agent = PlayByPlayAgent()
analyst_agent = AnalystAgent()
qa_agent = QAAgent()


# -------------------------
# Supervisor Node
# -------------------------

def supervisor_node(state: SportsState):

    # A replay event always goes to commentary.
    if state.get("event"):
        route = "play_by_play"

    else:
        route = supervisor.route(
            state.get("user_query", "")
        )

    return {"route": route}


# -------------------------
# Load database context
# -------------------------

def get_context(state):

    if state.get("match_context"):
        return state["match_context"]

    match_id = state.get("match_id")

    if not match_id:
        return {
            "message": "No match ID or match context supplied."
        }

    deliveries = fetch_match_deliveries(
        match_id,
        state.get("innings", 1)
    )

    return summarize_match(deliveries)


# -------------------------
# Play-by-Play Node
# -------------------------

def play_by_play_node(state: SportsState):

    event = state["event"]

    result = play_agent.generate_commentary(event)

    return {
        "commentary": result,
        "response": (
            result["commentator_1"]
            + "\n"
            + result["commentator_2"]
        )
    }


# -------------------------
# Analyst Node
# -------------------------

def analyst_node(state: SportsState):

    context = get_context(state)

    result = analyst_agent.analyze(
        context,
        state.get("user_query", "")
    )

    return {
        "match_context": context,
        "analysis": result,
        "response": result
    }


# -------------------------
# Q&A Node
# -------------------------

def qa_node(state: SportsState):

    context = get_context(state)

    result = qa_agent.answer(
        context,
        state.get("user_query", "")
    )

    return {
        "match_context": context,
        "answer": result,
        "response": result
    }


# -------------------------
# Conditional Routing
# -------------------------

def route_agent(state: SportsState):

    return state["route"]


# -------------------------
# Create Graph
# -------------------------

builder = StateGraph(SportsState)

builder.add_node("supervisor", supervisor_node)

builder.add_node(
    "play_by_play",
    play_by_play_node
)

builder.add_node(
    "analyst",
    analyst_node
)

builder.add_node(
    "qa",
    qa_node
)

builder.add_edge(START, "supervisor")

builder.add_conditional_edges(
    "supervisor",
    route_agent,
    {
        "play_by_play": "play_by_play",
        "analyst": "analyst",
        "qa": "qa"
    }
)

builder.add_edge("play_by_play", END)
builder.add_edge("analyst", END)
builder.add_edge("qa", END)


# Compiled LangGraph
sports_graph = builder.compile()
