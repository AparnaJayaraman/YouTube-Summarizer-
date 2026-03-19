from transformers import pipeline

def summarize_text(text):
    summarizer = pipeline(
        "summarization",
        model="sshleifer/distilbart-cnn-12-6",
        device=0   # ✅ 0 = first GPU, -1 = CPU
    )



    # Chunk the transcript to fit model input size
    max_chunk = 1024
    chunks = [text[i:i+max_chunk] for i in range(0, len(text), max_chunk)]

    # Summarize each chunk
    summaries = []
    for chunk in chunks:
        summary = summarizer(chunk, max_length=200, min_length=80, do_sample=False)[0]['summary_text']
        summaries.append(summary)

    # Combine all chunk summaries into a coherent structure
    full_summary = "\n\n".join(f"📌 Part {i+1}:\n{summaries[i]}" for i in range(len(summaries)))

    return f"📄 Complete Structured Summary:\n\n{full_summary}"
