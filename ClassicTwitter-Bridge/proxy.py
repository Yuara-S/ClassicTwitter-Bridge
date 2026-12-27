import os
import json
import socket
import importlib.util
import urllib.request
import urllib.parse
from datetime import datetime, timezone
from mitmproxy import http

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_config():
    cfg_path = os.path.join(BASE_DIR, "config.py")
    ex_path = os.path.join(BASE_DIR, "config.example.py")
    target = cfg_path if os.path.exists(cfg_path) else ex_path
    if target == ex_path:
        print("[INFO] config.py が未作成のため config.example.py を読み込みます。")
    spec = importlib.util.spec_from_file_location("config", target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

config = load_config()

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

LOCAL_IP = get_local_ip()
PORT = 8081
SCHEME = "https" + "://"
X_BEARER = "AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA"
GQL_BASE = "https://x.com/i/api/graphql/"
QIDS = ["IVA5BUbeYPTrpYekQH7jiA", "BKB7oi212Fi7kQtCBGE4zA", "mKR1xI3NonCpkiYQywOMKg", "U0HTv-bAJPjvQwPeQkGTdQ"]

def extract_x_tweets(obj, out_list):
    if isinstance(obj, dict):
        if "legacy" in obj and "full_text" in obj["legacy"]:
            leg = obj["legacy"]
            u_res = obj.get("core", {}).get("user_results", {}).get("result", {})
            u_leg = u_res.get("legacy", {})
            u_core = u_res.get("core", {})
            tid = int(leg.get("id_str", "1000"))
            out_list.append({
                "created_at": leg.get("created_at", "Sun Dec 27 12:00:00 +0000 2026"),
                "id": tid,
                "id_str": str(tid),
                "text": leg.get("full_text", ""),
                "truncated": False,
                "entities": {"hashtags": [], "symbols": [], "user_mentions": [], "urls": []},
                "user": {
                    "id": int(u_res.get("rest_id") or u_leg.get("id_str", "1000")),
                    "id_str": str(u_res.get("rest_id") or u_leg.get("id_str", "1000")),
                    "name": u_core.get("name") or u_leg.get("name", "X User"),
                    "screen_name": u_core.get("screen_name") or u_leg.get("screen_name", "x_user"),
                    "profile_image_url": u_leg.get("profile_image_url_https", ""),
                    "profile_image_url_https": u_leg.get("profile_image_url_https", ""),
                    "followers_count": u_leg.get("followers_count", 0),
                    "friends_count": u_leg.get("friends_count", 0),
                    "statuses_count": u_leg.get("statuses_count", 0),
                    "verified": False
                },
                "retweet_count": leg.get("retweet_count", 0),
                "favorite_count": leg.get("favorite_count", 0),
                "favorited": False, "retweeted": False, "lang": "ja"
            })
        for v in obj.values():
            extract_x_tweets(v, out_list)
    elif isinstance(obj, list):
        for item in obj:
            extract_x_tweets(item, out_list)

def fetch_x_timeline():
    if "ここに" in getattr(config, "X_AUTH_TOKEN", "ここに") or "ここに" in getattr(config, "X_CT0", "ここに"):
        print("[WARN] config.py に X_AUTH_TOKEN と X_CT0 を設定してください！")
        return []
    variables = urllib.parse.quote(json.dumps({"count": 20, "includePromotedContent": False, "latestControlAvailable": True}))
    features = urllib.parse.quote(json.dumps({"responsive_web_graphql_exclude_directive_enabled": True, "verified_phone_label_enabled": False, "responsive_web_graphql_timeline_navigation_enabled": True, "rweb_tipjar_consumption_enabled": True, "creator_subscriptions_tweet_preview_api_enabled": True, "communities_web_enable_tweet_community_results_fetch": True, "c9s_tweet_anatomy_moderator_badge_enabled": True, "articles_preview_enabled": True, "tweet_awards_web_tipping_enabled": False, "responsive_web_edit_tweet_api_enabled": True, "graphql_is_translatable_rweb_tweet_is_translatable_enabled": True, "view_counts_everywhere_api_enabled": True, "longform_notetweets_consumption_enabled": True, "responsive_web_twitter_article_tweet_consumption_enabled": True}))
    headers = {
        "Authorization": "Bearer " + X_BEARER,
        "x-csrf-token": config.X_CT0,
        "x-twitter-auth-type": "OAuth2Session",
        "x-twitter-active-user": "yes",
        "Cookie": f"auth_token={config.X_AUTH_TOKEN}; ct0={config.X_CT0}",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
    }
    for qid in QIDS:
        url = f"{GQL_BASE}{qid}/HomeLatestTimeline?variables={variables}&features={features}"
        try:
            req = urllib.request.Request(url, headers=headers)
            data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
            tweets = []
            extract_x_tweets(data, tweets)
            if tweets:
                print(f"[X TL OK] {len(tweets)} tweets fetched")
                return tweets
        except Exception as e:
            print("[X TL ERR]", qid, e)
    return []

def fetch_bsky_timeline():
    url = SCHEME + "public.api.bsky.app/xrpc/app.bsky.feed.getFeed?feed=at%3A%2F%2Fdid%3Aplc%3Az72i7hdynmk6r22z27h6tvur%2Fapp.bsky.feed.generator%2Fwhats-hot&limit=25"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
        tweets = []
        for i, item in enumerate(data.get("feed", [])):
            post = item.get("post", {})
            rec = post.get("record", {})
            au = post.get("author", {})
            tid = 800000000000000000 - i
            tweets.append({
                "created_at": "Sun Dec 27 12:00:00 +0000 2026",
                "id": tid, "id_str": str(tid), "text": rec.get("text", ""),
                "user": {"id": 10000 + i, "id_str": str(10000 + i), "name": au.get("displayName") or au.get("handle", "bsky"), "screen_name": au.get("handle", "bsky")}
            })
        return tweets
    except Exception as e:
        print("[BSKY ERR]", e)
        return []

PAC_CONTENT = f"""function FindProxyForURL(url, host) {{
    if (shExpMatch(host, "*.twitter.com") || shExpMatch(host, "twitter.com") || shExpMatch(host, "*preloading.dev")) {{
        return "PROXY {LOCAL_IP}:{PORT}; DIRECT";
    }}
    return "DIRECT";
}}"""

print(f"=== Classic Twitter Bridge ({getattr(config, 'MODE', 'X')} Mode) ===")
print(f"PAC URL: http://{LOCAL_IP}:{PORT}/proxy.pac")

def request(flow: http.HTTPFlow) -> None:
    h, path = flow.request.pretty_host, flow.request.path
    if path.endswith("/proxy.pac"):
        flow.response = http.Response.make(200, PAC_CONTENT.encode(), {"Content-Type": "application/x-ns-proxy-autoconfig"})
        return
    if "twitter.com" in h or "preloading.dev" in h:
        if "oauth/access_token" in path:
            resp = "oauth_token=bridge-ok&oauth_token_secret=bridge-sec&user_id=12345&screen_name=classic_user"
            flow.response = http.Response.make(200, resp.encode(), {"Content-Type": "application/x-www-form-urlencoded"})
            return
        if "home_timeline" in path or "statuses/home" in path:
            mode = getattr(config, "MODE", "X").upper()
            data = fetch_x_timeline() if mode == "X" else fetch_bsky_timeline()
            flow.response = http.Response.make(200, json.dumps(data, ensure_ascii=False).encode(), {"Content-Type": "application/json"})
            return
        if "verify_credentials" in path or "users/show" in path:
            u = {"id": 12345, "id_str": "12345", "name": "Classic User", "screen_name": "classic_user"}
            flow.response = http.Response.make(200, json.dumps(u, ensure_ascii=False).encode(), {"Content-Type": "application/json"})
            return
        flow.response = http.Response.make(200, b"[]")
