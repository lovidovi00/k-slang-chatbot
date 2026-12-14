"""Web page for the Korean slang chatbot.

Run it with:  streamlit run app.py
It uses the same chatbot_response() as main.py, so both give the same answers.
The look (colors, fonts, layout) comes from our Figma design and lives in style.css.
"""

from html import escape
from pathlib import Path

import streamlit as st

from chatbot import chatbot_response


# The design file sits next to this file
STYLE_FILE = Path(__file__).parent / "style.css"

# Words shown as quick buttons under the chat (all are in our slang CSV)
SUGGESTIONS = ["킹받네", "갑분싸", "억까", "별다줄"]


st.set_page_config(page_title="Sarangmal — Korean Slang Guide", page_icon="💬")


# 1. Load the design (style.css) into the page
css = STYLE_FILE.read_text(encoding="utf-8")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


# 2. Top of the page: logo bar and big title
st.markdown(
    """
    <div class="site-header">
        <div class="brand">
            <span class="brand-seal">사</span>
            <span class="brand-name">사랑말</span>
            <span class="brand-tag">K-SLANG GUIDE</span>
        </div>
        <div class="header-note"><span class="status-dot"></span>서울에서 배우는 지금의 한국어</div>
    </div>

    <div class="hero">
        <div class="eyebrow"><span></span>KOREAN, UNFILTERED</div>
        <h1>한국어의 <em>진짜</em> 뜻을<br>영어로 풀어드려요.</h1>
        <p>Type a Korean word (킹받네) or its pronunciation in English letters (kingbatne).<br>
        Answers come from our slang CSV and the Urimalsaem dictionary, in Korean and English.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


def show_message(role, text):
    """Draw one chat bubble. role is "user" or "assistant"."""

    # escape() stops the text from being read as HTML,
    # and <br> keeps the line breaks of the chatbot's answer
    safe_text = escape(text).replace("\n", "<br>")

    if role == "user":
        bubble = (
            f'<div class="message-row user-row">'
            f'<div class="user-bubble">{safe_text}</div>'
            f'<div class="user-avatar">나</div></div>'
        )
    else:
        bubble = (
            f'<div class="message-row">'
            f'<div class="mini-avatar">사</div>'
            f'<div class="bot-bubble">{safe_text}</div></div>'
        )

    st.markdown(bubble, unsafe_allow_html=True)


# 3. Keep the chat history while the page is open
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi, I'm Sarangmal! Enter any Korean slang you're curious about.\n"
                       "예: 킹받네, 갑분싸, worabel"
        }
    ]


# 4. The chat card: header, old messages, suggestion buttons
with st.container(key="chat_card"):

    st.markdown(
        """
        <div class="ornament"></div>
        <div class="chat-header">
            <div class="bot-identity">
                <div class="bot-avatar"><span>사</span><i></i></div>
                <div><strong>사랑말 · SARANGMAL</strong><small>Your Korean culture guide</small></div>
            </div>
            <div class="live-pill"><span></span>READY</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for message in st.session_state.messages:
        show_message(message["role"], message["content"])

    # A place for the new answer, so it appears above the buttons
    new_messages = st.container()

    # Suggestion buttons: clicking one asks about that word
    st.caption("이런 말은 어때요?")
    clicked_word = None
    columns = st.columns(len(SUGGESTIONS))

    for column, word in zip(columns, SUGGESTIONS):
        if column.button(word, use_container_width=True):
            clicked_word = word


# 5. Read the new word (typed or clicked) and answer it
user_input = st.chat_input("궁금한 한국 신조어를 입력하세요") or clicked_word

if user_input:

    st.session_state.messages.append({"role": "user", "content": user_input})

    with new_messages:
        show_message("user", user_input)

        with st.spinner("Searching..."):
            response = chatbot_response(user_input)

        show_message("assistant", response)

    st.session_state.messages.append({"role": "assistant", "content": response})


# 6. Bottom of the page
st.markdown(
    """
    <div class="site-footer">
        <span>SEOUL</span><div class="footer-line"></div>
        <p>말은 시대를 담고, 뜻은 사람을 잇습니다.</p>
        <div class="footer-line"></div><span>2026</span>
    </div>
    """,
    unsafe_allow_html=True,
)
