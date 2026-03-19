'''from transcript_fetcher import get_transcript

def extract_video_id(url):
    if "v=" in url:
        return url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1]
    else:
        return None

if __name__ == "__main__":
    url = input("Enter YouTube video URL: ")
    video_id = extract_video_id(url)

    if not video_id:
        print("❌ Invalid YouTube URL.")
    else:
        print("\n📥 Fetching transcript...\n")
        transcript = get_transcript(video_id)
        print(transcript)
'''

''' from whisper_transcriber import transcribe_youtube_video
from summarizer import summarize_text
from chatbot import answer_question

if __name__ == "__main__":
    url = input("Enter YouTube video URL: ")
    transcript = transcribe_youtube_video(url)

    print("\n📜 FULL TRANSCRIPT:\n")
    print(transcript)

    print("\n🧠 SUMMARIZED VERSION:\n")
    summary = summarize_text(transcript)
    print(summary)

    while True:
        user_q = input("\n❓ Ask a question about the video (or type 'exit'): ")
        if user_q.lower() == "exit":
            break
        answer = answer_question(transcript, user_q)
        print("🤖 Answer:", answer) '''
        
from flask import Flask, request, jsonify
from flask_cors import CORS
from transcript_fetcher import get_transcript
from whisper_transcriber import transcribe_youtube_video
from summarizer import summarize_text
from chatbot import answer_question

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests

@app.route("/process", methods=["POST"])
def process_video():
    data = request.get_json()
    url = data.get("url")

    if not url:
        return jsonify({"error": "No URL provided"}), 400

    # Step 1: Get transcript
    transcript = transcribe_youtube_video(url)

    # Step 2: Summarize
    summary = summarize_text(transcript)

    return jsonify({
        "transcript": transcript,
        "summary": summary
    })

@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    transcript = data.get("transcript")
    question = data.get("question")

    if not transcript or not question:
        return jsonify({"error": "Transcript or question missing"}), 400

    answer = answer_question(transcript, question)
    return jsonify({"answer": answer})

if __name__ == "__main__":
    app.run(debug=True)

