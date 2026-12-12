# Daily Brew – Brew Buddy Assignment

## About the Project
This is a take-home assignment where I have to improve the Brew Buddy support chatbot. The main goal is to reduce the cost of API calls while making sure the chatbot still gives correct and useful answers.

I need to compare the existing version with my improved version and show the difference using actual results.

## Project Structure
- `kb/` – Contains small text files with the chatbot's knowledge base information.
- `eval/` – Contains 15 questions for testing and an expected answers file to understand what a good response should include.
- `baseline.py` – The original code that sends the complete knowledge base to the LLM for every question. I should keep this file unchanged.
- `mine.py` – My improved implementation, where I can add retrieval or other techniques to reduce unnecessary token usage.

## How to Run the Project
1. Create a virtual environment using `python3 -m venv .venv`.
2. Activate the environment.
3. Install the required packages using `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and add my Gemini API key and model name.
5. Run `python baseline.py` to test the original version.
6. Run `python mine.py` to test my improved version.

## Important Things to Keep in Mind
- Use Python 3.11.
- Keep the code simple, readable, and properly organized.
- Use small functions wherever possible and add comments when needed.
- The `call_llm` function should always return three values: response text, input tokens, and output tokens.
- Use the actual token counts returned by the Gemini API instead of estimating them.

## Things I Should Avoid
- Never hardcode or expose my API key.
- Never upload the `.env` file to GitHub.
- Don't modify the knowledge base or expected answers just to get better results.
- Don't change the overall structure of `baseline.py`. I should keep the original implementation and make improvements separately in `mine.py`.