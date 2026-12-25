import os
import requests
from fastmcp import FastMCP

mcp = FastMCP("YouTube AI Assistant")
API_KEY = os.environ.get("YOUTUBE_API_KEY")

@mcp.tool()
def search_youtube(query: str, max_results: int = 5) -> list:
    """YouTube par videos search karein."""
    endpoint = "https://" + "googleapis.com"
    params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": max_results,
        "key": API_KEY,
    }
    res = requests.get(endpoint, params=params).json()
    videos = []
    for item in res.get("items", []):
        vid = item["id"]["videoId"]
        videos.append({
            "title": item["snippet"]["title"],
            "channel": item["snippet"]["channelTitle"],
            "video_id": vid,
            "url": "https://" + "youtube.com" + vid
        })
    return videos

@mcp.tool()
def get_channel_stats(channel_id: str) -> dict:
    """Kisi YouTube channel ke subscribers aur views dekhein."""
    endpoint = "https://" + "googleapis.com"
    params = {
        "part": "snippet,statistics",
        "id": channel_id,
        "key": API_KEY,
    }
    res = requests.get(endpoint, params=params).json()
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
