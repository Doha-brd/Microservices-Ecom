import os
import time
import mysql.connector
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Products Service")

# Database connection configuration
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'mysql'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'root'),
    'database': os.getenv('DB_NAME', 'products_db'),
}

def get_db_connection():
    max_retries = 5
    retries = 0
    while retries < max_retries:
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            return conn
        except mysql.connector.Error as err:
            retries += 1
            print(f"Database connection attempt {retries} failed: {err}")
            time.sleep(2)
    raise Exception("Could not connect to the database after multiple attempts")

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT PRIMARY KEY AUTO_INCREMENT,
            name VARCHAR(255) NOT NULL UNIQUE,
            price DECIMAL(10, 2) NOT NULL,
            stock INT NOT NULL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()

# Models
class Product(BaseModel):
    id: Optional[int] = None
    name: str
    price: float
    stock: int = 0

class StockUpdate(BaseModel):
    quantity: int

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/products", response_model=List[Product])
def get_products():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return products

@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.post("/products", response_model=Product, status_code=201)
def create_product(product: Product):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s)",
            (product.name, product.price, product.stock)
        )
        conn.commit()
        product.id = cursor.lastrowid
        return product
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=400, detail=str(err))
    finally:
        cursor.close()
        conn.close()

@app.put("/products/{product_id}/reduce-stock")
def reduce_stock(product_id: int, update: StockUpdate):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    try:
        cursor.execute("SELECT stock FROM products WHERE id = %s", (product_id,))
        row = cursor.fetchone()
        
        if not row:
            raise HTTPException(status_code=404, detail="Product not found")
        
        current_stock = row['stock']
        if current_stock < update.quantity:
            raise HTTPException(status_code=400, detail="Insufficient stock")
        
        new_stock = current_stock - update.quantity
        cursor.execute("UPDATE products SET stock = %s WHERE id = %s", (new_stock, product_id))
        conn.commit()
        
        return {"id": product_id, "new_stock": new_stock}
    except mysql.connector.Error as err:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(err))
    finally:
        cursor.close()
        conn.close()

@app.put("/products/{product_id}/stock")
def update_stock(product_id: int, update: StockUpdate):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT stock FROM products WHERE id = %s", (product_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Product not found")
        
        current_stock = row['stock']
        new_stock = current_stock + update.quantity
        if new_stock < 0:
            raise HTTPException(status_code=400, detail="Insufficient stock")
            
        cursor.execute("UPDATE products SET stock = %s WHERE id = %s", (new_stock, product_id))
        conn.commit()
        return {"id": product_id, "newStock": new_stock}
    finally:
        cursor.close()
        conn.close()

@app.get("/health")
def health_check():
    return {"status": "OK"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 3001)))
