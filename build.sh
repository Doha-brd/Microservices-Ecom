#!/bin/bash

# Script to build all microservices
echo "Building Docker images..."

docker build -t products-service:latest ./products-service
docker build -t orders-service:latest ./orders-service
docker build -t notifications-service:latest ./notifications-service
docker build -t api-gateway:latest ./gateway

echo "All images built successfully!"
echo ""
echo "To start the application, run:"
echo "  docker-compose up"
echo ""
echo "To stop the application, run:"
echo "  docker-compose down"
