from groq import Groq
import os

from dotenv import load_dotenv


load_dotenv()


# ============================================================
# Groq Client
# ============================================================

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# ============================================================
# Main Answer Model
# ============================================================

MODEL_NAME = "openai/gpt-oss-120b"


# ============================================================
# Financial RAG Answer
# ============================================================

def generate_answer(query, context):

    prompt = f"""
You are a financial document question-answering assistant.

Your job is to answer the user's question using ONLY
the information provided in the sources below.

Rules:

1. Do NOT use outside knowledge.
2. Do NOT invent facts.
3. Every factual claim must have a citation.
4. Cite claims using the format:

   [Source 1]

   [Source 2]

5. Only use source numbers that actually exist.
6. If multiple sources support a claim, you may cite
   multiple sources.
7. If the provided sources do not contain enough
   information to answer the question, say:

   "I could not find sufficient information in the
   provided documents."

8. Do not create fake citations.
9. Keep the answer concise and factual.

SOURCES:

{context}

USER QUESTION:

{query}

ANSWER:
"""

    response = client.chat.completions.create(

        model=MODEL_NAME,

        messages=[
            {
                "role": "system",
                "content": (
                    "You answer financial questions "
                    "using only the provided documents "
                    "and always provide source citations."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0
    )

    return response.choices[0].message.content