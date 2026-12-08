import os
import json
import urllib.request

API_KEY = os.environ.get("YOUTUBE_API_KEY")
CHANNEL_ID = "UC9n6jUNnxlZjth_oBKKjkJA"
MAX_RESULTS = 25 # 一次抓 25 支來過濾

def fetch_latest_videos():
    url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&channelId={CHANNEL_ID}&part=snippet,id&order=date&maxResults={MAX_RESULTS}&type=video"
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read().decode())
    
    videos = []
    # 排除這些音樂相關的關鍵字
    exclude_keywords = ["MV", "Teaser", "Lyrics", "Audio", "Performance", "Dance Practice", "M/V", "Stage", "Remix", "Jacket"]
    
    for item in data.get("items", []):
        if item["id"]["kind"] == "youtube#video":
            title = item["snippet"]["title"]
            # 如果標題沒有包含任何音樂關鍵字，就把它加進去
            if not any(keyword.lower() in title.lower() for keyword in exclude_keywords):
                videos.append({
                    "id": item["id"]["videoId"],
                    "title": title,
                    "link": f"https://www.youtube.com/watch?v={item['id']['videoId']}",
                    "publishedAt": item["snippet"]["publishedAt"]
                })
            # 湊滿 4 支就停止
            if len(videos) == 4:
                break
                
    return videos

# ... (後面的寫入程式碼保持不變) ...
