import os
import json
import urllib.request

API_KEY = os.environ.get("YOUTUBE_API_KEY")
CHANNEL_ID = "UC9n6jUNnxlZjth_oBKKjkJA"
MAX_RESULTS = 30  # 抓多一點來過濾音樂和重複影片

def fetch_latest_videos():
    if not API_KEY:
        print("❌ 找不到 YOUTUBE_API_KEY")
        return []

    # 1. 讀取昨天的紀錄（記憶功能）
    yesterday_ids = set()
    if os.path.exists("latest_videos.json"):
        try:
            with open("latest_videos.json", "r", encoding="utf-8") as f:
                old_data = json.load(f)
                for v in old_data:
                    yesterday_ids.add(v["id"])
            print(f"🧠 記憶中：已排除昨天推薦過的 {len(yesterday_ids)} 支影片。")
        except Exception as e:
            print(f"⚠️ 讀取舊紀錄失敗，忽略記憶: {e}")

    # 2. 向 YouTube 抓取
    url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={CHANNEL_ID}&part=snippet,id&order=date&maxResults={MAX_RESULTS}&type=video"
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
    except Exception as e:
        print(f"⚠️ API 請求失敗: {e}")
        return []

    videos = []
    # 3. 過濾音樂與重複影片
    exclude_keywords = ["mv", "teaser", "lyrics", "audio", "performance", "stage", "dance practice", "m/v", "jacket", "highlight medley", "relay dance", "choreography"]
    
    for item in data.get("items", []):
        if item["id"]["kind"] == "youtube#video":
            vid_id = item["id"]["videoId"]
            title = item["snippet"]["title"]
            
            # 條件 A: 標題不能包含音樂關鍵字
            is_music = any(keyword in title.lower() for keyword in exclude_keywords)
            # 條件 B: 不能是昨天已經推薦過的
            is_duplicate = vid_id in yesterday_ids
            
            if not is_music and not is_duplicate:
                videos.append({
                    "id": vid_id,
                    "title": title,
                    "link": f"https://www.youtube.com/watch?v={vid_id}",
                    "publishedAt": item["snippet"]["publishedAt"]
                })
            
            # 湊滿 4 支就停止
            if len(videos) == 4:
                break
                
    return videos

if __name__ == "__main__":
    print("開始抓取、過濾音樂、並排除昨日重複影片...")
    videos = fetch_latest_videos()
    
    if len(videos) > 0:
        with open("latest_videos.json", "w", encoding="utf-8") as f:
            json.dump(videos, f, ensure_ascii=False, indent=2)
        print(f"🎉 成功寫入 {len(videos)} 支全新的非音樂影片！")
    else:
        print("❌ 找不到全新的影片。可能官方最近都在發音樂，或是都被昨天推薦過了。")
        print("💡 今天將保留昨天的資料不覆蓋，避免網頁開天窗。")
