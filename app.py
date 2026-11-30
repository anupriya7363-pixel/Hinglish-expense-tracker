import streamlit as st

st.title("Hinglish Expense Tracker")
st.write("Hello! App got started.")

from predict import predict_category, preprocess

st.subheader("Expense category predict karo")

user_input = st.text_input("Expense likho (Hinglish mein)", placeholder="jaise: Swiggy se biryani mangwayi 350 ki")

if st.button("Predict karo"):
    if user_input.strip():
        category = predict_category(user_input)
        st.success(f"Category: **{category}**")
    else:
        st.warning("Pehle kuch likho.")

