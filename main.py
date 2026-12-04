import streamlit as st

from chat_mind import find_similar_paragraphs
from rag import stream_answer
from scraper import get_data

st.title("ISRO Chatbot")


@st.cache_resource
def load_data():
    return get_data()


ls, embeddings, model = load_data()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask me anything about all the ISRO Missions"):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    results = find_similar_paragraphs(
        prompt, ls, embeddings, model, top_k=3, threshold=0.35
    )

    with st.chat_message("assistant"):
        if results:
            reply = st.write_stream(
                stream_answer(prompt, [para for _, para in results])
            )
            with st.expander("Sources"):
                for score, para in results:
                    st.markdown(f"**Score {score:.2f}**\n\n{para}")
        else:
            reply = ("Sorry, I couldn't find anything relevant in my ISRO data. "
                     "Try rephrasing or ask about a specific mission.")
            st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})