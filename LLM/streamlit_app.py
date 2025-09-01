import streamlit as st

from config import settings
from services.openai_client import OpenAIChatClient
from agents.chatbot import BookChatbot
from rag.retriever import BookRetriever

st.set_page_config(page_title="Smart Librarian", page_icon="📚", layout="centered")

st.title("📚 Smart Librarian")

with st.sidebar:
    st.header("Filters")

    # Build theme list from your dataset
    theme_options = sorted(
        {"totalitarianism", "surveillance", "freedom vs control", "truth", "adventure", "courage", "friendship",
         "homecoming", "romance", "class", "prejudice", "personal growth", "racism", "justice", "empathy",
         "coming of age", "civilization", "science", "determinism", "politics", "power", "ecology", "prophecy",
         "politics", "oppression", "gender", "resistance", "identity", "rebellion", "found family", "power systems",
         "hope", "mythmaking", "identity", "knowledge", "resilience", "education", "family", "self-discovery",
         "freedom"})

    selected_themes = st.multiselect("Themes (optional)", theme_options)

    st.divider()
    st.subheader("Model")
    model_name = st.text_input("OpenAI chat model", value=settings.chat_model)

if "bot" not in st.session_state:
    llm = OpenAIChatClient(api_key=settings.openai_api_key, model=model_name)
    retriever = BookRetriever(path=settings.chroma_path, collection_name=settings.collection_name)
    st.session_state.bot = BookChatbot(llm=llm, retriever=retriever)
    st.session_state.history = []

if st.session_state.bot.llm.model != model_name:
    st.session_state.bot.llm.model = model_name

for idx, (role, content) in enumerate(st.session_state.history):
    with st.chat_message(role):
        if isinstance(content, dict):
            st.markdown(content["text"])
            img_bytes = content.get("image_bytes")
            if img_bytes:
                st.image(img_bytes, caption="Suggested Book Illustration")

            if role == "assistant":
                if st.button("🔊 Listen to recommendation", key=f"listen_hist_{idx}"):
                    audio_bytes = st.session_state.bot.synthesize_speech(content["text"])
                    if audio_bytes:
                        st.audio(audio_bytes, format="audio/mp3")
                    else:
                        st.info("Audio generation failed.")
        else:
            st.markdown(content)

prompt = st.chat_input("Tell me what kind of book you are looking for…")
if prompt:
    st.session_state.history.append(("user", prompt))
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Searching through the library…"):
            try:
                answer, image_bytes = st.session_state.bot.ask(
                    user_query=prompt,
                    themes=selected_themes or None
                )
            except Exception as e:
                answer, image_bytes = f"Oops, an error occurred: `{e}`", None

            st.markdown(answer)
            if image_bytes:
                st.image(image_bytes, caption="Suggested Book Illustration")

            if st.button("🔊 Listen to recommendation", key=f"listen_current_{len(st.session_state.history)}"):
                audio_bytes = st.session_state.bot.synthesize_speech(answer)
                if audio_bytes:
                    st.audio(audio_bytes, format="audio/mp3")
                else:
                    st.info("Audio generation failed.")

    st.session_state.history.append(("assistant", {"text": answer, "image_bytes": image_bytes}))
