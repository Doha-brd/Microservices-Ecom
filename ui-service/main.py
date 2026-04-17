import os
import httpx
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

PRODUCTS_SERVICE_URL = os.getenv('PRODUCTS_SERVICE_URL', 'http://products-service:3001')
ORDERS_SERVICE_URL = os.getenv('ORDERS_SERVICE_URL', 'http://orders-service:3002')

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    async with httpx.AsyncClient() as client:
        try:
            products_resp = await client.get(f"{PRODUCTS_SERVICE_URL}/products")
            products = products_resp.json()
        except Exception as e:
            print(f"Error fetching products: {e}")
            products = []

        try:
            orders_resp = await client.get(f"{ORDERS_SERVICE_URL}/orders")
            orders = orders_resp.json()
            orders.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        except Exception as e:
            print(f"Error fetching orders: {e}")
            orders = []

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "products": products,
            "orders": orders,
            "title": "Cloud Dashboard"
        }
    )

@app.post("/add-product")
async def add_product(name: str = Form(...), price: float = Form(...), stock: int = Form(...)):
    async with httpx.AsyncClient() as client:
        try:
            await client.post(f"{PRODUCTS_SERVICE_URL}/products", json={
                "name": name,
                "price": price,
                "stock": stock
            })
        except Exception as e:
            print(f"Error adding product: {e}")
    return RedirectResponse(url="/", status_code=303)

@app.post("/create-order")
async def create_order(product_id: int = Form(...), quantity: int = Form(...), customer_email: str = Form(...)):
    async with httpx.AsyncClient() as client:
        try:
            await client.post(f"{ORDERS_SERVICE_URL}/orders", json={
                "product_id": product_id,
                "quantity": quantity,
                "customer_email": customer_email
            })
        except Exception as e:
            print(f"Error creating order: {e}")
    return RedirectResponse(url="/", status_code=303)

@app.get("/health")
def health():
    return {"status": "OK"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)
