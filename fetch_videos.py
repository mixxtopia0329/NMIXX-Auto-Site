import os
import json
import urllib.request

API_KEY = os.environ.get("YOUTUBE_API_KEY")
CHANNEL_ID = "UC9n6jUNnxlZjth_oBKKjkJA"
MAX_RESULTS = 50  # 一次抓 50 支來過濾

def fetch_latest_videos():
    url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={CHANNEL_ID}&part=snippet,id&order=date&maxResults={MAX_RESULTS}&type=video"
    
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
    except Exception as e:
        print(f"⚠️ API 請求失敗: {e}")
        return []

    videos = []
    # 只要標題包含這些字眼，就代表是音樂/打歌舞台，直接跳過
    exclude_keywords = ["mv", "teaser", "lyrics", "audio", "performance", "stage", "dance practice", "m/v", "jacket", "highlight medley", "relay dance", "choreography"]
    
    for item in data.get("items", []):
        if item["id"]["kind"] == "youtube#video":
            title = item["snippet"]["title"]
            # 檢查是否包含排除關鍵字
            if not any(keyword in title.lower() for keyword in exclude_keywords):
                videos.append({
                    "id": item["id"]["videoId"],
                    "title": title,
                    "link": f"https://www.youtube.com/watch?v={item['id']['videoId']}",
                    "publishedAt": item["snippet"]["publishedAt"]
                })
            # 湊滿 4 支非音樂影片就停止
            if len(videos) == 4:
                break
                
    return videos

if __name__ == "__main__":
    print("開始抓取並過濾影片...")
    videos = fetch_latest_videos()
    if len(videos) > 0:
        with open("latest_videos.json", "w", encoding="utf-8") as f:
            json.dump(videos, f, ensure_ascii=False, indent=2)
        print(f"🎉 成功寫入 {len(videos)} 支非音樂影片！")
    else:
        print("❌ 沒抓到影片。")
