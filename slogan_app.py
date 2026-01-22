import streamlit as st
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. Load Environment Variables (optional, if you have a .env file)
load_dotenv()

# 2. App Page Configuration
st.set_page_config(
    page_title="✨ AI Slogan Generator",
    page_icon="📢",
    layout="centered"
)

# 3. Sidebar: Settings & API Key
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Get API Key from environment or user input
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        api_key = st.text_input("Enter Groq API Key:", type="password")

    # Model Selection (Updated with active models)
    model = st.selectbox(
        "Choose Model:",
        ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768"]
    )

    # Style of Slogan
    slogan_style = st.radio(
        "Slogan Style:",
        ["Catchy & Fun", "Professional & Corporate", "Short & Punchy", "Rhyming"]
    )

    st.markdown("---")
    st.info("💡 Tip: Try entering a product name like 'Coffee' or a theme like 'Eco-friendly shoes'.")

# 4. Main Interface
st.title("📢 AI Slogan Generator")
st.subheader("Turn your ideas into catchy brand messages instantly.")

# 5. Chat History Setup
if "history" not in st.session_state:
    st.session_state["history"] = []

# Display Chat History
for msg in st.session_state["history"]:
    st.chat_message(msg["role"]).write(msg["content"])

# 6. Core Logic: Generate Slogan
if user_input := st.chat_input("Enter your product or brand name..."):
    
    if not api_key:
        st.error("⚠️ Please enter your Groq API Key in the sidebar.")
        st.stop()

    # Display User Message
    st.chat_message("user").write(user_input)
    st.session_state["history"].append({"role": "user", "content": user_input})

    # 
    
    try:
        # Initialize Groq Chat Model
        llm = ChatGroq(
            groq_api_key=api_key,
            model_name=model,
            temperature=0.8  # Higher temperature for more creativity
        )

        # Define the Slogan-Specific Prompt
        # We use a template to force the AI to behave like a marketing expert
        prompt_template = ChatPromptTemplate.from_messages([
            ("system", f"You are a world-class Marketing Copywriter. "
                       f"Your goal is to generate 3 distinct {slogan_style} slogans for the user's input. "
                       "Output ONLY the slogans in a bulleted list. Do not add conversational filler."),
            ("user", "{topic}")
        ])

        # Create the Chain
        chain = prompt_template | llm | StrOutputParser()

        # Generate Response
        with st.chat_message("assistant"):
            with st.spinner("Brainstorming ideas..."):
                response = chain.invoke({"topic": user_input})
                st.markdown(response)
        
        # Save Assistant Response
        st.session_state["history"].append({"role": "assistant", "content": response})

    except Exception as e:
        st.error(f"An error occurred: {e}")