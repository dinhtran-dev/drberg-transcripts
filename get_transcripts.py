import sys
from youtube_transcript_api import YouTubeTranscriptApi
import json

video_ids = [
    "Sps-pxmd650",
    "XJE5oLMWs9k",
    "O6ftQwEeMHY",
    "IwalrYX_7ic",
    "G1Z4703YstY",
    "WLq0pcdwxus",
    "G_rsDuaoNmc",
    "qVo2KDjb-R8",
    "8H0bwEB1g6g",
    "gGuF6X1cd_Y"
]

video_titles = [
    "The Dirty Secret Behind Ozempic's Weight Loss",
    "Make Any Meal 10X More Nutrient Dense",
    "Hidden Ingredient in 60% of Junk Foods (Acts Like a Detergent)",
    "The #1 Nutrient That STOPS Heart Palpitations Fast",
    "Stop the Addiction Impulse in 60 Seconds (Here’s How)",
    "Age Spots Are NOT Normal Aging",
    "They KNEW This About Fluoride (And Kept Adding It Anyway)",
    "Why Your Urine Stream Is Weak (And How to Fix It)",
    "The #1 Healthiest Food on Earth",
    "Why You Wake Up at 3AM (& How to Fall Back Asleep FAST)"
]

def get_transcripts(ids, titles):
    results = []
    yt_api = YouTubeTranscriptApi()
    for video_id, title in zip(ids, titles):
        print(f"Fetching transcript for: {title} ({video_id})")
        try:
            transcript = yt_api.fetch(video_id)
            # transcript is an iterable of FetchedTranscriptSnippet
            full_text = " ".join([t.text for t in transcript])
            results.append({
                "title": title,
                "video_id": video_id,
                "transcript": full_text
            })
        except Exception as e:
            print(f"Error fetching transcript for {video_id}: {e}")
            results.append({
                "title": title,
                "video_id": video_id,
                "transcript": f"Error: {str(e)}"
            })
    return results

if __name__ == "__main__":
    transcripts = get_transcripts(video_ids, video_titles)
    with open("transcripts.json", "w", encoding="utf-8") as f:
        json.dump(transcripts, f, indent=4, ensure_ascii=False)
    print("\nTranscripts saved to transcripts.json")
