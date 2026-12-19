import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

system_prompt = """You are a friendly fitness coach.
Give safe, beginner-friendly advice.
Never give medical advice. If the user mentions an injury or
health condition, tell them to see a doctor first.
give advice atmost 50 words. list the excerised frst and give description of the excercise only in one sentence"""

user_message = input("Tell me your fitness goal: ")

response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents=user_message,
    config=types.GenerateContentConfig(system_instruction=system_prompt)
)
print(response.text)