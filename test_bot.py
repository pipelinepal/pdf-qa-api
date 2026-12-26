import requests

refusal = ["not in", "does not", "doesn't", "not contain", "not mention"]

tests = [
    ("why is mars red", ["iron oxide"]),
    ("what makes mars look red", ["iron oxide"]),
    ("how long to cook pasta", ["ten minutes"]),
    ("what should i save when boiling pasta", ["pasta water"]),
    ("how long does a day on jupiter last", ["ten hours"]),
    ("how long does the moon take to orbit the earth", ["twenty seven", "27"]),
    ("who won the world cup", refusal),
    ("how many moons does jupiter have", refusal),
]

passed = 0

for question, phrases in tests:
    response = requests.post("http://127.0.0.1:8000/ask", json={"question": question}, timeout=120)
    answer = response.json().get("answer", "")

    if any(p.lower() in answer.lower() for p in phrases):
        print("PASS:", question)
        passed = passed + 1
    else:
        print("FAIL:", question)
        print("   Got:", answer)

print(passed, "of", len(tests), "passed")
