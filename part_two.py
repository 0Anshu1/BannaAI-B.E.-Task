import re
from datetime import datetime
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel


SQLALCHEMY_DATABASE_URL = "sqlite:///./properties.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class PropertyDB(Base):
    __tablename__ = "properties"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    type_area = Column(String)
    value_area = Column(String)
    price = Column(Float)
    price_sqft = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

class PropertyBase(BaseModel):
    title: str
    type_area: str
    value_area: str
    price: float


class PropertyCreate(PropertyBase):
    pass


class Property(PropertyBase):
    id: int
    price_sqft: float
    created_at: datetime

    class Config:
        from_attributes = True 

app = FastAPI()

def get_db():
    """
    Dependency to get a database session for a request.
    Ensures the session is closed after the request is finished.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def calculate_price_sqft(value_area: str, price: float, title: str) -> float:
    """
    Parses an area string, converts units to square feet, and calculates the price per square foot.
    Raises HTTPException on validation failure.
    """
    # Regex to extract numeric value and unit
    match = re.match(r'^\s*([0-9\.]+)\s*(\w*)\s*$', value_area.lower())
    if not match:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid area format for property '{title}': '{value_area}'"
        )

    value_str, unit = match.groups()
    try:
        area_value = float(value_str)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Could not parse numeric area for '{title}': '{value_str}'"
        )
    
    area_in_sqft = area_value
    if unit in ['yrds', 'yrd', 'yard', 'sqyd']:
        area_in_sqft = area_value * 9.0  # 1 sq yard = 9 sq feet

    if area_in_sqft <= 0:
        raise HTTPException(
            status_code=400,
            detail=f"Non-positive area calculated for '{title}'"
        )

    return round(price / area_in_sqft, 2)


@app.post("/properties/", response_model=Property, status_code=201)
def create_property(prop: PropertyCreate, db: Session = Depends(get_db)):
    """
    Create a new property in the database.
    The `price_sqft` is calculated automatically before saving.
    """
    price_sqft = calculate_price_sqft(prop.value_area, prop.price, prop.title)
    db_property = PropertyDB(**prop.dict(), price_sqft=price_sqft)
    db.add(db_property)
    db.commit()
    db.refresh(db_property)
    return db_property


@app.get("/properties/{property_id}", response_model=Property)
def read_property(property_id: int, db: Session = Depends(get_db)):
    """
    Retrieve a single property by its unique ID.
    """
    db_property = db.query(PropertyDB).filter(PropertyDB.id == property_id).first()
    if db_property is None:
        raise HTTPException(status_code=404, detail="Property not found")
    return db_property


@app.get("/properties/", response_model=List[Property])
def read_properties(
    type_area: Optional[str] = Query(None, description="Filter by area type (e.g., 'Carpet')"),
    min_price: Optional[float] = Query(None, description="Filter by minimum total price"),
    max_price: Optional[float] = Query(None, description="Filter by maximum total price"),
    sort_by: str = Query("price_sqft", description="Field to sort by (e.g., 'price', 'price_sqft')"),
    order: str = Query("asc", description="Sort order: 'asc' or 'desc'"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Retrieve a list of properties with filtering, sorting, and pagination.
    """
    query = db.query(PropertyDB)
    if type_area:
        query = query.filter(PropertyDB.type_area.ilike(f"%{type_area}%"))
    if min_price is not None:
        query = query.filter(PropertyDB.price >= min_price)
    if max_price is not None:
        query = query.filter(PropertyDB.price <= max_price)

    sort_column = getattr(PropertyDB, sort_by, None)
    if sort_column is None:
        raise HTTPException(status_code=400, detail=f"Invalid sort field: {sort_by}")
    if order.lower() == 'desc':
        query = query.order_by(sort_column.desc())
    else:
        query = query.order_by(sort_column.asc())

    properties = query.offset(skip).limit(limit).all()
    return properties


@app.put("/properties/{property_id}", response_model=Property)
def update_property(property_id: int, prop: PropertyCreate, db: Session = Depends(get_db)):
    """
    Update an existing property by its ID.
    `price_sqft` is recalculated if relevant fields change.
    """
    db_property = db.query(PropertyDB).filter(PropertyDB.id == property_id).first()
    if db_property is None:
        raise HTTPException(status_code=404, detail="Property not found")

    update_data = prop.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_property, key, value)
    db_property.price_sqft = calculate_price_sqft(
        db_property.value_area, db_property.price, db_property.title
    )

    db.commit()
    db.refresh(db_property)
    return db_property


@app.delete("/properties/{property_id}", status_code=200)
def delete_property(property_id: int, db: Session = Depends(get_db)):
    """
    Delete a property by its ID.
    """
    db_property = db.query(PropertyDB).filter(PropertyDB.id == property_id).first()
    if db_property is None:
        raise HTTPException(status_code=404, detail="Property not found")

    db.delete(db_property)
    db.commit()
    return {"message": f"Property with id {property_id} has been deleted successfully."}

