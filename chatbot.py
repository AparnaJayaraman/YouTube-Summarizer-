from sentence_transformers import SentenceTransformer, util
from transformers import pipeline
import torch

# Load models once
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
qa_pipeline = pipeline("question-answering", model="distilbert-base-cased-distilled-squad")

# Split transcript into chunks
def build_context_chunks(text, max_chunk_size=500):
    words = text.split()
    return [' '.join(words[i:i+max_chunk_size]) for i in range(0, len(words), max_chunk_size)]

# Choose the most relevant chunk for a given question
def get_relevant_chunk(question, chunks):
    question_embedding = embedding_model.encode(question, convert_to_tensor=True)
    chunk_embeddings = embedding_model.encode(chunks, convert_to_tensor=True)
    similarities = util.cos_sim(question_embedding, chunk_embeddings)
    best_chunk_index = torch.argmax(similarities).item()
    return chunks[best_chunk_index]

# Final answer function
def answer_question(transcript_text, question):
    chunks = build_context_chunks(transcript_text)
    best_chunk = get_relevant_chunk(question, chunks)
    result = qa_pipeline(question=question, context=best_chunk)
    return result['answer']
