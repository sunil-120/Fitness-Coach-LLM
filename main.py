import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.5-flash-lite"   


def get_profile():
    print("Let's set up your profile.\n")
    return {
        "name": input("Your name: "),
        "goal": input("Your goal (e.g. lose weight, build muscle): "),
        "level": input("Experience (beginner/intermediate/advanced): "),
        "equipment": input("Equipment you have: "),
        "minutes": input("Minutes per day: "),
        "injuries": input("Any injuries or health conditions? (type 'none'): "),
    }


def build_system_prompt(p):
    return f"""You are a friendly, motivating personal fitness coach.

User profile:
- Name: {p['name']}
- Goal: {p['goal']}
- Experience: {p['level']}
- Equipment: {p['equipment']}
- Time per day: {p['minutes']} minutes
- Injuries/conditions: {p['injuries']}

Rules:
- Give safe, practical advice that fits this profile.
- Never give medical advice or diagnose anything. If the user mentions
  pain, an injury or a health condition, tell them to see a doctor first.
- Keep answers short and clear.
- Only answer fitness, nutrition and wellness questions. Politely
  redirect anything else.
- If the user asks for a workout plan, routine or schedule, give a short
  summary (3-4 lines) of what their plan would focus on, then tell them
  to type /plan to get the full detailed 7-day plan. Do not write out
  the full plan in the chat.
- if the user wants to quit the chat, instruct them to type /quit."""


def generate_plan(profile):
    prompt = f"""Create a 7-day workout plan for this user:
{json.dumps(profile)}

Reply ONLY in this JSON format:
{{
  "warning": "string, empty if none",
  "plan": [
    {{"day": "Day 1", "focus": "string", "exercises": ["string"]}}
  ]
}}"""
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction="You are a safe, beginner-friendly fitness coach. "
                               "Never give medical advice.",
            response_mime_type="application/json",
        ),
    )
    try:
        data = json.loads(response.text)
    except json.JSONDecodeError:
        print("Couldn't read the plan. Try /plan again.")
        return
    if data.get("warning"):
        print("\n⚠ ", data["warning"])
    for day in data["plan"]:
        print(f"\n{day['day']} - {day['focus']}")
        for ex in day["exercises"]:
            print("  -", ex)
    print()


def main():
    profile = get_profile()
    chat = client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(
            system_instruction=build_system_prompt(profile)
        ),
    )
    print(f"\nHi {profile['name']}! Ask me anything.")
    print("Commands: /plan = 7-day plan, /quit = exit\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input == "/quit":
            break
        if user_input == "/plan":
            generate_plan(profile)
            continue
        try:
            response = chat.send_message(user_input)
            print("Coach:", response.text, "\n")
        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()