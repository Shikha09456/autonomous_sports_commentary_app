
from graph.workflow import sports_graph


# ---------------------------------
# TEST 1: Play-by-Play Agent
# ---------------------------------

event = {
    "batter": "Virat Kohli",
    "bowler": "Jasprit Bumrah",
    "runs_total": 4,
    "over": 12,
    "ball": 3,
    "current_score": 105,
    "current_wickets": 2,
    "current_overs": "12.3"
}

print("\nTEST 1: PLAY-BY-PLAY")

result = sports_graph.invoke({
    "event": event
})

print(result["commentary"])


# ---------------------------------
# TEST 2: Analyst Agent
# ---------------------------------

print("\nTEST 2: ANALYST")

result = sports_graph.invoke({
    "user_query": "Analyze the batting performance.",
    "match_context": {
        "total_runs": 105,
        "total_wickets": 2,
        "overs": "12.3",
        "batter_scores": {
            "Virat Kohli": 55,
            "Rohit Sharma": 30
        }
    }
})

print(result["analysis"])


# ---------------------------------
# TEST 3: Q&A Agent
# ---------------------------------

print("\nTEST 3: Q&A")

result = sports_graph.invoke({
    "user_query": "What is the current score?",
    "match_context": {
        "total_runs": 105,
        "total_wickets": 2,
        "overs": "12.3",
        "batter_scores": {
            "Virat Kohli": 55,
            "Rohit Sharma": 30
        }
    }
})

print(result["answer"])
