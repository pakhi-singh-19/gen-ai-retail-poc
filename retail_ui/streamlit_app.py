import streamlit as st
import requests

API_URL = "http://localhost:8000/ask"  # replace with your API endpoint

st.set_page_config(page_title="Ecom Order Assistant", page_icon="🛒", layout="centered")
st.title("🛒 Ecom Order Assistant")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Function to format response nicely
def format_response(text: str) -> str:
    lines = text.split("\n")
    formatted_lines = []
    for line in lines:
        if line.startswith("Order ID:") or line.startswith("Product:") or line.startswith("Status:") or line.startswith("Expected Delivery:"):
            formatted_lines.append(f"**{line}**")  # bold order info
        else:
            formatted_lines.append(line)
    return "\n\n".join(formatted_lines)  # add spacing between lines

# Display chat history
for message in st.session_state["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if query := st.chat_input("Ask me about your order..."):
    # Add user message to history
    st.session_state["messages"].append({"role": "user", "content": query})

    with st.chat_message("user"):
        st.markdown(query)

    # Call FastAPI backend
    try:
        response = requests.get(API_URL, params={"query": query})
        if response.status_code == 200:
            raw_answer = response.json().get("response", "⚠️ No response from server")
            answer = format_response(raw_answer)
        else:
            answer = f"⚠️ Error: {response.status_code}"
    except Exception as e:
        answer = f"⚠️ API request failed: {e}"

    # Add assistant response to history
    st.session_state["messages"].append({"role": "assistant", "content": answer})

    with st.chat_message("assistant"):
        st.markdown(answer)
