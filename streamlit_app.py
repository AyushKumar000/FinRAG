import os
import html

import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()


# ============================================================
# Configuration
# ============================================================

API_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:8000"
)


# ============================================================
# Page Configuration
# ============================================================

st.set_page_config(
    page_title="FinRAG | Financial Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# Global CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ========================================================
       GLOBAL PAGE
    ======================================================== */

    .stApp {
        background-color: #f6f8fb;
    }

    .block-container {
        max-width: 1050px;
        padding-top: 105px;
        padding-bottom: 100px;
        padding-left: 30px;
        padding-right: 30px;
    }


    /* ========================================================
       STREAMLIT DEFAULT HEADER
    ======================================================== */

    header[data-testid="stHeader"] {
        background: transparent;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }


    /* ========================================================
       FIXED BOTTOM CHAT AREA
       
       Remove the full-width dark background.
    ======================================================== */

    [data-testid="stBottom"] {
        background: transparent !important;
        background-color: transparent !important;

        border-top: none !important;

        box-shadow: none !important;
    }

    [data-testid="stBottom"] > div {
        background: transparent !important;
    }


    /* ========================================================
       CHAT INPUT
       
       Make it the same width as the main content.
    ======================================================== */

    .stChatInput {
        max-width: 1050px !important;

        margin-left: auto !important;
        margin-right: auto !important;

        padding-left: 30px !important;
        padding-right: 30px !important;

        padding-bottom: 18px !important;
    }

    .stChatInput textarea {
        font-size: 17px !important;
    }


    /* ========================================================
       CHAT INPUT BORDER / CONTAINER
    ======================================================== */

    [data-testid="stChatInput"] {
        border-radius: 14px !important;
    }


        /* ========================================================
    EXPANDER

    Make the Sources section more prominent.
    ======================================================== */

    [data-testid="stExpander"] {
        background: #ffffff !important;

        border: 1px solid #e1e5eb !important;

        border-radius: 15px !important;

        margin-top: 12px !important;
        margin-bottom: 15px !important;

        box-shadow:
            0 4px 14px rgba(0, 0, 0, 0.035) !important;

        overflow: hidden !important;
    }


    /* Expander header */
    [data-testid="stExpander"] summary {
        min-height: 58px !important;

        padding-top: 14px !important;
        padding-bottom: 14px !important;
        padding-left: 18px !important;
        padding-right: 18px !important;

        font-size: 15px !important;

        font-weight: 700 !important;

        color: #111827 !important;

        background-color: #ffffff !important;
    }


    /* Header hover */
    [data-testid="stExpander"] summary:hover {
        background-color: #ffffff !important;
        color: #111827 !important;
    }


    /* Header when expanded */
    [data-testid="stExpander"] details[open] summary {
        background-color: #ffffff !important;
        color: #111827 !important;
    }


    /* Header when expanded AND hovered */
    [data-testid="stExpander"] details[open] summary:hover {
        background-color: #ffffff !important;
        color: #111827 !important;
    }


    /* Expander body */
    [data-testid="stExpander"] details {
        background-color: #ffffff !important;
    }


    /* Expander inner content */
    [data-testid="stExpander"] details > div {
        background-color: #ffffff !important;
    }



    /* ========================================================
       SOURCE LINK BUTTON
       
       Keep button appearance stable on hover.
    ======================================================== */

    [data-testid="stLinkButton"] a {
        background-color: #111827 !important;

        color: #ffffff !important;

        border: 1px solid #111827 !important;

        border-radius: 8px !important;

        font-size: 13px !important;

        font-weight: 600 !important;

        padding: 6px 12px !important;

        text-decoration: none !important;

        transition:
            background-color 0.15s ease,
            border-color 0.15s ease,
            transform 0.15s ease !important;
    }


    /* IMPORTANT:
       Do not let Streamlit change the text to white/other
       colors on hover.
    */

    [data-testid="stLinkButton"] a:hover {
        background-color: #1f2937 !important;

        color: #ffffff !important;

        border-color: #1f2937 !important;

        text-decoration: none !important;
    }

    [data-testid="stLinkButton"] a:focus {
        color: #ffffff !important;
    }

    [data-testid="stLinkButton"] a:active {
        color: #ffffff !important;
    }


    /* ========================================================
       MARKDOWN
    ======================================================== */

    .stMarkdown {
        color: #111827;
    }


    /* ========================================================
       MOBILE
    ======================================================== */

    @media (max-width: 768px) {

        .block-container {
            padding-left: 15px;
            padding-right: 15px;
            padding-top: 90px;
        }

        .stChatInput {
            padding-left: 15px !important;
            padding-right: 15px !important;
        }

        .stChatInput textarea {
            font-size: 16px !important;
        }

    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# FIXED HEADER
# ============================================================

st.html(
    """
    <div style="
        position: fixed;
        top: 0;
        left: 0;
        right: 0;

        height: 72px;

        background: rgba(255,255,255,0.97);

        border-bottom: 1px solid #e5e7eb;

        display: flex;
        align-items: center;

        padding: 0 34px;

        z-index: 999999;

        box-shadow:
            0 2px 12px rgba(0,0,0,0.05);

        backdrop-filter: blur(10px);
    ">

        <!-- Logo -->

        <div style="
            display: flex;
            align-items: center;
            gap: 12px;
        ">

            <div style="
                width: 42px;
                height: 42px;

                border-radius: 11px;

                background: #111827;
                color: white;

                display: flex;
                align-items: center;
                justify-content: center;

                font-size: 22px;
                font-weight: 800;
            ">
                F
            </div>

            <div>

                <div style="
                    font-size: 23px;
                    font-weight: 800;

                    color: #111827;

                    line-height: 1.1;

                    letter-spacing: -0.5px;
                ">
                    FinRAG
                </div>

                <div style="
                    font-size: 11px;
                    color: #6b7280;

                    margin-top: 3px;

                    letter-spacing: 0.4px;
                ">
                    FINANCIAL INTELLIGENCE
                </div>

            </div>

        </div>


        <!-- Header right -->

        <div style="
            margin-left: auto;

            display: flex;
            align-items: center;

            gap: 22px;

            font-size: 14px;
            color: #4b5563;
        ">

            <div style="
                display: flex;
                align-items: center;
                gap: 7px;
            ">

                <span style="
                    width: 8px;
                    height: 8px;

                    border-radius: 50%;

                    background: #16a34a;

                    display: inline-block;

                    box-shadow:
                        0 0 0 3px rgba(22,163,74,0.10);
                "></span>

                RAG System Online

            </div>

            <div>
                SEC 10-K Intelligence
            </div>

        </div>

    </div>
    """
)


# ============================================================
# HERO SECTION
# ============================================================

st.html(
    """
    <div style="
        text-align: center;

        padding-top: 20px;

        margin-bottom: 38px;
    ">

        <div style="
            display: inline-block;

            padding: 6px 14px;

            border-radius: 20px;

            background: #eef2ff;

            color: #4338ca;

            font-size: 13px;

            font-weight: 700;

            margin-bottom: 14px;
        ">
            📊 AI-Powered Financial Research
        </div>


        <div style="
            font-size: 40px;

            line-height: 1.15;

            font-weight: 800;

            color: #111827;

            letter-spacing: -1.4px;

            margin-bottom: 12px;
        ">
            Financial Document Intelligence
        </div>


        <div style="
            max-width: 720px;

            margin: 0 auto;

            color: #6b7280;

            font-size: 18px;

            line-height: 1.6;
        ">
            Ask questions about SEC 10-K filings and get
            grounded answers backed by relevant financial
            documents.
        </div>


        <!-- Company Pills -->

        <div style="
            display: flex;

            justify-content: center;

            flex-wrap: wrap;

            gap: 9px;

            margin-top: 23px;
        ">

            <div style="
                background: white;

                border: 1px solid #e5e7eb;

                border-radius: 20px;

                padding: 7px 14px;

                font-size: 14px;

                color: #374151;
            ">
                🏦 JPMorgan Chase
            </div>


            <div style="
                background: white;

                border: 1px solid #e5e7eb;

                border-radius: 20px;

                padding: 7px 14px;

                font-size: 14px;

                color: #374151;
            ">
                🏦 Bank of America
            </div>


            <div style="
                background: white;

                border: 1px solid #e5e7eb;

                border-radius: 20px;

                padding: 7px 14px;

                font-size: 14px;

                color: #374151;
            ">
                🏦 Goldman Sachs
            </div>


            <div style="
                background: white;

                border: 1px solid #e5e7eb;

                border-radius: 20px;

                padding: 7px 14px;

                font-size: 14px;

                color: #374151;
            ">
                📄 2025 10-K
            </div>

        </div>

    </div>
    """
)


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ============================================================
# RENDER QUESTION
# ============================================================

def render_question(question):

    safe_question = html.escape(
        question
    )

    st.html(
        f"""
        <div style="
            background: white;

            border: 1px solid #e5e7eb;

            border-radius: 16px;

            padding: 21px 24px;

            margin-top: 22px;

            margin-bottom: 18px;

            box-shadow:
                0 4px 16px rgba(0,0,0,0.035);
        ">

            <div style="
                display: flex;

                align-items: center;

                gap: 9px;

                margin-bottom: 9px;
            ">

                <div style="
                    width: 29px;
                    height: 29px;

                    border-radius: 8px;

                    background: #f3f4f6;

                    display: flex;

                    align-items: center;

                    justify-content: center;

                    font-size: 14px;
                ">
                    ❓
                </div>


                <div style="
                    font-size: 12px;

                    font-weight: 800;

                    text-transform: uppercase;

                    letter-spacing: 0.8px;

                    color: #6b7280;
                ">
                    Your Question
                </div>

            </div>


            <div style="
                font-size: 19px;

                line-height: 1.55;

                font-weight: 600;

                color: #111827;
            ">
                {safe_question}
            </div>

        </div>
        """
    )


# ============================================================
# RENDER ANSWER HEADER
# ============================================================

def render_answer_header():

    st.html(
        """
        <div style="
            background: white;

            border: 1px solid #e5e7eb;

            border-bottom: none;

            border-radius: 16px 16px 0 0;

            padding: 22px 25px 14px;

            margin-top: 25px;
        ">

            <div style="
                display: flex;

                align-items: center;

                gap: 11px;
            ">

                <div style="
                    width: 37px;
                    height: 37px;

                    border-radius: 10px;

                    background: #111827;

                    color: white;

                    display: flex;

                    align-items: center;

                    justify-content: center;

                    font-size: 17px;
                ">
                    ✦
                </div>


                <div>

                    <div style="
                        font-size: 19px;

                        font-weight: 750;

                        color: #111827;
                    ">
                        FinRAG Analysis
                    </div>

                    <div style="
                        font-size: 13px;

                        color: #6b7280;

                        margin-top: 3px;
                    ">
                        Grounded in SEC 10-K documents
                    </div>

                </div>

            </div>

        </div>
        """
    )


# ============================================================
# RENDER ANSWER
# ============================================================

def render_answer(answer):

    st.markdown(
        answer
    )


# ============================================================
# RENDER SOURCES
# ============================================================

def render_sources(sources):

    if not sources:
        return


    with st.expander(
        f"📚 Supporting Sources ({len(sources)})"
    ):

        st.markdown(
            "**Evidence used to generate this answer**"
        )


        for source in sources:

            company = str(
                source.get(
                    "company",
                    "Unknown"
                )
            )

            year = str(
                source.get(
                    "year",
                    ""
                )
            )

            document = str(
                source.get(
                    "document",
                    "10-K"
                )
            )

            section = str(
                source.get(
                    "section",
                    "Unknown"
                )
            )

            page = str(
                source.get(
                    "page",
                    "Unknown"
                )
            )

            source_numbers = source.get(
                "source_numbers",
                []
            )

            references = ", ".join(
                f"Source {number}"
                for number in source_numbers
            )


            # ------------------------------------------------
            # Source card
            # ------------------------------------------------

            st.html(
                f"""
                <div style="
                    background: #fafbfc;

                    border: 1px solid #e5e7eb;

                    border-radius: 12px;

                    padding: 17px 18px;

                    margin-top: 12px;

                    min-height: 78px;
                ">

                    <div style="
                        font-size: 15px;

                        font-weight: 750;

                        color: #111827;
                    ">
                        {html.escape(company)}
                        — {html.escape(year)}
                        {html.escape(document)}
                    </div>


                    <div style="
                        font-size: 13px;

                        color: #6b7280;

                        margin-top: 6px;
                    ">
                        Section:
                        {html.escape(section)}

                        &nbsp;&nbsp;•&nbsp;&nbsp;

                        Page:
                        {html.escape(page)}
                    </div>


                    <div style="
                        font-size: 12px;

                        color: #9ca3af;

                        margin-top: 7px;
                    ">
                        Referenced as:
                        {html.escape(references)}
                    </div>

                </div>
                """
            )


            # ------------------------------------------------
            # SEC Link
            # ------------------------------------------------

            source_url = source.get(
                "source_url"
            )

            if source_url:

                st.link_button(
                    "↗ View SEC Filing",
                    source_url
                )


# ============================================================
# DISPLAY PREVIOUS CONVERSATION
# ============================================================

for message in st.session_state.messages:

    if message["role"] == "user":

        render_question(
            message["content"]
        )


    elif message["role"] == "assistant":

        render_answer_header()

        render_answer(
            message["content"]
        )

        render_sources(
            message.get(
                "sources",
                []
            )
        )


# ============================================================
# CHAT INPUT
# ============================================================

question = st.chat_input(
    "Ask a question about the financial filings..."
)


# ============================================================
# HANDLE NEW QUESTION
# ============================================================

if question:

    question = question.strip()


    if not question:

        st.warning(
            "Please enter a question."
        )

        st.stop()


    # --------------------------------------------------------
    # Save question
    # --------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": question
        }
    )


    # --------------------------------------------------------
    # Display question
    # --------------------------------------------------------

    render_question(
        question
    )


    # --------------------------------------------------------
    # API request
    # --------------------------------------------------------

    with st.spinner(
        "Analyzing financial documents..."
    ):

        try:

            response = requests.post(
                f"{API_URL}/query",

                json={
                    "question": question
                },

                timeout=120
            )


            # ------------------------------------------------
            # Validate response
            # ------------------------------------------------

            response.raise_for_status()


            result = response.json()


            answer = result.get(
                "answer",
                ""
            )

            sources = result.get(
                "sources",
                []
            )


            if not answer:

                raise ValueError(
                    "The API returned an empty answer."
                )


            # ------------------------------------------------
            # Display answer
            # ------------------------------------------------

            render_answer_header()

            render_answer(
                answer
            )


            # ------------------------------------------------
            # Display sources
            # ------------------------------------------------

            render_sources(
                sources
            )


            # ------------------------------------------------
            # Save response
            # ------------------------------------------------

            st.session_state.messages.append(
                {
                    "role": "assistant",

                    "content": answer,

                    "sources": sources
                }
            )


        # ----------------------------------------------------
        # Error handling
        # ----------------------------------------------------

        except requests.exceptions.ConnectionError:

            st.error(
                "Could not connect to the FinRAG API. "
                "Make sure FastAPI is running."
            )


        except requests.exceptions.Timeout:

            st.error(
                "The request took too long. "
                "Please try again."
            )


        except requests.exceptions.HTTPError as error:

            st.error(
                f"API error: {error}"
            )


        except ValueError as error:

            st.error(
                str(error)
            )


        except Exception as error:

            st.error(
                f"Something went wrong: {error}"
            )