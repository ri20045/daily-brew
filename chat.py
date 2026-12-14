# chat.py: type questions and see Brew Buddy's reply, route and retrieved entries
import mine

print("Brew Buddy test chat. Type 'quit' to stop.\n")
while True:
    q = input("You: ").strip()
    if q.lower() in ("quit", "exit", ""):
        break
    r = mine.answer(q)
    print(f"Bot: {r['answer']}")
    print(f"     [route={r['route']} | retrieved={r['retrieved']} | "
          f"tokens in/out={r['input_tokens']}/{r['output_tokens']}]\n")