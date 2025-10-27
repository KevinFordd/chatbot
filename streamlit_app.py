import streamlit as st
from openai import OpenAI, RateLimitError, APIError
import time

# Show title and description.
st.title("💬 Chatbot")
st.write(
    "This is a simple chatbot that uses OpenAI's GPT-4o-mini model to generate responses. "
    "To use this app, you need to provide an OpenAI API key, which you can get [here](https://platform.openai.com/account/api-keys). "
    "You can also learn how to build this app step by step by [following our tutorial](https://docs.streamlit.io/develop/tutorials/llms/build-conversational-apps)."
)

# Ask user for their OpenAI API key via `st.text_input`.
openai_api_key = st.text_input("OpenAI API Key", type="password")
if not openai_api_key:
    st.info("Please add your OpenAI API key to continue.", icon="🗝️")
else:

    # Create an OpenAI client.
    client = OpenAI(api_key=openai_api_key)

    # Create a session state variable to store the chat messages.
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display existing chat messages.
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input field.
    if prompt := st.chat_input("What is up?"):

        # Store and display the user's message.
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # --- 🔧 Updated section: with retry + error handling ---
        max_retries = 5
        for attempt in range(max_retries):
            try:
                stream = client.chat.completions.create(
                    # 🧠 Change the model here:
                    model="gpt-4o-mini",
                    messages=[
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.messages
                    ],
                    stream=True,
                )
                break  # ✅ success, exit retry loop

            except RateLimitError:
                wait_time = 2 ** attempt
                st.warning(f"⚠️ Rate limit reached. Retrying in {wait_time} seconds...", icon="⏳")
                time.sleep(wait_time)
            except APIError as e:
                st.error(f"OpenAI API error: {e}")
                st.stop()
        else:
            st.error("❌ Failed after several retries. Please try again later.")
            st.stop()
        # --- 🔧 End of update ---

        # Stream the response to the chat and store it.
        with st.chat_message("assistant"):
            response = st.write_stream(stream)
        st.session_state.messages.append({"role": "assistant", "content": response})
