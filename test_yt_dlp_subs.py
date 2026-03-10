import subprocess
import json

def get_transcript_ytdlp(video_id):
    try:
        cmd = [
            "yt-dlp",
            "--write-auto-sub",
            "--sub-lang", "en",
            "--skip-download",
            "--sub-format", "json3",
            "-o", f"{video_id}",
            f"https://www.youtube.com/watch?v={video_id}"
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        # Check if file exists
        sub_file = f"{video_id}.en.json3"
        with open(sub_file, 'r') as f:
            data = json.load(f)
            events = data.get('events', [])
            text_lines = []
            for event in events:
                segs = event.get('segs', [])
                for seg in segs:
                    if 'utf8' in seg:
                        text_lines.append(seg['utf8'])
            return " ".join(text_lines).replace("\n", " ").strip()
    except Exception as e:
        print(f"Error: {e}")
        return None

print(get_transcript_ytdlp('P2EKRWR0Tmc')[:200])
