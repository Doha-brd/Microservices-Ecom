# Cloud-Native E-Commerce Application

A complete microservices-based order management system with asynchronous messaging, containerized with Docker, and orchestrated with Kubernetes.

## 📋 Project Overview

This application demonstrates a cloud-native architecture for an e-commerce platform with the following components:

- **Products Service** - REST API for product catalog management with MySQL database
- **Orders Service** - Order processing with MongoDB persistence and RabbitMQ event publishing
- **Notifications Service** - Asynchronous message consumer for order confirmations with dead-letter queue
- **API Gateway** - Nginx reverse proxy for routing and CORS handling
- **Message Queue** - RabbitMQ for event-driven communication
- **Databases** - MySQL (Products) and MongoDB (Orders)
- **UI Service** - Python-based web dashboard for data visualization and management

## 🏗️ Architecture

### Microservices Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    API Gateway (Nginx)                  │
│                      Port: 80                           │
└─────────────┬───────────────────┬───────────────────────┘
              │                   │
         /api/products        /api/orders
              │                   │
    ┌─────────▼────┐    ┌────────▼─────────┐
    │   Products   │    │     Orders       │
    │  Service     │    │    Service       │
    │ Port: 3001   │    │   Port: 3002     │
    └──────┬───────┘    └────────┬─────────┘
           │                     │
     ┌─────▼──────┐     ┌────────▼──────────┐
     │   MySQL    │     │    MongoDB        │
     │ Port: 3306 │     │  Port: 27017      │
     └────────────┘     └───────────────────┘
                             │
                    ┌────────▼──────────┐
                    │    RabbitMQ       │
                    │ AMQP: 5672        │
                    │ UI: 15672         │
                    └──────────┬────────┘
                               │
                    ┌──────────▼─────────┐
                    │  Notifications     │
                    │    Service         │
                    └────────────────────┘
```

### Kubernetes Architecture Diagram

```
      Internet
         │
    ┌────▼────┐
    │ Ingress │ (Nginx Ingress Controller)
    └────┬────┘
         │
    ┌────┴──────────────────────────┐
    │          K8s Cluster          │
    │  ┌─────────────────────────┐  │
    │  │     Service (ClusterIP) │  │
    │  └────┬────────────┬───────┘  │
    │       │            │          │
    │  ┌────▼────┐  ┌────▼────┐     │
    │  │ Pods x2 │  │ Pods x2 │     │
    │  │(Products)│  │ (Orders) │<───┐ (HPA: Scale 2-5)
    │  └────┬────┘  └────┬────┘     │
    └───────┼────────────┼──────────┘
            │            │
      ┌─────▼──────┐  ┌──▼──┐
      │  MySQL Pod │  │MongoDB Pod
      └────────────┘  └─────┘
```

### Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| API Gateway | Nginx | 1.24 |
| Products Service | Python + FastAPI | 3.11 |
| Orders Service | Python + FastAPI | 3.11 |
| Notifications | Python | 3.11 |
| Database (Products) | MySQL | 8.0 |
| Database (Orders) | MongoDB | 6.0 |
| Message Queue | RabbitMQ | 3.12 |
| Container Runtime | Docker | Latest |
| Orchestration | Kubernetes | Latest |

## 📦 Project Structure

```
ControleCloud/
├── products-service/
│   ├── requirements.txt
│   ├── main.py
│   ├── Dockerfile
│   └── .env
├── orders-service/
│   ├── requirements.txt
│   ├── main.py
│   ├── Dockerfile
│   └── .env
├── notifications-service/
│   ├── requirements.txt
│   ├── consumer.py
│   ├── Dockerfile
│   └── .env
├── gateway/
│   ├── nginx.conf
│   └── Dockerfile
├── ui-service/
│   ├── templates/
│   ├── static/
│   ├── main.py
│   ├── Dockerfile
│   └── requirements.txt
├── kubernetes/
│   ├── products-deployment.yaml
│   ├── products-service.yaml
│   ├── products-configmap.yaml
│   ├── orders-deployment.yaml
│   ├── orders-service.yaml
│   ├── orders-configmap.yaml
│   ├── orders-hpa.yaml
│   ├── secrets.yaml
│   └── ingress.yaml
├── docker-compose.yml
└── README.md
```

## 🚀 Quick Start with Docker Compose

### Prerequisites

- Docker Desktop installed (includes Docker and Docker Compose)
- 4 GB RAM minimum
- Port 80, 3001, 3002, 3306, 27017, 5672, 15672 available

### Running Locally

1. **Build and start all services:**
   ```bash
   docker-compose up --build
   ```

2. **Initialize sample data** (in another terminal):
   ```bash
   # Add some sample products
   curl -X POST http://localhost/api/products \
     -H "Content-Type: application/json" \
     -d '{"name":"Laptop","price":999.99,"stock":50}'

   curl -X POST http://localhost/api/products \
     -H "Content-Type: application/json" \
     -d '{"name":"Mouse","price":29.99,"stock":200}'
   ```

3. **View RabbitMQ Management UI:**
   - Open http://localhost:15672
   - Username: `guest`
   - Password: `guest`

## 📡 API Endpoints

### Products Service (Port 3001)

**List all products:**
```bash
GET /products
```
Response:
```json
[
  {"id": 1, "name": "Laptop", "price": 999.99, "stock": 50},
  {"id": 2, "name": "Mouse", "price": 29.99, "stock": 200}
]
```

**Get product by ID:**
```bash
GET /products/:id
```

**Create a new product:**
```bash
POST /products
Content-Type: application/json

