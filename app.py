import streamlit as st

from db import build
from nlp import CHOICES, SQL, Parser, build_sql, period, run_sql

st.set_page_config(page_title="ClariQuery")
build()

@st.cache_resource
def parser():
    return Parser()

st.title("ClariQuery")
st.caption("Roman Urdu mein apni dukaan ke data se sawal poochein")
st.markdown("Misalein: *is mahine sab se acha customer kon hai* / *aaj ki total sale* / *kya stock khatam ho raha hai*")

new = st.chat_input("Apna sawal likhein")
if new:
    st.session_state.q = new
    st.session_state.choice = None

q = st.session_state.get("q")
if q:
    st.chat_message("user").write(q)
    with st.chat_message("assistant"):
        intent, conf = parser().predict(q)
        if intent == "other":
            st.warning("Ye sawal samajh nahi aaya. Customer, product, sale ya stock ke bare mein poochein.")
        elif intent in CHOICES:
            st.write("Aap ka matlab kya hai?")
            for label, target in CHOICES[intent].items():
                if st.button(label):
                    st.session_state.choice = target
            intent = st.session_state.get("choice")
        if intent in SQL:
            sql = build_sql(intent, q)
            df = run_sql(sql)
            if intent != "low_stock":
                st.write(f"Muddat: **{period(q)[0]}**")
            if df.empty:
                st.info("Is muddat mein koi record nahi.")
            else:
                st.dataframe(df, hide_index=True)
                if len(df) > 1:
                    st.bar_chart(df.set_index(df.columns[0]))
            with st.expander("SQL aur model ki detail"):
                st.code(sql, language="sql")
                st.write(f"Intent: {intent}, model confidence: {conf:.2f}")
