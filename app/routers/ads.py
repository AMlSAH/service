from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from datetime import datetime
import uuid

from app.models import (
    Advertisement,
    AdvertisementCreate,
    AdvertisementUpdate,
    PaginatedResponse,
)

router = APIRouter(prefix="/advertisement", tags=["advertisements"])


db: dict[str, Advertisement] = {}


def generate_id() -> str:
    return uuid.uuid4().hex[:12]


@router.post("/", response_model=Advertisement, status_code=201)
def create_ad(ad: AdvertisementCreate):
    ad_id = generate_id()
    now = datetime.utcnow()
    new_ad = Advertisement(
        id=ad_id,
        created_at=now,
        **ad.model_dump()
    )
    db[ad_id] = new_ad
    return new_ad


@router.patch("/{advertisement_id}", response_model=Advertisement)
def update_ad(advertisement_id: str, ad: AdvertisementUpdate):
    stored = db.get(advertisement_id)
    if stored is None:
        raise HTTPException(status_code=404, detail="Advertisement not found")

    update_data = ad.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(stored, field, value)
    return stored


@router.delete("/{advertisement_id}", status_code=204)
def delete_ad(advertisement_id: str):
    if advertisement_id not in db:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    del db[advertisement_id]
    return None


@router.get("/{advertisement_id}", response_model=Advertisement)
def get_ad(advertisement_id: str):
    if advertisement_id not in db:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return db[advertisement_id]


@router.get("/", response_model=PaginatedResponse)
def search_ads(
    title: Optional[str] = Query(None),
    description: Optional[str] = Query(None),
    price_min: Optional[float] = Query(None, ge=0),
    price_max: Optional[float] = Query(None, ge=0),
    author: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    results = list(db.values())

    if title:
        results = [a for a in results if title.lower() in a.title.lower()]
    if description:
        results = [a for a in results if description.lower() in a.description.lower()]
    if price_min is not None:
        results = [a for a in results if a.price >= price_min]
    if price_max is not None:
        results = [a for a in results if a.price <= price_max]
    if author:
        results = [a for a in results if author.lower() in a.author.lower()]

    total = len(results)
    paginated_items = results[offset : offset + limit]

    return PaginatedResponse(
        items=paginated_items,
        total=total,
        limit=limit,
        offset=offset
    )
