import os
import re
import json
import base64
import random
import hashlib
import pymupdf
import streamlit as st
from rank_bm25 import BM25Okapi
from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # loads the API key from .env
MODEL = os.getenv("MODEL", "qwen/qwen3.8-27b")
TEXT_MODEL = "openai/gpt-oss-120b"  # for questions, quiz, summary
MAX_PAGES = 3  # change to 61 to read more pages


# ---------- talk to the model ----------
def llm(content, system="You are a helpful study assistant."):
    client = Groq(max_retries=6)  # retries if rate limited
    is_image = isinstance(content, list)  # pages are sent as a list
    r = client.chat.completions.create(
        model=MODEL if is_image else TEXT_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": content},
        ],
        temperature=0.2,
        max_completion_tokens=900,
        reasoning_effort="none" if is_image else "low",
    )
    text = r.choices[0].message.content or ""
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


# ---------- read the PDF ----------
def read_page(page):
    text = page.get_text().strip()
    # typed page: take the text directly
    if len(text) > 100 and not page.get_images() and len(page.get_drawings()) < 20:
        return text
    # handwritten or image page: send a picture of it to the model
    zoom = min(2, 1600 / max(page.rect.width, page.rect.height))
    jpg = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).tobytes("jpeg")
    url = "data:image/jpeg;base64," + base64.b64encode(jpg).decode()
    return llm([
        {"type": "text", "text": "Transcribe all text on this page, including "
         "handwriting. Describe any diagrams. Write [unclear] instead of guessing."},
        {"type": "image_url", "image_url": {"url": url}},
    ])


# ---------- RAG: find the relevant pages ----------
def find_pages(pages, question, k=3):
    words = lambda t: re.findall(r"\w+", t.lower())
    scores = BM25Okapi([words(p) for p in pages]).get_scores(words(question))
    best = sorted(range(len(pages)), key=lambda i: -scores[i])[:k]
    return "\n\n".join(f"[Page {i + 1}]\n{pages[i]}" for i in sorted(best))


# ---------- summary and quiz ----------
def batches(pages, size=4000):
    out, cur = [], ""
    for n, p in enumerate(pages, 1):
        if cur and len(cur) + len(p) > size:
            out.append(cur)
            cur = ""
        cur += f"[Page {n}]\n{p}\n\n"
    return out + [cur]


def summarize(pages):
    return "\n\n".join(
        llm(f"Summarize these notes in short bullet points, under 250 words.\n\n{b}")
        for b in batches(pages)
    )


def quiz(pages):
    # pick 5 random pages, so each quiz is different
    picked = sorted(random.sample(range(len(pages)), min(5, len(pages))))
    notes = "\n\n".join(f"[Page {i + 1}]\n{pages[i][:2400]}" for i in picked)
    # remember these pages, to check the answers later
    st.session_state.quiz_notes = notes
    return llm(
        "Make 5 multiple-choice questions from these notes. Put each option "
        "a), b), c), d) on its own line as a markdown list. Do not show "
        f"the answers. Ask me to reply like 1-a, 2-b.\n\nNOTES:\n{notes}"
    )


# ---------- screen ----------
st.title("📚 Notes Agent")
pdf = st.file_uploader("Upload your notes (PDF)", type="pdf")

if pdf:
    data = pdf.getvalue()
    cache = hashlib.md5(data).hexdigest() + ".json"  # saved pages
    pages = []
    if os.path.exists(cache):
        with open(cache) as f:
            pages = json.load(f)

    doc = pymupdf.open(stream=data, filetype="pdf")
    for i in range(len(pages), min(len(doc), MAX_PAGES)):
        with st.spinner(f"Reading page {i + 1}..."):
            pages.append(read_page(doc[i]))
        with open(cache, "w") as f:
            json.dump(pages, f)

    st.success(f"{len(pages)} pages ready")

    if st.session_state.get("file") != cache:  # new PDF, new chat
        st.session_state.file = cache
        st.session_state.chat = []
        st.session_state.quiz_notes = ""
    chat = st.session_state.chat

    for m in chat:
        st.chat_message(m["role"]).write(m["content"])

    question = st.chat_input("Ask a question, or type 'summarize' or 'quiz'")
    if question:
        st.chat_message("user").write(question)
        last = chat[-1]["content"] if chat else ""
        with st.spinner("Thinking..."):
            if "summar" in question.lower():
                # save the summary, so the next time is instant
                saved = f"{cache}-{len(pages)}-summary.txt"
                if os.path.exists(saved):
                    with open(saved) as f:
                        reply = f.read()
                else:
                    reply = summarize(pages)
                    with open(saved, "w") as f:
                        f.write(reply)
            elif "quiz" in question.lower():
                reply = quiz(pages)
            else:
                # quiz answers look like 1-a, 2-b
                if re.match(r"\s*1\s*-\s*[a-dA-D]", question):
                    notes = st.session_state.get("quiz_notes", "")
                else:
                    notes = find_pages(pages, question + " " + last)
                reply = llm(
                    f"NOTES:\n{notes}\n\nYOUR LAST MESSAGE:\n{last}\n\nSTUDENT:\n{question}",
                    "Answer only from the notes and mention the page number. "
                    "If the answer is not in the notes, say so. "
                    "If the student is answering your quiz, check each answer.",
                )
        st.chat_message("assistant").write(reply)
        chat.append({"role": "user", "content": question})
        chat.append({"role": "assistant", "content": reply})