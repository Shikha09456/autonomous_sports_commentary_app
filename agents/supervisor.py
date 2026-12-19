
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


class SupervisorAgent:

    def __init__(self):

        self.llm = ChatGroq(
            model=os.getenv(
                "GROQ_MODEL",
                "openai/gpt-oss-120b"
            ),
            temperature=0,
            max_tokens=50
        )

        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are the supervisor of a cricket
                multi-agent system.

                Select exactly one agent.

                play_by_play:
                New cricket delivery requiring commentary.

                analyst:
                Statistical analysis and match insights.

                qa:
                Viewer questions about the match.

                Return ONLY:
                play_by_play
                analyst
                qa
                """
            ),
            ("human", "{query}")
        ])

    def route(self, query):

        response = (
            self.prompt | self.llm
        ).invoke({
            "query": query
        })

        result = response.content.strip().lower()

        if "play_by_play" in result:
            return "play_by_play"

        elif "analyst" in result:
            return "analyst"

        return "qa"

