from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter, Request
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List
import uuid
from datetime import datetime, timezone


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env', override=True)
load_dotenv(Path.cwd() / '.env', override=True)

# MongoDB connection
mongo_url = os.environ.get('MONGO_URL', 'mongodb+srv://haradjiarchie_db_user:C7woj37dGRxzaZYv@cluster0.dp7fuof.mongodb.net/?appName=Cluster0')
db_name = os.environ.get('DB_NAME', 'test_database')

client = AsyncIOMotorClient(mongo_url)
db = client[db_name]

# Create the main app without a prefix
app = FastAPI()
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

# Include the router in the main app


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "*",
        "mongodb+srv://haradjiarchie_db_user:C7woj37dGRxzaZYv@cluster0.dp7fuof.mongodb.net/?appName=Cluster0",
        "http://127.0.0.1:5500", # Default VS Code Live Server address
        "http://localhost:5500"
        
                              # For local development testing
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global database variables
client = None
db = None

# Grab config info from environment variables
mongo_url = os.environ.get('MONGO_URL', 'mongodb+srv://haradjiarchie_db_user:C7woj37dGRxzaZYv@cluster0.dp7fuof.mongodb.net/?appName=Cluster0')
db_name = os.environ.get('DB_NAME', 'test_database')

# Define the lifespan behavior
@asynccontextmanager
async def lifespan(app: FastAPI):
    # This runs when the server starts up (inside the correct event loop!)
    app.state.mongo_client = AsyncIOMotorClient(mongo_url)
    app.state.db = app.state.mongo_client[db_name]
    print("Successfully attached MongoDB Client to the active event loop!")
    yield
    # This runs when the server shuts down
    app.state.mongo_client.close()

# Pass the lifespan to your FastAPI instance


cors_origins_str = os.environ.get("CORS_ORIGINS", "*")
origins = [origin.strip() for origin in cors_origins_str.split(",") if origin.strip()]





