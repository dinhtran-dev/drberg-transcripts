import os
import json
import time
from youtube_transcript_api import YouTubeTranscriptApi
import subprocess

CHANNEL_URL = "https://www.youtube.com/@Drberg/videos"
BATCH_SIZE = 100
OUTPUT_DIR = "drberg_transcripts"
VIDEOS_CACHE_FILE = "all_drberg_videos.json"

def get_all_video_ids(channel_url):
    if os.path.exists(VIDEOS_CACHE_FILE):
        print(f"Loading video IDs from cache ({VIDEOS_CACHE_FILE})...")
        with open(VIDEOS_CACHE_FILE, "r", encoding="utf-8") as f:
            videos = json.load(f)
        print(f"Loaded {len(videos)} videos from cache.")
        return videos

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

        # Save to cache
        with open(VIDEOS_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(videos, f, indent=4, ensure_ascii=False)

        return videos
    except Exception as e:
        print(f"Error fetching video IDs: {e}")
        return []

def fetch_transcripts_batch(videos_batch, batch_index, batch_file):
    yt_api = YouTubeTranscriptApi()

    # Load existing results if the batch file already exists partially
    results = []
    if os.path.exists(batch_file):
        try:
            with open(batch_file, "r", encoding="utf-8") as f:
                results = json.load(f)
        except Exception as e:
            print(f"Warning: Could not read existing batch file {batch_file}: {e}")

    existing_video_ids = {r.get("video_id") for r in results}
    
    for video in videos_batch:
        video_id = video["id"]
        title = video["title"]

        if video_id in existing_video_ids:
            continue

        print(f"[{batch_index}] Fetching: {title} ({video_id})")
        
        retry_count = 0
        max_retries = 5
        base_delay = 5

        success = False
        while not success and retry_count <= max_retries:
            try:
                transcript = yt_api.fetch(video_id)
                full_text = " ".join([t.text for t in transcript])
                results.append({
                    "video_id": video_id,
                    "title": title,
                    "transcript": full_text
                })
                success = True
            except Exception as e:
                error_str = str(e)
                # Handle rate limits or cloud IP blocks gracefully
                if "Too Many Requests" in error_str or "HTTP Error 429" in error_str or "YouTube is blocking requests from your IP" in error_str:
                    retry_count += 1
                    if retry_count <= max_retries:
                        delay = base_delay * (2 ** (retry_count - 1))
                        print(f"  Rate limited/Blocked for {video_id}. Retrying in {delay} seconds... (Attempt {retry_count}/{max_retries})")
                        time.sleep(delay)
                        continue
                    else:
                        print(f"  Max retries reached for {video_id} due to rate limits/blocking.")
                        results.append({
                            "video_id": video_id,
                            "title": title,
                            "transcript": None,
                            "error": "Rate limit / IP block exceeded"
                        })
                        break
                else:
                    print(f"  Error for {video_id}: {e}")
                    results.append({
                        "video_id": video_id,
                        "title": title,
                        "transcript": None,
                        "error": str(e)
                    })
                    break
        
        # Save progress incrementally
        with open(batch_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=4, ensure_ascii=False)

        # Small sleep to be polite to YouTube's servers
        time.sleep(1.0)
        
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
        
        videos_batch = all_videos[i : i + BATCH_SIZE]
        
        # Check if the batch is completely done
        if os.path.exists(batch_file):
            try:
                with open(batch_file, "r", encoding="utf-8") as f:
                    results = json.load(f)
                if len(results) == len(videos_batch):
                    print(f"Batch {batch_index} already complete ({len(results)}/{len(videos_batch)}). Skipping.")
                    continue
                else:
                    print(f"Batch {batch_index} partially complete ({len(results)}/{len(videos_batch)}). Resuming.")
            except Exception as e:
                print(f"Batch {batch_index} might be corrupted, overwriting. Error: {e}")

        print(f"\nProcessing Batch {batch_index} ({i+1} to {min(i + BATCH_SIZE, total_videos)} of {total_videos})...")
        
        fetch_transcripts_batch(videos_batch, batch_index, batch_file)
        
        print(f"Batch {batch_index} saved to {batch_file}")

if __name__ == "__main__":
    main()
