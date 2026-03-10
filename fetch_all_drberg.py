import os
import json
import time
from youtube_transcript_api import YouTubeTranscriptApi
import subprocess

CHANNEL_URL = "https://www.youtube.com/@Drberg/videos"
BATCH_SIZE = 100
OUTPUT_DIR = "drberg_transcripts"

def get_all_video_ids(channel_url):
    print(f"Fetching all video IDs from {channel_url}...")
    try:
        # Use yt-dlp to get all video IDs and titles
        cmd = [
            "yt-dlp",
            "--get-id",
            "--get-title",
            "--flat-playlist",
            channel_url
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        lines = result.stdout.strip().split("\n")
        
        videos = []
        for i in range(0, len(lines), 2):
            if i + 1 < len(lines):
                title = lines[i]
                video_id = lines[i+1]
                videos.append({"id": video_id, "title": title})
        
        print(f"Found {len(videos)} videos.")
        return videos
    except Exception as e:
        print(f"Error fetching video IDs: {e}")
        return []

def fetch_transcripts_batch(videos_batch, batch_index):
    yt_api = YouTubeTranscriptApi()
    results = []
    
    for video in videos_batch:
        video_id = video["id"]
        title = video["title"]
        print(f"[{batch_index}] Fetching: {title} ({video_id})")
        
        try:
            transcript = yt_api.fetch(video_id)
            full_text = " ".join([t.text for t in transcript])
            results.append({
                "video_id": video_id,
                "title": title,
                "transcript": full_text
            })
        except Exception as e:
            print(f"  Error for {video_id}: {e}")
            results.append({
                "video_id": video_id,
                "title": title,
                "transcript": None,
                "error": str(e)
            })
        
        # Small sleep to be polite to YouTube's servers
        time.sleep(0.5)
        
    return results

def main():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    all_videos = get_all_video_ids(CHANNEL_URL)
    if not all_videos:
        return

    total_videos = len(all_videos)
    for i in range(0, total_videos, BATCH_SIZE):
        batch_index = i // BATCH_SIZE + 1
        batch_file = os.path.join(OUTPUT_DIR, f"batch_{batch_index:03d}.json")
        
        if os.path.exists(batch_file):
            print(f"Batch {batch_index} already exists. Skipping.")
            continue
            
        videos_batch = all_videos[i : i + BATCH_SIZE]
        print(f"\nProcessing Batch {batch_index} ({i+1} to {min(i + BATCH_SIZE, total_videos)} of {total_videos})...")
        
        batch_results = fetch_transcripts_batch(videos_batch, batch_index)
        
        with open(batch_file, "w", encoding="utf-8") as f:
            json.dump(batch_results, f, indent=4, ensure_ascii=False)
        
        print(f"Batch {batch_index} saved to {batch_file}")

if __name__ == "__main__":
    main()
