import os
import json
import urllib.request

API_KEY = os.environ.get("YOUTUBE_API_KEY")
CHANNEL_ID = "UC9n6jUNnxlZjth_oBKKjkJA"
MAX_RESULTS = 4

def fetch_latest_videos():
    if not API_KEY:
        raise ValueError("❌ 找不到 YOUTUBE_API_KEY，請檢查 GitHub Secrets 設定！")
        
    url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={CHANNEL_ID}&part=snippet,id&order=date&maxResults={MAX_RESULTS}&type=video"
    
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
    
    videos = []
    for item in data.get("items", []):
        if item["id"]["kind"] == "youtube#video":
            videos.append({
                "id": item["id"]["videoId"],
                "title": item["snippet"]["title"],
                "link": f"https://www.youtube.com/watch?v={item['id']['videoId']}",
                "publishedAt": item["snippet"]["publishedAt"]
            })
    return videos

if __name__ == "__main__":
    print("開始抓取影片...")
    videos = fetch_latest_videos()
    if len(videos) > 0:
        with open("latest_videos.json", "w", encoding="utf-8") as f:
            json.dump(videos, f, ensure_ascii=False, indent=2)
        print(f"✅ 成功寫入 {len(videos)} 支影片！")
    else:
        print("⚠️ 沒抓到任何影片，可能是頻道 ID 錯誤或 API 限制。")
