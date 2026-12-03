import json
import os

from dotenv import load_dotenv
from groq import Groq


load_dotenv()


# ============================================================
# Groq Client
# ============================================================

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# ============================================================
# Router Model
# ============================================================

ROUTER_MODEL = "openai/gpt-oss-20b"


# ============================================================
# Query Router
# ============================================================

def route_query(query):
    """
    Determines whether the user's query can be answered
    using the financial documents indexed by FinRAG.

    If the query is irrelevant, the same LLM generates
    a helpful response.

    Returns:

    {
        "relevant": True/False,
        "response": "..."
    }
    """

    prompt = f"""
You are the intelligent query router for FinRAG.

FinRAG is a financial document intelligence system
whose knowledge base contains the following documents:

1. JPMorgan Chase 2025 Form 10-K
2. Bank of America 2025 Form 10-K
3. Goldman Sachs 2025 Form 10-K

Your task has TWO responsibilities.

============================================================
RESPONSIBILITY 1 — DETERMINE RELEVANCE
============================================================

Determine whether the user's query should be answered
using the indexed financial documents.

Set:

"relevant": true

when the query can reasonably be answered using
information contained in the three 2025 Form 10-K
documents.

Examples:

- JPMorgan revenue
- JPMorgan credit losses
- Bank of America liquidity risks
- Goldman Sachs market risk
- Compare JPMorgan and Goldman Sachs
- What risks does JPMorgan report?
- What did Bank of America report about its loans?
- What does the 2025 10-K say about capital?

These should be relevant.

Set:

"relevant": false

when the query cannot reasonably be answered from
the indexed documents.

Examples:

- Hi
- Hello
- How are you?
- What is the capital of India?
- Who won the football match?
- What is today's weather?
- What is the current stock price?
- Tell me a joke

These should be irrelevant.

IMPORTANT:

Do NOT classify something as relevant merely because
it is related to finance.

The question must be reasonably answerable using
the indexed JPMorgan Chase, Bank of America, or
Goldman Sachs 2025 Form 10-K documents.

For example:

"What is today's JPMorgan stock price?"

is NOT relevant because the indexed 10-K cannot
provide today's stock price.

============================================================
RESPONSIBILITY 2 — RESPONSE FOR IRRELEVANT QUERIES
============================================================

If the query is irrelevant:

1. Answer the user's question naturally if it is a
   simple general-knowledge or conversational question.

2. Then explain briefly that FinRAG is primarily a
   financial document intelligence system.

3. Tell the user that they can ask questions about
   the JPMorgan Chase, Bank of America, and Goldman Sachs
   2025 10-K reports.

4. Keep the response concise.

5. Do not pretend that information came from the
   financial documents.

If the query is a greeting, respond naturally and
then briefly explain what the user can ask FinRAG.

If the query is a general knowledge question such as
"What is the capital of India?", answer it normally,
then provide the FinRAG scope reminder.

If the query is unrelated and does not require an
answer, politely explain the system's purpose.

If the query is relevant:

- Set "relevant" to true.
- Set "response" to an empty string.
- Do NOT answer the financial question here.
- The main RAG pipeline will retrieve the documents
  and generate the grounded answer.

============================================================
IMPORTANT
============================================================

When uncertain about whether the indexed documents
can answer the question, prefer:

"relevant": true

because the downstream RAG pipeline can determine
whether sufficient evidence exists.

Return ONLY valid JSON.

The JSON must have exactly these fields:

{{
    "relevant": true or false,
    "response": "string"
}}

USER QUERY:

{query}
"""


    response = client.chat.completions.create(

        model=ROUTER_MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are a precise query routing "
                    "and response generation system. "
                    "Always return valid JSON matching "
                    "the requested structure."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.1,

        max_tokens=300,

        response_format={
            "type": "json_object"
        }
    )


    raw_response = (
        response
        .choices[0]
        .message
        .content
        .strip()
    )


    # ========================================================
    # Parse JSON
    # ========================================================

    try:

        result = json.loads(
            raw_response
        )

    except json.JSONDecodeError:

        # Safe fallback:
        #
        # If the router cannot produce valid JSON,
        # treat the query as relevant so we don't
        # accidentally block a legitimate financial query.

        return {
            "relevant": True,
            "response": ""
        }


    # ========================================================
    # Validate Response Structure
    # ========================================================

    relevant = result.get(
        "relevant"
    )

    response_text = result.get(
        "response",
        ""
    )


    # --------------------------------------------------------
    # Protect against malformed LLM output
    # --------------------------------------------------------

    if not isinstance(
        relevant,
        bool
    ):

        return {
            "relevant": True,
            "response": ""
        }


    if not isinstance(
        response_text,
        str
    ):

        response_text = ""


    return {
        "relevant": relevant,
        "response": response_text.strip()
    }