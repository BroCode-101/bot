import streamlit as st
from db import init_db, save_messages, delete_user_messages, get_user_messages, export_user_messages_to_csv
from functions import parse_expense
from monthly_report import generate_monthly_report

init_db()

st.title("Expense Tracker Chatbot")

if "messages" not in st.session_state:
    st.session_state.messages = []


def add_message(sender, text):
    st.session_state.messages.append({"sender": sender, "text": text})


def render_last_message():
    last = st.session_state.messages[-1]
    st.chat_message(last["sender"]).markdown(last["text"])


for m in st.session_state.messages:
    st.chat_message(m["sender"]).markdown(m["text"])


prompt = st.chat_input("Type your expense or command")

if prompt:
    add_message("user", prompt)
    st.chat_message("user").markdown(prompt)

    user_id = 1
    text = prompt.lower()

    if text == "/delete":
        delete_user_messages(user_id)
        add_message("assistant", "Your expenses are deleted.")
        render_last_message()

    elif text == "/list":
        rows = get_user_messages(user_id)
        if not rows:
            add_message("assistant", "No expenses found.")
        else:
            output = ""
            for item in rows:
                output += f"**{item['category']}** - ₹{item['amount']} ({item['timestamp']})\n"

            add_message("assistant", output)

        render_last_message()

    elif text == "/export":
        file_path = export_user_messages_to_csv(user_id)
        add_message("assistant", "Your CSV file is ready below:")
        render_last_message()

        with open(file_path, "rb") as f:
            st.download_button(
                label="Download CSV",
                data=f,
                file_name="expenses.csv",
                mime="text/csv"
            )
    elif text == "/generate_monthly_report":
        result = generate_monthly_report()
        add_message('assistant',result)
        render_last_message()
    
    else:
        category, amount, error = parse_expense(prompt)
        if error:
            add_message("assistant", error)
        else:
            save_messages(user_id, category, amount)
            add_message("assistant", "Expense saved.")

        render_last_message()
