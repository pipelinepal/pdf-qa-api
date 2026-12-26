import os
import json
import math
import time
import requests
from fastapi import FastAPI
from pydantic import BaseModel
from pypdf import PdfReader

with open("key.txt") as f:
    key = f.read().strip()

url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent"
embed_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-001:embedContent"
headers = {"x-goog-api-key": key, "Content-Type": "application/json"}

def post_with_retry(link, body, timeout=120):
    response = None
    for attempt in range(3):
        try:
            response = requests.post(link, headers=headers, json=body, timeout=timeout)
            if response.status_code == 200:
                return response
        except requests.exceptions.RequestException:
            pass
        time.sleep(5)
    return response

def embed(text):
    body = {"model": "models/gemini-embedding-001", "content": {"parts": [{"text": text}]}}
    response = post_with_retry(embed_url, body)
    return response.json()["embedding"]["values"]


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = math.sqrt(sum(x * x for x in a))
    size_b = math.sqrt(sum(x * x for x in b))
    return dot / (size_a * size_b)


# Load or build the saved chunks once, when the service starts
cache_file = "embeddings.json"

if os.path.exists(cache_file):
    with open(cache_file) as f:
        saved = json.load(f)
    chunks = [(item["file"], item["text"]) for item in saved]
    vectors = [item["vector"] for item in saved]
else:
    chunks = []
    for filename in os.listdir("pdfs"):
        if filename.endswith(".pdf"):
            reader = PdfReader("pdfs/" + filename)
            text = ""
            for page in reader.pages:
                text = text + (page.extract_text() or "")
            for start in range(0, len(text), 450):
                chunks.append((filename, text[start:start + 500]))
    vectors = [embed(chunk) for filename, chunk in chunks]
    saved = [{"file": fn, "text": ch, "vector": v} for (fn, ch), v in zip(chunks, vectors)]
    with open(cache_file, "w") as f:
        json.dump(saved, f)


app = FastAPI()


class Question(BaseModel):
    question: str


@app.get("/")
def home():
    return {"message": "PDF Q&A API is running"}


@app.post("/ask")
def ask(q: Question):
    question_numbers = embed(q.question)

    scored = []
    for (filename, chunk), vector in zip(chunks, vectors):
        scored.append((similarity(question_numbers, vector), filename, chunk))
    scored.sort(reverse=True)

    top_text = ""
    sources = []
    for score, filename, chunk in scored[:3]:
        top_text = top_text + "[Source: " + filename + "]\n" + chunk + "\n\n"
        if filename not in sources:
            sources.append(filename)

    prompt = "Answer using only this text. If the answer is not in it, say so.\n\nText:\n" + top_text + "\nQuestion: " + q.question
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    response = post_with_retry(url, body)

    if response is not None and response.status_code == 200:
        answer = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        return {"answer": answer, "sources": sources}
    status = response.status_code if response is not None else "no response"
    return {"error": "Google returned status " + str(status) + ". Try again in a minute."}
