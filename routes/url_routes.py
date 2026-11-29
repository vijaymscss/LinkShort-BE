from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse

from schemas.url_schema import URLCreateRequest, URLCreateResponse
from services.url_service import (
    create_short_url,
    get_all_urls,
    get_original_url,
    get_url_stats,
)


router = APIRouter(prefix="/api/v1/urls", tags=["URLs"])

redirect_router = APIRouter(tags=["Redirect"])


@router.get("/")
async def list_urls():
    try:
        return await get_all_urls()
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@router.post("/", response_model=URLCreateResponse)
async def create_url(url_data: URLCreateRequest):

    try:
        result = await create_short_url(url_data)
        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
        
        



@redirect_router.get("/{short_code}")
async def redirect_url(short_code: str):

    original_url = await get_original_url(short_code)

    if not original_url:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )

    return RedirectResponse(
        url=original_url,
        status_code=302
    )
    
    

@router.get("/{short_code}/stats")
async def url_stats(short_code: str):

    result = await get_url_stats(short_code)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Short URL not found"
        )

    return result