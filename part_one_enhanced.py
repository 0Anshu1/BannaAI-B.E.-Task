from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import re

app = FastAPI()

class Property(BaseModel):
    title: str
    type_area: str
    value_area: str 
    price: float
    price_sqft: Optional[float] = None

class PropertyList(BaseModel):
    properties: List[Property]

def process_and_sort_properties(data: PropertyList, reverse_sort: bool = False):
    if not data.properties:
        raise HTTPException(status_code=400, detail="No property data provided")

    for prop in data.properties:

        match = re.match(r'^\s*([0-9\.]+)\s*(\w*)\s*$', prop.value_area.lower())

        if not match:
            raise HTTPException(status_code=400, detail=f"Invalid area format for property '{prop.title}': '{prop.value_area}'")

        value_str, unit = match.groups()

        try:
            area_value = float(value_str)
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Could not parse numeric area for property '{prop.title}': '{value_str}'")

        area_in_sqft = area_value
        if unit in ['yrds', 'yrd', 'yard', 'sqyd']:
            area_in_sqft = area_value * 9.0
        
        if area_in_sqft <= 0:
            raise HTTPException(status_code=400, detail=f"Non-positive area calculated for property '{prop.title}'")

        if prop.price_sqft is None:
            prop.price_sqft = round(prop.price / area_in_sqft, 2)

    sorted_properties = sorted(
        data.properties,
        key=lambda x: x.price_sqft,
        reverse=reverse_sort
    )
    
    result = [
        {
            "title": prop.title,
            "type_area": prop.type_area,
            "value_area": prop.value_area,
            "price": prop.price,
            "price_sqft": prop.price_sqft
        }
        for prop in sorted_properties
    ]

    return {"sorted_properties": result}

@app.post("/final")
def sort_properties_ascending(data: PropertyList):
    return process_and_sort_properties(data, reverse_sort=False)

@app.post("/final/desc")
def sort_properties_descending(data: PropertyList):
    return process_and_sort_properties(data, reverse_sort=True)