# PDF Q&A API

A small FastAPI service that answers questions about PDFs, with sources, using AI.

## What it does
Other programs can send a question as JSON and get back an answer and the files it came from. It finds the most relevant parts of your PDFs by meaning (embeddings), then asks Gemini to answer using only those parts.

## How it works
1. On startup, reads the PDFs in the `pdfs` folder, cuts them into overlapping chunks, and saves their embeddings to `embeddings.json`
2. `POST /ask` takes `{"question": "..."}`
3. Finds the 3 chunks closest in meaning to the question
4. Sends only those to Gemini and returns `{"answer": ..., "sources": [...]}`

## How to run it
1. Install the libraries: `pip install fastapi uvicorn requests pypdf`
2. Get a free API key from Google AI Studio
3. Create a file called `key.txt` and paste your key in it (one line, nothing else)
4. Put your PDFs in a folder called `pdfs`
5. Run `uvicorn api:app --reload`
6. Open http://127.0.0.1:8000/docs to try it

Your API key stays in `key.txt` and is never written in the code.

## Tools used
Python, FastAPI, Uvicorn, Gemini API (generation and embeddings), pypdf, JSON
## Tests
With the API running, run `test_bot.py` to check the bot's answers. It asks several questions and checks that the answers are correct, including questions the PDFs can't answer, where the bot should refuse to guess.
