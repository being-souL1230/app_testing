from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timedelta
import jwt
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# JWT Configuration
SECRET_KEY = "clixit-retailer-secret-key-2024"
ALGORITHM = "HS256"

# Helper function to convert ObjectId to string
def serialize_doc(doc):
    if doc and "_id" in doc:
        doc["_id"] = str(doc["_id"])
    return doc

# ============= Models =============

class ShopRegistration(BaseModel):
    shop_name: str
    category: str
    mobile: str
    address: str
    whatsapp: str
    opening_time: str
    closing_time: str

class OTPVerify(BaseModel):
    mobile: str
    otp: str

class Product(BaseModel):
    name: str
    price: float
    unit: str
    image: Optional[str] = None
    stock_quantity: Optional[int] = None
    in_stock: bool = True

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None
    unit: Optional[str] = None
    image: Optional[str] = None
    stock_quantity: Optional[int] = None
    in_stock: Optional[bool] = None

class OrderItem(BaseModel):
    product_id: str
    product_name: str
    quantity: int
    price: float
    unit: str

class Order(BaseModel):
    customer_name: str
    customer_mobile: str
    delivery_address: str
    items: List[OrderItem]
    total_amount: float
    delivery_fee: float
    special_instructions: Optional[str] = None
    status: str = "pending"  # pending, accepted, packed, ready, completed, rejected

class OrderStatusUpdate(BaseModel):
    status: str
    rejection_reason: Optional[str] = None

class ShopProfileUpdate(BaseModel):
    shop_name: Optional[str] = None
    address: Optional[str] = None
    whatsapp: Optional[str] = None
    opening_time: Optional[str] = None
    closing_time: Optional[str] = None
    shop_image: Optional[str] = None
    bank_account: Optional[str] = None
    ifsc_code: Optional[str] = None
    upi_id: Optional[str] = None

# ============= Auth Helpers =============

