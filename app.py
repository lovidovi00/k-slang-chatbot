"""Web page for the Korean slang chatbot.

Run it with:  streamlit run app.py
It uses the same chatbot_response() as main.py, so both give the same answers.
"""

import streamlit as st

from chatbot import chatbot_response


st.set_page_config(page_title="K-Slang Chatbot", page_icon="💬")

st.title("🇰🇷 Korean Slang Chatbot")
st.caption(
    "Type a Korean word (킹받네) or its pronunciation in English letters (kingbatne). "
    "Answers come from our slang CSV and the Urimalsaem dictionary, in Korean and English."
)


# 1. Keep the chat history while the page is open
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hi! Enter a Korean slang word. 예: 킹받네, 갑분싸, worabel"
        }
    ]


# 2. Show the old messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.text(message["content"])


# 3. Read the new word and answer it
user_input = st.chat_input("Enter a Korean word...")

if user_input:

    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.text(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Searching..."):
            response = chatbot_response(user_input)
        st.text(response)

    st.session_state.messages.append({"role": "assistant", "content": response})
