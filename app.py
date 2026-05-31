import streamlit as st
from groq import Groq
from tavily import TavilyClient

# Page setup
st.set_page_config(page_title="AI Chatbot", page_icon="🤖")
st.title("🤖 AI Chatbot")
st.caption("Real-time internet access ke saath!")

# API clients
groq_client = Groq(api_key=st.secrets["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"])
tavily_client = TavilyClient(api_key=st.secrets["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"])

# History
if "history" not in st.session_state:
    st.session_state.history = [
        {
            "role": "system",
            "content": """You are a helpful and friendly AI assistant.
Reply in English. Remember everything the user tells you.
When you are given search results, use them to answer accurately.
Always mention if information is from a web search."""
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
    with st.chat_message("user"):
        st.write(sawaal)

    st.session_state.history.append({
        "role": "user",
        "content": sawaal
    })

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Keywords jo internet search trigger karein
                search_keywords = [
                    "latest", "current", "today", "news", "2024", "2025", "2026",
                    "price", "score", "weather", "who is", "what is", "abhi",
                    "aaj", "recent", "update", "live"
                ]

                # Check karo — search chahiye ya nahi
                needs_search = any(
                    word in sawaal.lower() for word in search_keywords
                )

                if needs_search:
                    # Internet se search karo
                    with st.status("🔍 Searching internet...", expanded=False):
                        search_results = tavily_client.search(
                            query=sawaal,
                            max_results=3
                        )

                        # Results nikalo
                        web_info = ""
                        for r in search_results.get("results", []):
                            web_info += f"- {r['title']}: {r['content'][:200]}\n"

                    # Search results history mein add karo
                    search_msg = f"""User asked: {sawaal}

Web search results:
{web_info}

Answer based on these results."""

                    messages_with_search = st.session_state.history[:-1] + [
                        {"role": "user", "content": search_msg}
                    ]

                    response = groq_client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=messages_with_search,
                        max_tokens=600
                    )
                else:
                    # Normal jawab — no search
                    response = groq_client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=st.session_state.history,
                        max_tokens=500
                    )

                bot_reply = response.choices[0].message.content
                st.write(bot_reply)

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
            "content": "You are a helpful assistant. Reply in English. Remember everything."
        }
    ]
    st.rerun()
