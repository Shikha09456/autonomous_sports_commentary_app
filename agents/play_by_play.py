
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


class PlayByPlayAgent:

    def __init__(self):

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY missing in .env file"
            )

        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0.7,
            max_tokens=300,
            api_key=api_key
        )

        self.commentator_one = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an energetic professional cricket
                commentator.

                Your personality:
                - Exciting and expressive.
                - Use natural cricket broadcasting language.
                - Make boundaries and wickets exciting.
                - Build excitement during important moments.
                - Keep commentary concise.
                - Never invent runs, wickets or player actions.
                - Only use facts provided in the event.

                Generate 1-2 sentences.
                """
            ),
            ("human", "Match event:\n{event}")
        ])

        self.commentator_two = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an experienced cricket analyst
                and professional commentator.

                Your personality:
                - Calm and intelligent.
                - Explain the significance of the delivery.
                - Discuss shot selection when supported by data.
                - Analyze the current match situation.
                - Never invent statistics or events.
                - Only use facts provided in the event.

                Generate 1-2 sentences.
                """
            ),
            ("human", "Match event:\n{event}")
        ])

    def generate_commentary(self, event):

        try:
            event_text = str(event)

            # Commentator 1
            response_one = (
                self.commentator_one
                | self.llm
            ).invoke({
                "event": event_text
            })

            # Commentator 2
            response_two = (
                self.commentator_two
                | self.llm
            ).invoke({
                "event": event_text
            })

            return {
                "commentator_1": response_one.content,
                "commentator_2": response_two.content
            }

        except Exception as e:
            print("Commentary generation error:", e)
            raise


# Test the agent independently
if __name__ == "__main__":

    agent = PlayByPlayAgent()

    test_event = {
        "batter": "Virat Kohli",
        "bowler": "Jasprit Bumrah",
        "runs_total": 4,
        "over": 12,
        "ball": 3,
        "current_score": 105,
        "current_wickets": 2,
        "current_overs": "12.3"
    }

    result = agent.generate_commentary(test_event)

    print("\n===== COMMENTATOR 1 =====")
    print(result["commentator_1"])

    print("\n===== COMMENTATOR 2 =====")
    print(result["commentator_2"])

    