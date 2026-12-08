import os
import json
import urllib.request

# 從 GitHub Secrets 讀取 API Key
API_KEY = os.environ.get("YOUTUBE_API_KEY")
CHANNEL_ID = "UC9n6jUNnxlZjth_oBKKjkJA"  # NMIXX 官方頻道 ID
MAX_RESULTS = 4  # 抓取最新 4 支影片

def fetch_latest_videos():
    # 搜尋頻道最新影片
    url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={CHANNEL_ID}&part=snippet,id&order=date&maxResults={MAX_RESULTS}&type=video"
    
    try:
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
    except Exception as e:
        print(f"抓取失敗: {e}")
        return []

if __name__ == "__main__":
    videos = fetch_latest_videos()
    if videos:
        with open("latest_videos.json", "w", encoding="utf-8") as f:
            json.dump(videos, f, ensure_ascii=False, indent=2)
        print("✅ 已成功更新 latest_videos.json")