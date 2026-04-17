import os
import asyncio
import json
import uuid
import time
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from motor.motor_asyncio import AsyncIOMotorClient
import pika
import httpx
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Orders Service")

MONGODB_URL = os.getenv('MONGODB_URL', 'mongodb://admin:admin@mongodb:27017')
RABBITMQ_URL = os.getenv('RABBITMQ_URL', 'amqp://guest:guest@rabbitmq:5672')
PRODUCTS_SERVICE_URL = os.getenv('PRODUCTS_SERVICE_URL', 'http://products-service:3001')

class OrderSchema(BaseModel):
    product_id: int
    quantity: int
    customer_email: str

# Database and MQ globals
client = AsyncIOMotorClient(MONGODB_URL)
db = client.orders_db
connection = None
channel = None

async def ensure_indexes():
    """Ensure MongoDB indexes are created."""
    try:
        await db.orders.create_index("order_id", unique=True)
        await db.orders.create_index("created_at")
        print("MongoDB indexes ensured")
    except Exception as e:
        print(f"Index creation warning: {e}")

@app.on_event("startup")
async def startup_db_client():
    global connection, channel
    # Connect to MongoDB
    for i in range(10):
        try:
            await client.admin.command('ping')
            print("MongoDB connected")
            await ensure_indexes()
            break
        except Exception as e:
            print(f"MongoDB connection attempt {i+1} failed: {e}")
            await asyncio.sleep(2)
    
    # Connect to RabbitMQ (blocking but we do it once)
    for i in range(10):
        try:
            params = pika.URLParameters(RABBITMQ_URL)
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            channel.exchange_declare(exchange='orders.exchange', exchange_type='topic', durable=True)
            # Declare main queue and binding to avoid message loss
            channel.queue_declare(queue='order.created', durable=True)
            channel.queue_bind(exchange='orders.exchange', queue='order.created', routing_key='order.*')
            print("RabbitMQ connected")
            break
        except Exception as e:
            print(f"RabbitMQ connection attempt {i+1} failed: {e}")
            await asyncio.sleep(2)

@app.on_event("shutdown")
def shutdown_db_client():
    if connection:
        connection.close()
    client.close()

@app.post("/orders")
async def create_order(order_data: OrderSchema):
    # 1. Fetch product details and check stock
    async with httpx.AsyncClient() as client_http:
        try:
            prod_resp = await client_http.get(f"{PRODUCTS_SERVICE_URL}/products/{order_data.product_id}")
            if prod_resp.status_code != 200:
                raise HTTPException(status_code=404, detail="Product not found")
            product = prod_resp.json()
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Products service unavailable: {e}")

    if product['stock'] < order_data.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")

    # 2. Prepare Order
    order_id = f"ORD-{int(time.time())}{uuid.uuid4().hex[:4]}"
    total_price = product['price'] * order_data.quantity
    
    new_order = {
        "order_id": order_id,
        "product_id": order_data.product_id,
        "product_name": product['name'],
        "quantity": order_data.quantity,
        "customer_email": order_data.customer_email,
        "total_price": total_price,
        "status": "confirmed",
        "created_at": datetime.utcnow().isoformat()
    }

    # 3. Save to MongoDB
    try:
        await db.orders.insert_one(new_order)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save order: {e}")

    # 4. Update Stock (Asynchronous call to Products Service)
    async with httpx.AsyncClient() as client_http:
        await client_http.put(
            f"{PRODUCTS_SERVICE_URL}/products/{order_data.product_id}/reduce-stock",
            json={"quantity": order_data.quantity}
        )

    # 5. Publish to RabbitMQ for Notifications
    if channel:
        try:
            # We must convert to serializable dict for JSON
            new_order_serializable = new_order.copy()
            new_order_serializable.pop('_id', None)
            
            channel.basic_publish(
                exchange='orders.exchange',
                routing_key='order.created',
                body=json.dumps(new_order_serializable),
                properties=pika.BasicProperties(delivery_mode=2) # Persistent
            )
        except Exception as e:
            print(f"Failed to publish message: {e}")

    return {"message": "Order created successfully", "order_id": order_id}

@app.get("/orders")
async def list_orders():
    # Convert MongoDB cursor to list and handle ObjectId
    orders_cursor = db.orders.find().sort("created_at", -1).limit(50)
    orders = []
    async for doc in orders_cursor:
        doc["_id"] = str(doc["_id"])
        orders.append(doc)
    return orders

@app.get("/health")
def health():
    return {"status": "ok", "service": "orders-service"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3002)
