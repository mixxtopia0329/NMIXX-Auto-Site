import os
import json
import urllib.request
import urllib.parse

API_KEY = os.environ.get("YOUTUBE_API_KEY")
# 我們設定多組搜尋關鍵字，尋找不同種類的綜藝與 Vlog
SEARCH_QUERIES = [
    "NMIXX BAE 综艺",
    "NMIXX BAE 采访",
    "NMIXX VLOG 日常"
]
MAX_RESULTS_PER_QUERY = 15 # 每個關鍵字抓 15 支來過濾

def fetch_latest_videos():
    if not API_KEY:
        print("❌ 找不到 YOUTUBE_API_KEY")
        return []

    # 1. 讀取昨天的紀錄（跨日去重記憶）
    yesterday_ids = set()
    if os.path.exists("latest_videos.json"):
        try:
            with open("latest_videos.json", "r", encoding="utf-8") as f:
                old_data = json.load(f)
                for v in old_data:
                    yesterday_ids.add(v["id"])
            print(f"🧠 記憶中：已排除昨日推薦過的 {len(yesterday_ids)} 支影片。")
        except Exception as e:
            print(f"⚠️ 讀取舊紀錄失敗: {e}")

    all_candidates = []

    # 2. 針對每個關鍵字進行全網搜尋
    for query in SEARCH_QUERIES:
        print(f"🔍 正在全網搜尋：{query} ...")
        q = urllib.parse.quote(query)
        # 加入 videoDuration=medium 排除短影音(Shorts)，加入 relevanceLanguage=ko 偏好韓語
        url = f"https://www.googleapis.com/youtube/v3/search?key={API_KEY}&q={q}&part=snippet,id&order=relevance&maxResults={MAX_RESULTS_PER_QUERY}&type=video&videoDuration=medium&relevanceLanguage=ko"
        
        try:
            with urllib.request.urlopen(url) as response:
                data = json.loads(response.read().decode())
                for item in data.get("items", []):
                    if item["id"]["kind"] == "youtube#video":
                        all_candidates.append({
                            "id": item["id"]["videoId"],
                            "title": item["snippet"]["title"]
                        })
        except Exception as e:
            print(f"⚠️ 搜尋 {query} 失敗: {e}")

    # 3. 過濾與去重
    final_videos = []
    # 排除關鍵字：音樂、舞台、中字（避免依賴中文）、反應影片、解說
    exclude_keywords = [
        "mv", "teaser", "lyrics", "audio", "performance", "stage", 
        "dance practice", "m/v", "jacket", "medley", "relay dance", "choreography",
        "中字", "中文字幕", "reaction", "反應", "解说", "解說", "shorts", "直拍", "fancam"
    ]
    
    seen_ids = set()
    
    for v in all_candidates:
        vid_id = v["id"]
        title = v["title"]
        
        # 條件 A：不能是昨天推薦過的
        if vid_id in yesterday_ids: continue
        # 條件 B：這次搜尋中不能重複
        if vid_id in seen_ids: continue
        # 條件 C：標題不能有排除關鍵字
        if any(keyword in title.lower() for keyword in exclude_keywords): continue
        
        final_videos.append({
            "id": vid_id,
            "title": title,
            "link": f"https://www.youtube.com/watch?v={vid_id}"
        })
        seen_ids.add(vid_id)
        
        # 湊滿 4 支就停止
        if len(final_videos) == 4:
            break

    return final_videos

if __name__ == "__main__":
    print("🚀 開始全網搜尋、過濾音樂/中字、並排除昨日重複...")
    videos = fetch_latest_videos()
    
    if len(videos) > 0:
        with open("latest_videos.json", "w", encoding="utf-8") as f:
            json.dump(videos, f, ensure_ascii=False, indent=2)
        print(f"🎉 成功寫入 {len(videos)} 支全新的優質影片！")
    else:
        print("❌ 找不到適合的影片。可能官方最近都在發音樂，或是都被過濾光了。")
        print("💡 今天將保留昨天的資料不覆蓋，避免網頁開天窗。")
