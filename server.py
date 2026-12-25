import os
import requests
from fastmcp import FastMCP

mcp = FastMCP("YouTube AI Assistant")
API_KEY = os.environ.get("YOUTUBE_API_KEY")
HOST = "https://googleapis.com"
YT = "https://youtube.com"

@mcp.tool()
def get_trending_videos(region: str = "IN", max_results: int = 10) -> list:
    """India (IN) ya kisi desh ke abhi ke live trending videos aur unke views dekhein."""
    params = {
        "part": "snippet,statistics",
        "chart": "mostPopular",
        "regionCode": region,
        "maxResults": max_results,
        "key": API_KEY,
    }
    res = requests.get(HOST + "/youtube/v3/videos", params=params).json()
    videos = []
    for item in res.get("items", []):
        vid = item["id"]
        stats = item.get("statistics", {})
        videos.append({
            "title": item["snippet"]["title"],
            "channel": item["snippet"]["channelTitle"],
            "views": stats.get("viewCount", "0"),
            "likes": stats.get("likeCount", "0"),
            "url": YT + "/watch?v=" + vid
        })
    return videos

@mcp.tool()
def search_viral_videos(topic: str, max_results: int = 8) -> list:
    """Kisi topic par abhi sabse zyada views wale trending videos dhoondhein."""
    search_params = {
        "part": "snippet",
        "q": topic,
        "type": "video",
        "order": "viewCount",
        "publishedAfter": "2026-11-25T00:00:00Z",
        "maxResults": max_results,
        "key": API_KEY,
    }
    s_res = requests.get(HOST + "/youtube/v3/search", params=search_params).json()
    video_ids = [item["id"]["videoId"] for item in s_res.get("items", [])]
    if not video_ids:
        return []
    stats_params = {
        "part": "snippet,statistics",
        "id": ",".join(video_ids),
        "key": API_KEY,
    }
    v_res = requests.get(HOST + "/youtube/v3/videos", params=stats_params).json()
    videos = []
    for item in v_res.get("items", []):
        vid = item["id"]
        stats = item.get("statistics", {})
        videos.append({
            "title": item["snippet"]["title"],
            "channel": item["snippet"]["channelTitle"],
            "views": stats.get("viewCount", "0"),
            "url": YT + "/watch?v=" + vid
        })
    return videos

@mcp.tool()
def get_channel_stats(channel_id: str) -> dict:
    """Kisi YouTube channel ke subscribers aur views dekhein."""
    params = {
        "part": "snippet,statistics",
        "id": channel_id,
        "key": API_KEY,
    }
    res = requests.get(HOST + "/youtube/v3/channels", params=params).json()
    items = res.get("items", [])
    if not items:
        return {"error": "Channel nahi mila"}
    stats = items[0]["statistics"]
    return {
        "title": items[0]["snippet"]["title"],
        "subscribers": stats.get("subscriberCount"),
        "views": stats.get("viewCount"),
        "videos": stats.get("videoCount"),
    }

app = mcp.http_app()

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
