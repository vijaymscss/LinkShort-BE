import os
from datetime import datetime, timezone

from dotenv import load_dotenv
from pymongo.errors import DuplicateKeyError

from database.connection import urls_collection
from schemas.url_schema import URLCreateRequest
from utils.short_code import generate_short_code

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")


def _format_short_url(short_code: str) -> str:
    return f"{BASE_URL}/{short_code}"


async def create_short_url(url_data: URLCreateRequest):

    original_url = str(url_data.original_url)

    # Return existing short URL if this original_url was already shortened
    existing_url = await urls_collection.find_one({"original_url": original_url})
    if existing_url:
        short_code = existing_url["short_code"]
        return {
            "original_url": existing_url["original_url"],
            "short_code": short_code,
            "short_url": _format_short_url(short_code),
            "is_existing": True,
        }

    # Generate unique short code
    for attempt in range(5):

        short_code = generate_short_code()

        url_document = {
            "short_code": short_code,
            "original_url": original_url,
            "created_at": datetime.now(timezone.utc),
            "click_count": 0,
            "expires_at": None
        }

        try:
            await urls_collection.insert_one(url_document)

            return {
                "original_url": original_url,
                "short_code": short_code,
                "short_url": _format_short_url(short_code),
                "is_existing": False,
            }

        except DuplicateKeyError:
            # Retry if short code already exists
            continue

    raise Exception("Unable to generate a unique short code")






async def get_original_url(short_code: str):

    url_document = await urls_collection.find_one_and_update(
        {"short_code": short_code},
        {
            "$inc": {"click_count": 1},
            "$set": {
                "last_accessed_at": datetime.now(timezone.utc)
            }
        },
        return_document=True
    )

    if not url_document:
        return None

    return url_document["original_url"]



async def get_url_stats(short_code: str):

    url_document = await urls_collection.find_one(
        {"short_code": short_code}
    )

    if not url_document:
        return None

    return {
        "short_code": url_document["short_code"],
        "original_url": url_document["original_url"],
        "click_count": url_document["click_count"],
        "created_at": url_document["created_at"],
        "last_accessed_at": url_document.get("last_accessed_at")
    }


async def get_all_urls():

    cursor = urls_collection.find().sort("created_at", -1)
    urls = []

    async for doc in cursor:
        short_code = doc["short_code"]
        urls.append({
            "short_code": short_code,
            "original_url": doc["original_url"],
            "short_url": _format_short_url(short_code),
            "click_count": doc.get("click_count", 0),
            "created_at": doc.get("created_at"),
            "last_accessed_at": doc.get("last_accessed_at"),
        })

    return urls