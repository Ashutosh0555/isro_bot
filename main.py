import streamlit as st

from chat_mind import find_similar_paragraphs
from rag import llm_configured, stream_answer
from scraper import get_data

st.title("ISRO Chatbot")
if not llm_configured():
    st.caption("Search-only mode: showing the closest passages from MOSDAC. "
               "The full version generates answers with a local Llama model.")


@st.cache_resource
def load_data():
    return get_data()


ls, embeddings, model = load_data()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask me anything about ISRO missions"):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    results = find_similar_paragraphs(
        prompt, ls, embeddings, model, top_k=3, threshold=0.30
    )

    with st.chat_message("assistant"):
        if results and llm_configured():
            reply = st.write_stream(
                stream_answer(prompt, [para for _, para in results])
            )
            with st.expander("Sources"):
                for score, para in results:
                    st.markdown(f"**Score {score:.2f}**\n\n{para}")
        elif results:
            best_score, best_para = results[0]
            reply = f"**Best match (score {best_score:.2f})**\n\n{best_para}"
            st.markdown(reply)
            if len(results) > 1:
                with st.expander("Other related passages"):
                    for score, para in results[1:]:
                        st.markdown(f"**Score {score:.2f}**\n\n{para}")
        else:
            reply = ("Sorry, I couldn't find anything relevant in my ISRO data. "
                     "Try rephrasing or ask about a specific mission.")
            st.markdown(reply)
    st.session_state.messages.append({"role": "assistant", "content": reply})