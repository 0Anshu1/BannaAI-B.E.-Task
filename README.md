# Task Overview

Create a FastAPI for sorting the properties in the sorted order based on the price per square feet , extending the api for a database connection , CRUD operations and filtering.

---

## Solution Overview

The solution is divided into **two main parts**:

- **Part 1:** Stateless in-memory sorting API  
- **Part 2:** Full-featured persistent CRUD API using SQLite

Additionally, the repository includes:
- A **sample dataset** (`ahmedabad_property_data`) used for reference , this is available on kaggle.
- **Sample test cases** to validate both API versions (`sample_testcase_p1`, `sample_testcase_p1_enhanced`).

---

## Project Structure
 ```
├── ahmedabad_property_data/             # Contains CSV dataset of Ahmedabad house pricing data
│   └── ahmedabad_house_pricing.csv      # Source reference for property fields
│
├── sample_testcase_p1/                  # Test cases for part_one.py (price_sqft mandatory)
│   
├── sample_testcase_p1_enhanced/         # Test cases for part_one_enhanced.py (price_sqft optional)
│   
├── part_one.py                          # Basic in-memory sorting API
├── part_one_enhanced.py                 # Enhanced version with dynamic price_sqft
├── part_two.py                          # Full CRUD API with SQLite
├── properties.db                        # Auto-generated SQLite database
└── README.md                            # Documentation file
```
---

## Data Source: Ahmedabad Property Dataset
The **Ahmedabad Property Data CSV** file serves as the reference dataset for defining the property input fields (like `title`, `type_area`, `value_area`, `price`, etc.).  
This real-world dataset helped ensure that the API structure and fields closely resemble actual property data used in housing and real-estate listings.

---

## Part 1: In-Memory Property Sorting API

### Versions
1. **part_one.py** – Requires `price_sqft` in every request.  
2. **part_one_enhanced.py** – Automatically calculates `price_sqft` if missing.

### Features
- In-memory sorting, no database required.
- Unit parsing for values like `"1200 sqft"` or `"500 yrds"`.
- Ascending (`/final`) and descending (`/final/desc`) sorting endpoints.
- Input validation using **Pydantic**.
- Enhanced version dynamically computes `price_sqft` from `price` and `value_area`.

---

## Part 2: Full CRUD API with SQLite

### Features
- Persistent **SQLite** database (`properties.db`).
- Create, Read, Update, and Delete property listings.
- Advanced filtering by `type_area`, `min_price`, and `max_price`.
- Sorting by any field (e.g., `price`, `price_sqft`, `created_at`).
- Pagination via `skip` and `limit`.
- Logic reuse from Part 1 for area parsing and price computation.

---

## Testing the APIs

### Sample Test Cases
- `sample_testcase_p1` → Tests endpoints of `part_one.py`
- `sample_testcase_p1_enhanced` → Tests endpoints of `part_one_enhanced.py`

You can use tools like **Postman** or **FastAPI’s Swagger UI** to test, or simply run:

`uvicorn part_one:app --reload`
# or
`uvicorn part_one_enhanced:app --reload`
# or
`uvicorn part_two:app --reload`

## Setup Instructions

### 1. Prerequisites
- Python 3.8+

### 2. Create a Virtual Environment
**Windows:**
`python -m venv venv
venv\\Scripts\\activate
`

**macOS/Linux:**
`python3 -m venv venv
source venv/bin/activate
`

### 3. Install Dependencies
`pip install fastapi[all] sqlalchemy pydantic`

---

## Run the Application

### Run Basic In-Memory API
`uvicorn part_one:app --reload
`

### Run Enhanced In-Memory API
`uvicorn part_one_enhanced:app --reload
`

### Run Full CRUD API
`uvicorn part_two:app --reload`

---

## Part 1 — API Usage and Endpoints

| Method | Endpoint | Description |
|---------|-----------|-------------|
| POST | `/final` | Sort properties ascending by `price_sqft` |
| POST | `/final/desc` | Sort properties descending by `price_sqft` |

### Request Example — `part_one.py`
`
{
  "properties": [
    {
      "title": "Apartment",
      "type_area": "Carpet",
      "value_area": "1200 sqft",
      "price": 7200000,
      "price_sqft": 6000
    },
    {
      "title": "Mansion",
      "type_area": "Plot",
      "value_area": "500 yrds",
      "price": 45000000,
      "price_sqft": 10000
    }
  ]
}
`

### Request Example — `part_one_enhanced.py`
`
{
  "properties": [
    { "title": "Mansion", "type_area": "Plot", "value_area": "500 yrds", "price": 45000000 },
    { "title": "Apartment", "type_area": "Carpet", "value_area": "1200 sqft", "price": 7200000 }
  ]
}
`

---

## Part 2: Full CRUD API with SQLite Database

### Features
- Persistent **SQLite** database (`properties.db`)
- Full CRUD operations
- Filtering (`type_area`, `min_price`, `max_price`)
- Sorting by any field (`price`, `price_sqft`, `created_at`)
- Pagination (`skip`, `limit`)
- Logic reuse from Part 1 for parsing and calculations

---

## Part 2 — API Usage and Endpoints

| Method | Endpoint | Description |
|---------|-----------|-------------|
| **POST** | `/properties/` | Create a new property |
| **GET** | `/properties/{id}` | Retrieve a property by ID |
| **GET** | `/properties/` | Retrieve all properties (filter/sort/paginate) |
| **PUT** | `/properties/{id}` | Update an existing property |
| **DELETE** | `/properties/{id}` | Delete a property |

### Example 1 — Create Property
**Request:**
`
{
  "title": "Luxury Penthouse",
  "type_area": "Carpet",
  "value_area": "3000 sqft",
  "price": 50000000
}
`

**Response (201 Created):**
`
{
  "title": "Luxury Penthouse",
  "type_area": "Carpet",
  "value_area": "3000 sqft",
  "price": 50000000,
  "id": 1,
  "price_sqft": 16666.67,
  "created_at": "2025-10-19T11:00:00.123456"
}
`

### Example 2 — Filtered and Sorted Properties
**Request:**  
`
GET http://127.0.0.1:8000/properties/?type_area=Carpet&sort_by=price&order=desc
`

**Response:**
`
[
  {
    "title": "Luxury Penthouse",
    "type_area": "Carpet",
    "value_area": "3000 sqft",
    "price": 50000000,
    "id": 1,
    "price_sqft": 16666.67,
    "created_at": "2025-10-19T11:00:00.123456"
  },
  {
    "title": "Apartment",
    "type_area": "Carpet",
    "value_area": "1200 sqft",
    "price": 7200000,
    "id": 2,
    "price_sqft": 6000,
    "created_at": "2025-10-19T11:05:00.789012"
  }
]
`

## Testing
You can validate endpoints using:
- **Swagger UI**  
- **Postman**  
- JSON test files under `sample_testcase_p1` and `sample_testcase_p1_enhanced`

---