{
  "name": "Keyboard",
  "price": 79.99,
  "stock": 100
}
```

**Update product stock:**
```bash
PUT /products/:id/stock
Content-Type: application/json

{"quantity": -5}  # Negative to reduce, positive to increase
```

**Health check:**
```bash
GET /health
```

### Orders Service (Port 3002)

**Create a new order:**
```bash
POST /orders
Content-Type: application/json

{
  "product_id": 1,
  "quantity": 2,
  "customer_email": "customer@example.com"
}
```
Response:
```json
{
  "success": true,
  "order_id": "ORD-1626548942123",
  "product_id": 1,
  "product_name": "Laptop",
  "quantity": 2,
  "price_per_unit": 999.99,
  "total_price": 1999.98,
  "customer_email": "customer@example.com",
  "status": "pending",
  "created_at": "2024-04-15T10:30:00Z"
}
```

**List all orders:**
```bash
GET /orders
```

**Get order details:**
```bash
GET /orders/:order_id
```

**Health check:**
```bash
GET /health
```

## 🔄 Message Flow

1. Client creates an order via `POST /api/orders`
2. Orders Service validates stock with Products Service
3. Orders Service saves order to MongoDB
4. Orders Service publishes `order.created` event to RabbitMQ
5. Notifications Service consumes the message
6. Notifications Service logs confirmation and order details
7. Failed messages go to dead-letter queue (DLQ)

## 🐳 Docker Compose Services

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| mysql | mysql:8.0-alpine | 3306 | Products database |
| mongodb | mongo:6.0-alpine | 27017 | Orders database |
| rabbitmq | rabbitmq:3.12-management-alpine | 5672, 15672 | Message queue |
| products-service | Built from products-service/ | 3001 | Product CRUD API |
| orders-service | Built from orders-service/ | 3002 | Order processing |
| ui-service | Built from ui-service/ | 3000 | Web UI Dashboard |
| notifications-service | Built from notifications-service/ | - | Event consumer |
| gateway | Built from gateway/ | 80 | Reverse proxy |

## ☸️ Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (Minikube, Kind, or cloud-managed)
- kubectl CLI configured
- Docker images pushed to registry or loaded into cluster

### Setup Instructions

1. **Load images into Minikube** (if using Minikube):
   ```bash
   docker-compose build
   minikube image load products-service:latest
   minikube image load orders-service:latest
   minikube image load notifications-service:latest
   minikube image load api-gateway:latest
   ```

2. **Apply Kubernetes manifests:**
   ```bash
   # Apply secrets first
   kubectl apply -f kubernetes/secrets.yaml

   # Apply products service
   kubectl apply -f kubernetes/products-configmap.yaml
   kubectl apply -f kubernetes/products-deployment.yaml
   kubectl apply -f kubernetes/products-service.yaml

   # Apply orders service with HPA
   kubectl apply -f kubernetes/orders-configmap.yaml
   kubectl apply -f kubernetes/orders-deployment.yaml
   kubectl apply -f kubernetes/orders-service.yaml
   kubectl apply -f kubernetes/orders-hpa.yaml

   # Apply ingress controller
   kubectl apply -f kubernetes/ingress.yaml
   ```

3. **Verify deployments:**
   ```bash
   kubectl get deployments
   kubectl get services
   kubectl get pods
   kubectl get hpa
   ```

4. **Port forward to access:**
   ```bash
   kubectl port-forward svc/products-service 3001:3001
   kubectl port-forward svc/orders-service 3002:3002
   ```

### Kubernetes Features

- **Deployments**: 2 initial replicas per service
- **Services**: ClusterIP for internal communication
- **ConfigMaps**: Non-sensitive configuration (database host, service URLs)
- **Secrets**: Sensitive data (database passwords, RabbitMQ credentials)
- **Health Checks**:
  - Liveness probe: Ensures pod is alive every 10 seconds
  - Readiness probe: Ensures pod is ready for traffic every 5 seconds
- **Resource Limits**:
  - Requests: 100m CPU, 128Mi Memory
  - Limits: 500m CPU, 256Mi Memory
- **HorizontalPodAutoscaler**: Scales Orders Service between 2-5 replicas
  - Gets CPU to 60% or memory to 80%
  - Scales up immediately, scales down after 5 minutes

## 📊 Monitoring

### Docker Compose

View logs:
```bash
docker-compose logs -f products-service
docker-compose logs -f orders-service
docker-compose logs -f notifications-service
docker-compose logs -f rabbitmq
```

### Kubernetes

View pod logs:
```bash
kubectl logs -f deployment/products-deployment
kubectl logs -f deployment/orders-deployment
kubectl logs -f deployment/notifications-service
```

Watch HPA:
```bash
kubectl get hpa -w
```

## 🧪 Testing the Complete Flow

```bash
# 1. Create a product
curl -X POST http://localhost/api/products \
  -H "Content-Type: application/json" \
  -d '{"name":"Test Product","price":100,"stock":10}'

