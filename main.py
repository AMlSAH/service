from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
import uuid

app = FastAPI(title="Advertisement Service")


class AdvertisementBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=1, max_length=1000)
    price: float = Field(..., gt=0)
    author: str = Field(..., min_length=1, max_length=50)


class AdvertisementCreate(AdvertisementBase):
    pass


class Advertisement(AdvertisementBase):
    id: str
    created_at: datetime


db: dict[str, Advertisement] = {}


def generate_id() -> str:
    return uuid.uuid4().hex[:12]


@app.post("/advertisement", response_model=Advertisement, status_code=201)
def create_ad(ad: AdvertisementCreate):
    ad_id = generate_id()
    now = datetime.utcnow()
    new_ad = Advertisement(
        id=ad_id,
        created_at=now,
        **ad.dict()
    )
    db[ad_id] = new_ad
    return new_ad


@app.patch("/advertisement/{advertisement_id}", response_model=Advertisement)
def update_ad(advertisement_id: str, ad: AdvertisementCreate):
    if advertisement_id not in db:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    stored = db[advertisement_id]
    stored.title = ad.title
    stored.description = ad.description
    stored.price = ad.price
    stored.author = ad.author
    return stored


@app.delete("/advertisement/{advertisement_id}", status_code=204)
def delete_ad(advertisement_id: str):
    if advertisement_id not in db:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    del db[advertisement_id]
    return None


@app.get("/advertisement/{advertisement_id}", response_model=Advertisement)
def get_ad(advertisement_id: str):
    if advertisement_id not in db:
        raise HTTPException(status_code=404, detail="Advertisement not found")
    return db[advertisement_id]


@app.get("/advertisement", response_model=List[Advertisement])
def search_ads(
    title: Optional[str] = Query(None),
    description: Optional[str] = Query(None),
    price_min: Optional[float] = Query(None, ge=0),
    price_max: Optional[float] = Query(None, ge=0),
    author: Optional[str] = Query(None)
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
    return results
