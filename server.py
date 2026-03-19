# server.py
from flask import Flask, request, jsonify, render_template
import re
from collections import Counter

# --- External modules you already have ---
try:
    from whisper_transcriber import transcribe_youtube_video
except Exception:
    def transcribe_youtube_video(url: str) -> str:
        return "This is a fallback transcript. Replace with your Whisper output."

try:
    from summarizer import summarize_text
except Exception:
    def summarize_text(text: str) -> str:
        return text[:400] + ("..." if len(text) > 400 else "")

try:
    from chatbot import answer_question
except Exception:
    def answer_question(context: str, question: str) -> str:
        sents = re.split(r'(?<=[.?!])\s+', context.strip())
        q = question.lower()
        best = max(sents or [""], key=lambda s: sum(w in s.lower() for w in q.split()))
        return best or "Sorry, I couldn't find an answer."

# ✅ Import video suggestion helpers
from yt_suggestor import (
    youtube_related,
    extract_video_id,
    extract_keywords_from_text,
    youtube_search_by_query
)

# ✅ Create Flask app FIRST
app = Flask(__name__)

# ---------------------------
# Flashcards utils (cloze)
# ---------------------------
STOPWORDS = set("""
a an the and or but if then else when while of in on at to for from up down out over under into with without
is are was were be being been am do does did done have has had having it its it's you your yours me my mine we our ours
this that these those there here they them their theirs he his him she her hers as by about not no nor so too very just
can could would should will shall may might must also more most some any many few every each other another same
""".split())

def split_sentences(text: str):
    raw = re.split(r'(?<=[.?!])\s+', (text or "").strip())
    return [s.strip() for s in raw if len(s.strip().split()) >= 6]

def pick_keyword(sentence: str):
    tokens = re.findall(r"[A-Za-z][A-Za-z\-']+", sentence)
    cand = [t for t in tokens if t.lower() not in STOPWORDS and len(t) > 3]
    if not cand:
        return None
    counts = Counter([c.lower() for c in cand])
    cand.sort(key=lambda w: (len(w), -counts[w.lower()]), reverse=True)
    return cand[0]

def make_cloze(sentence: str):
    kw = pick_keyword(sentence)
    if not kw:
        return None
    pattern = re.compile(re.escape(kw), re.IGNORECASE)
    cloze = pattern.sub("_____", sentence, count=1)
    return {"question": cloze, "answer": kw}

def generate_flashcards(transcript, max_cards=12):
    sents = split_sentences(transcript or "")

    def score_sentence(s):
        tokens = re.findall(r"[A-Za-z][A-Za-z\-']+", s)
        non_stop = [t for t in tokens if t.lower() not in STOPWORDS]
        length_score = 0.5 if len(non_stop) < 4 else 1.0
        keyword_boost = 1.2 if any(k in s.lower() for k in ["why", "how", "important", "cause", "effect", "result"]) else 1.0
        density_score = len(non_stop) / max(len(tokens), 1)
        return (density_score * length_score * keyword_boost, s)

    ranked = sorted(sents, key=lambda s: score_sentence(s)[0], reverse=True)

    cards, used_answers = [], set()
    for s in ranked:
        qa = make_cloze(s)
        if not qa:
            continue
        ans_key = qa["answer"].lower()
        if ans_key in used_answers:
            continue
        used_answers.add(ans_key)
        cards.append(qa)
        if len(cards) >= max_cards:
            break
    return cards

# ---------------------------
# Routes
# ---------------------------

@app.route("/")
def index():
    return render_template("index.html")

# Step 1: transcript + summary
@app.route("/process", methods=["POST"])
def process():
    data = request.get_json(force=True) or {}
    url = data.get("url", "")
    transcript = transcribe_youtube_video(url)
    summary = summarize_text(transcript)
    return jsonify({"transcript": transcript, "summary": summary})

# Step 2: Q&A
@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json(force=True) or {}
    transcript = data.get("transcript", "")
    question = data.get("question", "")
    answer = answer_question(transcript, question)
    return jsonify({"answer": answer})

# Step 3: Flashcards
@app.route("/flashcards", methods=["POST"])
def flashcards():
    data = request.get_json(force=True) or {}
    transcript = data.get("transcript", "")
    n = int(data.get("count", 12))
    cards = generate_flashcards(transcript, max_cards=n)
    return jsonify({"cards": cards})

@app.route("/suggest", methods=["POST"])
def suggest():
    data = request.get_json(force=True) or {}
    # Accept both "video" and "url" keys
    video = data.get("video") or data.get("url") or ""
    transcript = data.get("transcript", "")
    method = data.get("method", "related")

    v_id = extract_video_id(video)
    result = {}

    # Related videos
    if method in ("related", "both") and v_id:
        result["related"] = youtube_related(v_id, max_results=6)["items"]

    # Content-based videos
    if method in ("content", "both"):
        keywords = extract_keywords_from_text(transcript, top_n=5) if transcript else []
        queries = keywords if keywords else ["computer science"]
        seen, items = set(), []
        for q in queries:
            resp = youtube_search_by_query(q, max_results=5)
            for it in resp["items"]:
                if it["videoId"] not in seen:
                    seen.add(it["videoId"])
                    items.append(it)
                if len(items) >= 6:
                    break
            if len(items) >= 6:
                break
        result["content"] = items 
        

    return jsonify(result)
    return jsonify(result)

# ✅ Run Flask app
if __name__ == "__main__":
    print("🚀 Starting Flask server... Open http://127.0.0.1:5000/ in your browser")
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)

