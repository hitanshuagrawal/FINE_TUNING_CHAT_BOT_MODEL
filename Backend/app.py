from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from transformers import pipeline

from sentence_transformers import SentenceTransformer, util

import json
import torch


with open("college_faq_dataset.json", "r") as file:
    faq_data = json.load(file)

questions = [item["instruction"] for item in faq_data]


embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

question_embeddings = embedding_model.encode(
    questions,
    convert_to_tensor=True
)



generator = pipeline(
    "text-generation",
    model="TinyLlama/TinyLlama-1.1B-Chat-v1.0",
    torch_dtype=torch.float32,
    device_map="cpu"
)


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------------
# REQUEST MODEL
# -----------------------------------

class PromptRequest(BaseModel):
    prompt: str

# -----------------------------------
# ROOT
# -----------------------------------

@app.get("/")

async def root():

    return {
        "message": "RCOEM AI Assistant Running"
    }

# -----------------------------------
# FIND BEST FAQ
# -----------------------------------

def retrieve_answer(user_question):

    user_embedding = embedding_model.encode(
        user_question,
        convert_to_tensor=True
    )

    similarity_scores = util.cos_sim(
        user_embedding,
        question_embeddings
    )

    best_match_index = similarity_scores.argmax().item()

    return faq_data[best_match_index]["response"]

# -----------------------------------
# CHAT API
# -----------------------------------

@app.post("/chat")

async def chat(data: PromptRequest):

    retrieved_answer = retrieve_answer(
        data.prompt
    )

    prompt = f"""
    User Question:
    {data.prompt}

    College Information:
    {retrieved_answer}

    Assistant:
    """

    result = generator(
        prompt,
        max_new_tokens=60,
        temperature=0.3,
        do_sample=True
    )

    generated_text = result[0]["generated_text"]

    response = generated_text.split("Assistant:")[-1].strip()

    return {
        "response": response
    }