# ---------- Static menu data ----------
MENU_DATA = [
    {
        "category": "Special Series",
        "note": "All drinks 55 php",
        "subgroups": [
            {
                "name": "Shiro Series",
                "items": [
                    {"name": "White Mocha", "price_solo": 55, "price_jumbo": None},
                    {"name": "Spanish Latte", "price_solo": 55, "price_jumbo": None},
                    {"name": "Kape Tisoy", "price_solo": 55, "price_jumbo": None},
                ],
            },
            {
                "name": "Choco Series",
                "items": [
                    {"name": "Cookie Monster", "price_solo": 55, "price_jumbo": None},
                    {"name": "Choco Duo", "price_solo": 55, "price_jumbo": None},
                    {"name": "Dark Mocha", "price_solo": 55, "price_jumbo": None},
                ],
            },
        ],
    },
    {
        "category": "Iced Lattes",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Signature Cheesu", "price_solo": 39, "price_jumbo": 49},
            {"name": "Mocha Blanca", "price_solo": 39, "price_jumbo": 49},
            {"name": "Caramel Macchiato", "price_solo": 39, "price_jumbo": 49},
            {"name": "Salted Caramel", "price_solo": 39, "price_jumbo": 49},
            {"name": "Chocolate", "price_solo": 39, "price_jumbo": 49},
            {"name": "Matcha Latte", "price_solo": 39, "price_jumbo": 49},
            {"name": "Matcha Blanca", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Amerikano",
        "note": "Solo: 29 php | Jumbo: 39 php",
        "items": [
            {"name": "Original", "price_solo": 29, "price_jumbo": 39},
            {"name": "Caramel", "price_solo": 29, "price_jumbo": 39},
            {"name": "Chocolate", "price_solo": 29, "price_jumbo": 39},
            {"name": "Blanca", "price_solo": 29, "price_jumbo": 39},
        ],
    },
    {
        "category": "Bubble Teas",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Cheesu Pearl", "price_solo": 39, "price_jumbo": 49},
            {"name": "Cookies and Cream", "price_solo": 39, "price_jumbo": 49},
            {"name": "Wintermelon", "price_solo": 39, "price_jumbo": 49},
            {"name": "Okinawa", "price_solo": 39, "price_jumbo": 49},
            {"name": "Matcha", "price_solo": 39, "price_jumbo": 49},
            {"name": "Hokkaido", "price_solo": 39, "price_jumbo": 49},
            {"name": "Chocolate", "price_solo": 39, "price_jumbo": 49},
            {"name": "Salted Caramel", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Non-Caffeine",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Iced Choco", "price_solo": 39, "price_jumbo": 49},
            {"name": "Strawberry Cheesu", "price_solo": 39, "price_jumbo": 49},
            {"name": "Cookies and Cream", "price_solo": 39, "price_jumbo": 49},
            {"name": "Blanca Cheesu", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Fruit Teas",
        "note": "Solo: 39 php | Jumbo: 49 php",
        "items": [
            {"name": "Grapes", "price_solo": 39, "price_jumbo": 49},
            {"name": "Tropical Berries", "price_solo": 39, "price_jumbo": 49},
            {"name": "Lychee", "price_solo": 39, "price_jumbo": 49},
            {"name": "Green Apple", "price_solo": 39, "price_jumbo": 49},
            {"name": "Fuji Apple", "price_solo": 39, "price_jumbo": 49},
            {"name": "Strawberry", "price_solo": 39, "price_jumbo": 49},
        ],
    },
    {
        "category": "Hot Drinks (12oz)",
        "note": "39 php each",
        "items": [
            {"name": "Barako", "price_solo": 39, "price_jumbo": None},
            {"name": "Hot Choco", "price_solo": 39, "price_jumbo": None},
            {"name": "Caramel", "price_solo": 39, "price_jumbo": None},
            {"name": "Cheesu", "price_solo": 39, "price_jumbo": None},
            {"name": "Matcha", "price_solo": 39, "price_jumbo": None},
            {"name": "Blanca", "price_solo": 39, "price_jumbo": None},
        ],
    },
    {
        "category": "Add-Ons",
        "note": "Optional extras",
        "items": [
            {"name": "Espresso Shot", "price_solo": 5, "price_jumbo": None},
            {"name": "Pearls", "price_solo": 10, "price_jumbo": None},
            {"name": "Crystals", "price_solo": 10, "price_jumbo": None},
            {"name": "Cream Puff", "price_solo": 10, "price_jumbo": None},
        ],
    },
]

# ---------- Models ----------
class OrderItem(BaseModel):
    name: str
    category: str
    size: str  # "Solo" | "Jumbo" | "Regular"
    price: int
    quantity: int

class OrderCreate(BaseModel):
    customer_name: str
    contact: str
    notes: Optional[str] = ""
    items: List[OrderItem]

class Order(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    customer_name: str
    contact: str
    notes: Optional[str] = ""
    items: List[OrderItem]
    total: int
    status: str = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# ---------- Routes ----------
@api_router.get("/")
async def root():
    return {"message": "KKOPi.Tea API is running"}

@api_router.get("/menu")
async def get_menu():
    return {"menu": MENU_DATA}

@api_router.post("/orders", response_model=Order)
async def create_order(payload: OrderCreate, request: Request):
    if not payload.items:
        raise HTTPException(status_code=400, detail="Order must contain at least one item")

    total = sum(item.price * item.quantity for item in payload.items)
    order = Order(
        customer_name=payload.customer_name.strip(),
        contact=payload.contact.strip(),
        notes=(payload.notes or "").strip(),
        items=payload.items,
        total=total,
    )

    doc = order.model_dump()
    await request.app.state.db.orders.insert_one(doc)
    return order

@api_router.get("/orders", response_model=List[Order])
async def list_orders(request: Request):
    docs = await request.app.state.db.orders.find({}, {"_id": 0}).sort("created_at", -1).to_list(500)
    return docs

@api_router.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: str, request: Request):
    doc = await request.app.state.db.orders.find_one({"id": order_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Order not found")
    return doc

# Register router and CORS middleware
app.include_router(api_router)


