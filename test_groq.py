
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model_name = os.getenv("GROQ_MODEL")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing in .env")

llm = ChatGroq(
    model=model_name,
    temperature=0
)

response = llm.invoke(
    "Explain what an AI shopping assistant does in two sentences."
)

print("Groq connection successful!")
print(response.content)
