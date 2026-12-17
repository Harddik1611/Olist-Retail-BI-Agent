
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


# ==========================================
# GROQ CONFIGURATION
# ==========================================

def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing from .env"
        )

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    temperature = float(
        os.getenv("GROQ_TEMPERATURE", "0")
    )

    llm = ChatGroq(
        model=model,
        temperature=temperature,
        api_key=api_key
    )

    return llm


# ==========================================
# GENERATE LLM RESPONSE
# ==========================================

def generate_response(prompt, system_prompt=None):

    llm = get_llm()

    if system_prompt is None:
        system_prompt = (
            "You are an expert Data Analyst "
            "and Business Intelligence Assistant."
        )

    response = llm.invoke([
        ("system", system_prompt),
        ("human", prompt)
    ])

    return response.content


# ==========================================
# TEST LLM
# ==========================================

def test_llm():

    print("Testing Groq LLM connection...")

    llm = get_llm()

    response = llm.invoke(
        "Explain what a data warehouse is in two sentences."
    )

    print("\nLLM RESPONSE:")
    print(response.content)

    print("\nGroq connection successful!")


if __name__ == "__main__":
    test_llm()
