from youtube_transcript_api import YouTubeTranscriptApi

def get_transcript(video_id):
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        full_text = ""
        for entry in transcript:
            full_text += f"{entry['start']:.2f}s: {entry['text']}\n"
        return full_text
    except Exception as e:
        return f"Error: {str(e)}"
