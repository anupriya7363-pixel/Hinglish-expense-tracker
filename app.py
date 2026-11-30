import streamlit as st
from predict import predict_category
from streamlit_mic_recorder import speech_to_text

st.title("Hinglish Expense Tracker")
st.subheader("Expense category predict karo")

col_text, col_mic = st.columns([5, 1])

# Mic pehle render hota hai, taaki voice ka text text_input se pehle set ho sake
with col_mic:
    voice_text = speech_to_text(
        language="en-IN",
        start_prompt="🎤",
        stop_prompt="⏹️",
        just_once=True,
        key="stt",
    )

if voice_text:
    st.session_state["expense_text"] = voice_text

with col_text:
    user_input = st.text_input(
        "Expense likho ya bolo (Hinglish mein)",
        placeholder="jaise: Swiggy se biryani mangwayi 350 ki",
        key="expense_text",
    )

if st.button("Predict karo"):
    if user_input.strip():
        category = predict_category(user_input)
        st.success(f"Category: **{category}**")
    else:
        st.warning("Pehle kuch likho ya bolo.")

