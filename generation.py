import os
from groq import Groq

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "qwen/qwen3.6-27b"

client = Groq(api_key=GROQ_API_KEY)


def build_prompt(question: str, chunks: list[str]) -> tuple[str, str]:

    context = "\n\n---\n\n".join(chunks)

    system_prompt = (
        "You are a study assistant helping a student understand their course material. "
    "Using the context provided below, explain the answer in your own words, as if "
    "teaching the concept to the student — don't just repeat the context verbatim. "
    "You may reorganize, simplify, or add a helpful example, as long as everything "
    "you say is consistent with and grounded in the provided context. "
    "If the context doesn't contain enough information to answer, say so honestly — "
    "do not use outside knowledge to fill the gap."
    )

    user_prompt = f"Context:\n{context}\n\nQuestion: {question}"

    return system_prompt, user_prompt


def generate_answer(question: str, chunks: list[str]) -> str:

    system_prompt, user_prompt = build_prompt(question, chunks)

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        reasoning_effort="none",
        temperature=0.2,
    )

    return response.choices[0].message.content