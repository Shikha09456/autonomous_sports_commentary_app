
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


class AnalystAgent:

    def __init__(self):

        self.llm = ChatGroq(
            model=os.getenv(
                "GROQ_MODEL",
                "openai/gpt-oss-120b"
            ),
            temperature=0.2,
            max_tokens=500
        )

        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are a professional cricket analyst.

                Analyze the supplied match statistics.

                You should:
                - Explain match performance.
                - Identify top scoring batters.
                - Discuss scoring rate.
                - Explain match situations.
                - Give meaningful cricket insights.

                IMPORTANT:
                Use only supplied statistics.
                Never invent player statistics.
                If information is unavailable, say so.
                """
            ),
            (
                "human",
                """
                Match statistics:

                {context}

                User question:
                {question}

                Provide a concise analytical response.
                """
            )
        ])

    def analyze(self, context, question):

        chain = self.prompt | self.llm

        response = chain.invoke({
            "context": str(context),
            "question": question
        })

        return response.content
