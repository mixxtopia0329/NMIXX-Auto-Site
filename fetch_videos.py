import os
import json
import urllib.request
import urllib.parse

# 從 GitHub Secrets 讀取 API Key
API_KEY = os.environ.get("YOUTUBE_API_KEY")
HANDLE = "NMIXX_official" # 直接指定 NMIXX 官方帳號，讓程式自己去查 ID
MAX_RESULTS = 4  # 抓取最新 4 支影片

def fetch_latest_videos():
    if not API_KEY:
        raise ValueError("❌ 找不到 YOUTUBE_API_KEY，請檢查 GitHub Secrets 設定！")
    
    print("🔍 正在尋找 NMIXX 官方頻道 ID...")
    # 1. 先透過 Handle 找出正確的頻道 ID
    channel_url = f"https://www.googleapis.com/youtube/v3/channels?key={API_KEY}&part=id&forHandle={HANDLE}"
    try:
        with urllib.request.urlopen(channel_url) as response:
            data = json.loads(response.read().decode())
            channel_id = data["items"][0]["id"]
            print(f"✅ 找到頻道 ID: {channel_id}")
    except Exception as e:
        print(f"⚠️ 無法透過 Handle 找到頻道，嘗試直接搜尋。錯誤: {e}")
        channel_id = None

    # 2. 抓取該頻道的最新影片
    print("🎬 開始抓取最新影片...")
    if channel_id:
        url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={channel_id}&part=snippet,id&order=date&maxResults={MAX_RESULTS}&type=video"
    else:
        # 備用方案：直接搜尋關鍵字
        query = urllib.parse.quote("NMIXX official")
        url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&q={query}&part=snippet,id&order=date&maxResults={MAX_RESULTS}&type=video"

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
    videos = fetch_latest_videos()
    if len(videos) > 0:
        with open("latest_videos.json", "w", encoding="utf-8") as f:
            json.dump(videos, f, ensure_ascii=False, indent=2)
        print(f"🎉 成功寫入 {len(videos)} 支影片到 latest_videos.json！")
    else:
        print("❌ 還是沒抓到影片，可能是 API 配額用完或設定問題。")
