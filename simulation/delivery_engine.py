
import json
import os
import random

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


class DeliveryEngine:

    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY missing in .env")

        self.llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
            temperature=0.4,
            max_tokens=300,
            api_key=api_key
        )

        self.prompt = ChatPromptTemplate.from_messages([
            (
     
                "system",
                """
                You are an autonomous cricket match simulator.

                You control both batting and bowling teams.

                Decide the delivery outcome using:
                - Current match situation
                - Batter and bowler
                - Required run rate
                - Overs remaining
                - Wickets remaining
                - Batting and bowling strategy

                Return ONLY valid JSON in this format:

                

                {{
    "batter_runs": 0,
    "extras": {{}},
    "wicket": null,
    "reason": "short explanation"
}}
                Rules:
                1. batter_runs must be between 0 and 6.
                2. Extras can contain wides, noballs, byes or legbyes.
                3. Extras values must be non-negative integers.
                4. wicket must be null or an object:
                   {"kind": "bowled", "player_out": "player name"}
                5. Allowed wicket types:
                   bowled, caught, caught and bowled, lbw,
                   stumped, hit wicket, run out.
                6. A wicket must identify the dismissed batter.
                7. Do not invent player names.
                8. Return JSON only.
                """
            ),
            (
                "human",
                """
                Current match state:
                {context}

                Generate the next delivery outcome.
                """
            )
        ])

    def _fallback_delivery(self, context):
        """
        Probability-based fallback when the LLM response
        is invalid or unavailable.
        """

        score = context.get("score", 0)
        wickets = context.get("wickets", 0)
        overs = context.get("overs", "0.0")

        batter = context.get("striker")

        if not batter:
            raise ValueError("No striker available")

        try:
            completed_overs = int(str(overs).split(".")[0])
        except (ValueError, IndexError):
            completed_overs = 0

        pressure = (
            context.get("required_run_rate") or
            context.get("run_rate", 0)
        )

        # Simple outcome distribution.
        outcomes = [0, 1, 2, 3, 4, 6, "wicket"]

        if pressure > 10:
            weights = [15, 20, 10, 2, 25, 15, 13]
        elif wickets >= 7:
            weights = [35, 30, 15, 2, 8, 2, 8]
        else:
            weights = [30, 30, 12, 3, 13, 5, 7]

        outcome = random.choices(
            outcomes,
            weights=weights,
            k=1
        )[0]

        if outcome == "wicket":
            return {
                "batter_runs": 0,
                "extras": {},
                "wicket": {
                    "kind": random.choice(
                        ["bowled", "caught", "lbw"]
                    ),
                    "player_out": batter
                },
                "reason": "Fallback simulated wicket"
            }

        return {
            "batter_runs": outcome,
            "extras": {},
            "wicket": None,
            "reason": "Fallback simulated delivery"
        }

    def _validate_delivery(self, result, context):
        if not isinstance(result, dict):
            raise ValueError("Invalid delivery response")

        batter_runs = result.get("batter_runs")
        extras = result.get("extras", {})
        wicket = result.get("wicket")

        if (
            not isinstance(batter_runs, int)
            or isinstance(batter_runs, bool)
            or not 0 <= batter_runs <= 6
        ):
            raise ValueError("Invalid batter runs")

        if not isinstance(extras, dict):
            raise ValueError("Invalid extras")

        allowed_extras = {
            "wides", "noballs", "byes", "legbyes"
        }

        if set(extras) - allowed_extras:
            raise ValueError("Unsupported extras")

        for value in extras.values():
            if (
                not isinstance(value, int)
                or isinstance(value, bool)
                or value < 0
            ):
                raise ValueError("Invalid extras value")

        if extras.get("wides", 0) and extras.get("noballs", 0):
            raise ValueError("Wide and no-ball cannot occur together")

        if wicket is not None:
            if not isinstance(wicket, dict):
                raise ValueError("Invalid wicket")

            allowed_wickets = {
                "bowled", "caught", "caught and bowled",
                "lbw", "stumped", "hit wicket", "run out"
            }

            if wicket.get("kind") not in allowed_wickets:
                raise ValueError("Invalid wicket type")

            if wicket.get("player_out") not in {
                context.get("striker"),
                context.get("non_striker")
            }:
                raise ValueError("Invalid dismissed player")

        return {
            "batter_runs": batter_runs,
            "extras": extras,
            "wicket": wicket,
            "reason": str(result.get("reason", ""))
        }

    def generate_delivery(self, match_state):
        """
        Generate one autonomous delivery.

        match_state should be a MatchState instance.
        """

        context = match_state.get_snapshot()

        context["total_overs"] = match_state.total_overs

        try:
            response = (
                self.prompt | self.llm
            ).invoke({
                "context": json.dumps(context, default=str)
            })

            content = response.content.strip()

            # Remove optional Markdown code fences.
            if content.startswith("```"):
                content = content.split("\n", 1)[1]
                content = content.rsplit("```", 1)[0]

            result = json.loads(content)

            return self._validate_delivery(result, context)

        except Exception as error:
            print("AI delivery generation failed:", error)
            print("Using fallback delivery simulation.")

            return self._fallback_delivery(context)
