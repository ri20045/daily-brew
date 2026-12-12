import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
model = os.environ["GEMINI_MODEL"]

resp = client.models.generate_content(model=model, contents="Say hello in 5 words.")
print(resp.text)
print("input tokens:", resp.usage_metadata.prompt_token_count)
print("output tokens:", resp.usage_metadata.candidates_token_count)