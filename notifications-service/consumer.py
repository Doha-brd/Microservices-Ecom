import os
import time
import json
import pika
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

RABBITMQ_URL = os.getenv('RABBITMQ_URL', 'amqp://guest:guest@rabbitmq:5672')

def callback(ch, method, properties, body):
    try:
        content = json.loads(body.decode())
        
        timestamp = datetime.now().isoformat()
        print(f"\n========== NOTIFICATION (PYTHON) ==========")
        print(f"Timestamp: {timestamp}")
        print(f"Order ID: {content.get('order_id')}")
        print(f"Customer Email: {content.get('customer_email')}")
        print(f"Product: {content.get('product_name')}")
        print(f"Quantity: {content.get('quantity')}")
        print(f"Total Price: ${content.get('total_price')}")
        print(f"Status: Order confirmed and will be processed")
        print(f"==========================================\n")
        
        ch.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"Error processing message: {e}")
        # Reject and publish to DLQ
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        
        # Manually publish to DLQ if we want to follow the Node.js implementation
        ch.basic_publish(
            exchange='orders.exchange',
            routing_key='order.dlq',
            body=body
        )
        print("Message sent to dead-letter queue")

def main():
    while True:
        try:
            params = pika.URLParameters(RABBITMQ_URL)
            connection = pika.BlockingConnection(params)
            channel = connection.channel()
            
            print('Connected to RabbitMQ')
            
            # Declare exchange and queues
            channel.exchange_declare(exchange='orders.exchange', exchange_type='topic', durable=True)
            
            # Main queue
            channel.queue_declare(queue='order.created', durable=True)
            channel.queue_bind(exchange='orders.exchange', queue='order.created', routing_key='order.*')
            
            # Dead-letter queue
            channel.queue_declare(queue='order.created.dlq', durable=True)
            channel.queue_bind(exchange='orders.exchange', queue='order.created.dlq', routing_key='order.dlq')
            
            print('Queues and exchanges declared')
            
            channel.basic_qos(prefetch_count=1)
            channel.basic_consume(queue='order.created', on_message_callback=callback)
            
            print('Waiting for messages on order.created queue...')
            channel.start_consuming()
            
        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ connection lost, retrying in 5 seconds...")
            time.sleep(5)
        except Exception as e:
            print(f"Unexpected error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Interrupted")
        try:
            os._exit(0)
        except SystemExit:
            os._exit(0)