# 2. Check products
curl http://localhost/api/products

# 3. Create an order
curl -X POST http://localhost/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2,
    "customer_email": "test@example.com"
  }'

# 4. Check order
curl http://localhost/api/orders

# 5. Watch notifications in Docker logs
docker-compose logs -f notifications-service
```

## 🛠️ Troubleshooting

### Services won't start
- Check port availability: `netstat -an` (Windows) or `lsof -i` (Mac/Linux)
- Ensure Docker daemon is running
- Check resource availability (RAM, disk space)

### Database connection errors
- Verify health checks: `docker-compose ps`
- Wait for database initialization (progress with `docker-compose logs mysql`)
- Reset volumes: `docker-compose down -v`

### RabbitMQ connection issues
- Check RabbitMQ is running: `curl http://localhost:15672`
- Verify network connectivity between services
- Check credentials in `.env` files

### Kubernetes issues
- Check pod status: `kubectl describe pod <pod-name>`
- Verify image availability: `kubectl get images`
- Check resource limits: `kubectl describe node`

## 📝 Technical Decisions

1. **Python + FastAPI**: Lightweight, high-performance web framework with automatic docs
2. **MySQL for Products**: ACID compliance needed for product catalog
3. **MongoDB for Orders**: Flexible schema for varied order data
4. **RabbitMQ**: Mature message broker with management UI
5. **Nginx Gateway**: Lightweight, high-performance reverse proxy
6. **Docker Compose**: Simplifies local development and testing
7. **Kubernetes**: Production-grade orchestration with scaling capabilities

## 🔐 Security Considerations

- All services run with least privilege
- Database credentials in Secrets, not ConfigMaps
- Environment-based configuration
- Health checks prevent unhealth pods from receiving traffic
- Resource limits prevent resource exhaustion attacks
- No hardcoded credentials in code

## 📚 Learning Resources

- [Docker Documentation](https://docs.docker.com)
- [Kubernetes Documentation](https://kubernetes.io/docs)
- [RabbitMQ Documentation](https://www.rabbitmq.com/documentation.html)
- [Express.js Guide](https://expressjs.com/en/guide/routing.html)
- [MongoDB Manual](https://docs.mongodb.com/manual)

## ✅ Résumé des Livrables (Preuve de Conformité)

- **1. RabbitMQ Live** : Messages consommés en temps réel (Historique visible via `docker-compose logs -f notifications-service`).
- **2. API Gateway Unique** : Tous les accès passent par le port **8080** avec le préfixe `/api/` (ex: `http://localhost:8080/api/products`). L'accès direct aux ports 3001/3002 est bloqué en production.
- **3. Docker Multi-stage** : Images Python utilisant un build optimisé en deux étapes (Builder -> Final).
- **4. Kubernetes (Robustesse)** : Manifestes complets incluant `Deployment`, `Service`, `HPA` (Auto-scaling) et `Ingress`.
- **5. Healthchecks / Robustesse** : Intégration de `curl` dans `docker-compose.yml` pour surveiller l'état de chaque service toutes les 30s.

## 📄 License

This project is for educational purposes.

---

**Last Updated**: April 2026
**Status**: Production Ready ✅
