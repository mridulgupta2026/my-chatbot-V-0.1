import streamlit as st
from groq import Groq

# Page setup
st.set_page_config(page_title="AI Chatbot", page_icon="🤖")
st.title("🤖 AI Chatbot")

# API key — streamlit secrets se
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# History yaad rakhne ke liye
if "history" not in st.session_state:
    st.session_state.history = [
        {
            "role": "system",
            "content": "You are a helpful and friendly assistant. Reply in English. Remember everything the user tells you."
        }
    ]

# Purane messages dikhao
for msg in st.session_state.history:
    if msg["role"] == "user":
        with st.chat_message("user"):
            st.write(msg["content"])
    elif msg["role"] == "assistant":
        with st.chat_message("assistant"):
            st.write(msg["content"])

# User input
sawaal = st.chat_input("Type your message...")

if sawaal:
    # User message dikhao
    with st.chat_message("user"):
        st.write(sawaal)

    # History mein add karo
    st.session_state.history.append({
        "role": "user",
        "content": sawaal
    })

    # Groq se jawab lo
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=st.session_state.history,
                    max_tokens=500
                )
                bot_reply = response.choices[0].message.content
                st.write(bot_reply)

                # History mein save karo
                st.session_state.history.append({
                    "role": "assistant",
                    "content": bot_reply
                })
            except Exception as e:
                st.error(f"Error: {str(e)}")

# Reset button
if st.button("🔄 Reset Chat"):
    st.session_state.history = [
        {
            "role": "system",
            "content": "You are a helpful and friendly assistant. Reply in English. Remember everything the user tells you."
        }
    ]
    st.rerun()