def create_token(mobile: str, retailer_id: str):
    payload = {
        "mobile": mobile,
        "retailer_id": retailer_id,
        "exp": datetime.utcnow() + timedelta(days=30)
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_retailer(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    token = authorization.replace("Bearer ", "")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        retailer_id = payload.get("retailer_id")
        if not retailer_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return retailer_id
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============= Routes =============

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Clixit Retailer API", "status": "running"}

@api_router.post("/auth/send-otp")
async def send_otp(mobile: str = Query(..., description="Mobile number")):
    """Demo OTP - accepts any mobile number"""
    return {"success": True, "message": "OTP sent successfully (Demo: use any 6-digit code)"}

@api_router.post("/auth/verify-otp")
async def verify_otp(data: OTPVerify):
    """Demo OTP verification - accepts any 6-digit code"""
    if len(data.otp) != 6 or not data.otp.isdigit():
        raise HTTPException(status_code=400, detail="Invalid OTP format")
    
    # Check if retailer exists
    retailer = await db.retailers.find_one({"mobile": data.mobile})
    
    if retailer:
        token = create_token(data.mobile, str(retailer["_id"]))
        return {
            "success": True,
            "token": token,
            "is_new_user": False,
            "retailer": serialize_doc(retailer)
        }
    else:
        return {
            "success": True,
            "is_new_user": True,
            "mobile": data.mobile
        }

@api_router.post("/auth/register")
async def register_shop(data: ShopRegistration):
    """Register new shop"""
    # Check if mobile already exists
    existing = await db.retailers.find_one({"mobile": data.mobile})
    if existing:
        raise HTTPException(status_code=400, detail="Mobile number already registered")
    
    retailer_data = {
        **data.dict(),
        "created_at": datetime.utcnow(),
        "is_active": True,
        "bank_account": None,
        "ifsc_code": None,
        "upi_id": None,
        "shop_image": None
    }
    
    result = await db.retailers.insert_one(retailer_data)
    retailer_id = str(result.inserted_id)
    
    token = create_token(data.mobile, retailer_id)
    
    retailer_data["_id"] = retailer_id
    return {
        "success": True,
        "token": token,
        "retailer": retailer_data
    }

@api_router.get("/retailer/profile")
async def get_profile(retailer_id: str = Depends(get_current_retailer)):
    """Get retailer profile"""
    retailer = await db.retailers.find_one({"_id": ObjectId(retailer_id)})
    if not retailer:
        raise HTTPException(status_code=404, detail="Retailer not found")
    return serialize_doc(retailer)

@api_router.put("/retailer/profile")
async def update_profile(data: ShopProfileUpdate, retailer_id: str = Depends(get_current_retailer)):
    """Update retailer profile"""
    update_data = {k: v for k, v in data.dict().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    update_data["updated_at"] = datetime.utcnow()
    
    await db.retailers.update_one(
        {"_id": ObjectId(retailer_id)},
        {"$set": update_data}
    )
    
    retailer = await db.retailers.find_one({"_id": ObjectId(retailer_id)})
    return {"success": True, "retailer": serialize_doc(retailer)}

# ============= Product Routes =============

@api_router.post("/products")
async def add_product(product: Product, retailer_id: str = Depends(get_current_retailer)):
    """Add a new product"""
    product_data = {
        **product.dict(),
        "retailer_id": retailer_id,
        "created_at": datetime.utcnow()
    }
    
    result = await db.products.insert_one(product_data)
    product_data["_id"] = str(result.inserted_id)
    
    return {"success": True, "product": product_data}

@api_router.get("/products")
async def get_products(retailer_id: str = Depends(get_current_retailer)):
    """Get all products for retailer"""
    products = await db.products.find({"retailer_id": retailer_id}).to_list(1000)
    return [serialize_doc(p) for p in products]

@api_router.get("/products/{product_id}")
async def get_product(product_id: str, retailer_id: str = Depends(get_current_retailer)):
    """Get a single product"""
    product = await db.products.find_one({
        "_id": ObjectId(product_id),
        "retailer_id": retailer_id
    })
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return serialize_doc(product)

@api_router.put("/products/{product_id}")
async def update_product(
    product_id: str,
    product_update: ProductUpdate,
    retailer_id: str = Depends(get_current_retailer)
):
    """Update a product"""
    update_data = {k: v for k, v in product_update.dict().items() if v is not None}
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    update_data["updated_at"] = datetime.utcnow()
    
    result = await db.products.update_one(
        {"_id": ObjectId(product_id), "retailer_id": retailer_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    
    product = await db.products.find_one({"_id": ObjectId(product_id)})
    return {"success": True, "product": serialize_doc(product)}

@api_router.delete("/products/{product_id}")
async def delete_product(product_id: str, retailer_id: str = Depends(get_current_retailer)):
    """Delete a product"""
    result = await db.products.delete_one({
        "_id": ObjectId(product_id),
        "retailer_id": retailer_id
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Product not found")
    
    return {"success": True, "message": "Product deleted"}

# ============= Order Routes =============

@api_router.post("/orders/demo")
async def create_demo_order(retailer_id: str = Depends(get_current_retailer)):
    """Create a demo order for testing"""
    # Get some products from the retailer
    products = await db.products.find({"retailer_id": retailer_id}).to_list(3)
    
    if not products:
        raise HTTPException(status_code=400, detail="Add products first")
    
    # Create demo order items
    items = []
    total = 0
    for p in products[:2]:  # Use first 2 products
        quantity = 2
        price = p["price"]
        items.append({
            "product_id": str(p["_id"]),
            "product_name": p["name"],
            "quantity": quantity,
            "price": price,
            "unit": p["unit"]
        })
        total += price * quantity
    
    delivery_fee = 20.0
    
    order_data = {
        "retailer_id": retailer_id,
        "customer_name": "Demo Customer",
        "customer_mobile": "9876543210",
        "delivery_address": "A-101, Green Valley Society, Sector 12",
        "items": items,
        "total_amount": total,
        "delivery_fee": delivery_fee,
        "grand_total": total + delivery_fee,
        "special_instructions": "Please pack carefully",
        "status": "pending",
        "created_at": datetime.utcnow()
    }
    
    result = await db.orders.insert_one(order_data)
    order_data["_id"] = str(result.inserted_id)
    
    return {"success": True, "order": order_data}

@api_router.get("/orders")
async def get_orders(
    status: Optional[str] = None,
    retailer_id: str = Depends(get_current_retailer)
):
    """Get all orders for retailer"""
    query = {"retailer_id": retailer_id}
    if status:
        query["status"] = status
    
    orders = await db.orders.find(query).sort("created_at", -1).to_list(1000)
    return [serialize_doc(o) for o in orders]

@api_router.get("/orders/{order_id}")
async def get_order(order_id: str, retailer_id: str = Depends(get_current_retailer)):
    """Get a single order"""
    order = await db.orders.find_one({
        "_id": ObjectId(order_id),
        "retailer_id": retailer_id
    })
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return serialize_doc(order)

@api_router.put("/orders/{order_id}/status")
async def update_order_status(
    order_id: str,
    status_update: OrderStatusUpdate,
    retailer_id: str = Depends(get_current_retailer)
):
    """Update order status"""
    update_data = {
        "status": status_update.status,
        "updated_at": datetime.utcnow()
    }
    
    if status_update.status == "rejected" and status_update.rejection_reason:
        update_data["rejection_reason"] = status_update.rejection_reason
    
    result = await db.orders.update_one(
        {"_id": ObjectId(order_id), "retailer_id": retailer_id},
        {"$set": update_data}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = await db.orders.find_one({"_id": ObjectId(order_id)})
    return {"success": True, "order": serialize_doc(order)}

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(retailer_id: str = Depends(get_current_retailer)):
    """Get dashboard statistics"""
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Get today's orders
    today_orders = await db.orders.find({
        "retailer_id": retailer_id,
        "created_at": {"$gte": today_start}
    }).to_list(1000)
    
    # Calculate stats
    stats = {
        "pending": 0,
        "accepted": 0,
        "packed": 0,
        "completed": 0,
        "total_orders_today": len(today_orders),
        "total_earnings_today": 0
    }
    
    for order in today_orders:
        status = order.get("status", "pending")
        if status in stats:
            stats[status] += 1
        if status == "completed":
            stats["total_earnings_today"] += order.get("grand_total", 0)
    
    # Get total products
    product_count = await db.products.count_documents({"retailer_id": retailer_id})
    stats["total_products"] = product_count
    
    return stats

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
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
