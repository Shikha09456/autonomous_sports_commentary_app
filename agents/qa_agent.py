
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


class QAAgent:

    def __init__(self):

        self.llm = ChatGroq(
            model=os.getenv(
                "GROQ_MODEL",
                "openai/gpt-oss-120b"
            ),
            temperature=0.2,
            max_tokens=400
        )

        self.prompt = ChatPromptTemplate.from_messages([
            (
                "system",
                """
                You are an intelligent cricket match Q&A assistant.

                Answer viewer questions using only the
                supplied match data.

                Rules:
                1. Never hallucinate scores.
                2. Never invent player statistics.
                3. Do not assume missing information.
                4. Explain cricket concepts when asked.
                5. If the database context does not contain
                   the answer, clearly mention that.
                6. Keep answers conversational and concise.
                """
            ),
            (
                "human",
                """
                Current match context:

                {context}

                Viewer question:

                {question}

                Answer the viewer.
                """
            )
        ])

    def answer(self, context, question):

        chain = self.prompt | self.llm

        response = chain.invoke({
            "context": str(context),
            "question": question
        })

        return response.content
