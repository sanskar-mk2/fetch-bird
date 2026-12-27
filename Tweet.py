from datetime import datetime
import os
from typing import Any, Optional

from dotenv import load_dotenv
import requests

EXPANSIONS = {
    "expansions": [
        "author_id",
        "referenced_tweets.id",
        "referenced_tweets.id.author_id",
        "entities.mentions.username",
        "attachments.poll_ids",
        "attachments.media_keys",
        "in_reply_to_user_id",
        "geo.place_id",
    ],
    "media_fields": [
        "alt_text",
        "duration_ms",
        "height",
        "media_key",
        "non_public_metrics",
        "organic_metrics",
        "preview_image_url",
        "promoted_metrics",
        "public_metrics",
        "type",
        "url",
        "variants",
        "width",
    ],
    "place_fields": [
        "contained_within",
        "country",
        "country_code",
        "full_name",
        "geo",
        "id",
        "name",
        "place_type",
    ],
    "poll_fields": [
        "duration_minutes",
        "end_datetime",
        "id",
        "options",
        "voting_status",
    ],
    "safe_tweet_fields": [
        "attachments",
        "author_id",
        "context_annotations",
        "conversation_id",
        "created_at",
        "entities",
        "geo",
        "id",
        "in_reply_to_user_id",
        "lang",
        "possibly_sensitive",
        "public_metrics",
        "referenced_tweets",
        "reply_settings",
        "source",
        "text",
        "withheld",
    ],
    "user_fields": [
        "created_at",
        "description",
        "entities",
        "id",
        "location",
        "name",
        "pinned_tweet_id",
        "profile_image_url",
        "protected",
        "public_metrics",
        "url",
        "username",
        "verified",
        "withheld",
    ],
}

tweet_fields = [
    "attachments",
    "author_id",
    "context_annotations",
    "conversation_id",
    "created_at",
    "entities",
    "geo",
    "id",
    "in_reply_to_user_id",
    "lang",
    "non_public_metrics",
    "organic_metrics",
    "possibly_sensitive",
    "promoted_metrics",
    "public_metrics",
    "referenced_tweets",
    "reply_settings",
    "source",
    "text",
    "withheld",
]


def _parse_datetime(value: Optional[str]) -> Optional[datetime]:
    if value is None:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _parse_int(value: Any) -> Optional[int]:
    return int(value) if value is not None else None


class TweetData:
    def __init__(self, data: dict) -> None:
        self.data = data
        self.id = int(data["id"])
        self.text = data["text"]
        self.attachments = data.get("attachments")
        self.author_id = _parse_int(data.get("author_id"))
        self.context_annotations = data.get("context_annotations", [])
        self.conversation_id = _parse_int(data.get("conversation_id"))
        self.created_at = _parse_datetime(data.get("created_at"))
        self.entities = data.get("entities")
        self.geo = data.get("geo")
        self.in_reply_to_user_id = _parse_int(data.get("in_reply_to_user_id"))
        self.lang = data.get("lang")
        self.non_public_metrics = data.get("non_public_metrics")
        self.organic_metrics = data.get("organic_metrics")
        self.possibly_sensitive = data.get("possibly_sensitive")
        self.promoted_metrics = data.get("promoted_metrics")
        self.public_metrics = data.get("public_metrics")
        self.referenced_tweets = data.get("referenced_tweets")
        self.reply_settings = data.get("reply_settings")
        self.source = data.get("source")
        self.withheld = data.get("withheld")


class UserData:
    def __init__(self, data: dict) -> None:
        self.data = data
        self.id = int(data["id"])
        self.name = data["name"]
        self.username = data["username"]
        self.created_at = _parse_datetime(data.get("created_at"))
        self.description = data.get("description")
        self.entities = data.get("entities")
        self.location = data.get("location")
        self.pinned_tweet_id = _parse_int(data.get("pinned_tweet_id"))
        self.profile_image_url = data.get("profile_image_url")
        self.protected = data.get("protected")
        self.public_metrics = data.get("public_metrics")
        self.url = data.get("url")
        self.verified = data.get("verified")
        self.withheld = data.get("withheld")


class MediaData:
    def __init__(self, data: dict) -> None:
        self.data = data
        self.media_key = data["media_key"]
        self.type = data["type"]
        self.url = data.get("url")
        self.duration_ms = data.get("duration_ms")
        self.height = data.get("height")
        self.non_public_metrics = data.get("non_public_metrics")
        self.organic_metrics = data.get("organic_metrics")
        self.preview_image_url = data.get("preview_image_url")
        self.promoted_metrics = data.get("promoted_metrics")
        self.public_metrics = data.get("public_metrics")
        self.width = data.get("width")
        self.alt_text = data.get("alt_text")
        self.variants = data.get("variants")


class TweetResponse:
    def __init__(self, payload: dict) -> None:
        raw_data = payload.get("data")
        self.data = TweetData(raw_data) if raw_data is not None else None
        raw_includes = payload.get("includes", {})
        self.includes: dict[str, Any] = dict(raw_includes)
        if "users" in raw_includes:
            self.includes["users"] = [UserData(u) for u in raw_includes["users"]]
        if "media" in raw_includes:
            self.includes["media"] = [MediaData(m) for m in raw_includes["media"]]
        if "tweets" in raw_includes:
            self.includes["tweets"] = [TweetData(t) for t in raw_includes["tweets"]]
        self.errors = payload.get("errors", [])
        self.meta = payload.get("meta", {})


class Tweet:
    API_URL = "https://api.twitter.com/2/tweets/{tweet_id}"

    def __init__(self, tweet_link: str) -> None:
        load_dotenv()
        self.bearer_token = os.getenv("BEARER_TOKEN")
        self.tweet_link = tweet_link
        print("xxxxxxxxxxxxxxxxxxx", tweet_link)
        self.tweet_id = int(tweet_link.rstrip("/").split("/")[-1].split("?")[0])
        self.get_tweet()

    def get_tweet(self) -> None:
        headers = {"Authorization": f"Bearer {self.bearer_token}"}
        params = {
            "expansions": ",".join(EXPANSIONS["expansions"]),
            "media.fields": ",".join(EXPANSIONS["media_fields"]),
            "place.fields": ",".join(EXPANSIONS["place_fields"]),
            "poll.fields": ",".join(EXPANSIONS["poll_fields"]),
            "user.fields": ",".join(EXPANSIONS["user_fields"]),
            "tweet.fields": ",".join(EXPANSIONS["safe_tweet_fields"]),
        }
        resp = requests.get(
            self.API_URL.format(tweet_id=self.tweet_id),
            headers=headers,
            params=params,
            timeout=30,
        )
        resp.raise_for_status()
        self.tweet = TweetResponse(resp.json())


if __name__ == "__main__":
    t = Tweet("https://twitter.com/CuteYuriBot/status/1564629701515149317")
    print(t.tweet)
