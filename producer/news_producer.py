import json
import time
import requests
from kafka import KafkaProducer

# Configuration
KAFKA_BROKER = 'localhost:9092'
TOPIC_NAME = 'news'
API_KEY = '1eb5b047350748b2b16bb4a4298c1e86'
# Fetch top headlines from US. You can change this to any query.
API_URL = f"https://newsapi.org/v2/top-headlines?country=us&apiKey={API_KEY}"

def get_producer():
    """Initializes and returns a Kafka producer."""
    try:
        producer = KafkaProducer(
            bootstrap_servers=[KAFKA_BROKER],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            # Retries and acknowledgements for fault tolerance
            retries=5,
            acks='all'
        )
        print(f"✅ Successfully connected to Kafka running at {KAFKA_BROKER}")
        return producer
    except Exception as e:
        print(f"❌ Error connecting to Kafka: {e}")
        return None

def fetch_and_publish(producer):
    """Fetches news from API and publishes each article to Kafka."""
    print(f"\n--- Fetching global news from NewsAPI... ---")
    try:
        response = requests.get(API_URL)
        response.raise_for_status() # Raise exception for bad status codes
        
        data = response.json()
        articles = data.get('articles', [])
        
        if not articles:
            print("⚠️ No articles found in this fetch.")
            return

        publish_count = 0
        for article in articles:
            # Extract only the needed fields to minimize payload size
            payload = {
                "title": article.get("title", ""),
                "description": article.get("description", ""),
                "source": article.get("source", {}).get("name", "Unknown"),
                # We generate our own ingestion timestamp for the streaming pipeline window,
                # but we also pass the original published time.
                "publishedAt": article.get("publishedAt", ""),
                "ingestionTime": int(time.time() * 1000) # epoch millis
            }
            
            # Send to Kafka
            producer.send(TOPIC_NAME, value=payload)
            publish_count += 1
            print(f"📰 Sent article: {payload['title'][:60]}...")
            
        # Ensure all async messages are sent
        producer.flush()
        print(f"✅ Successfully processed and pushed {publish_count} articles to '{TOPIC_NAME}' topic.")

    except requests.exceptions.RequestException as e:
        print(f"❌ Error fetching from NewsAPI: {e}")
    except Exception as e:
        print(f"❌ Unexpected error during publishing: {e}")

if __name__ == "__main__":
    print("🚀 Starting News Kafka Producer...")
    producer = get_producer()
    
    if producer:
        try:
            while True:
                fetch_and_publish(producer)
                # Sleep between API calls to avoid rate limiting
                # NewsAPI developer accounts are limited, so we poll every 15 seconds.
                print("⏳ Waiting 15 seconds before next fetch...\n")
                time.sleep(15)
        except KeyboardInterrupt:
            print("\n🛑 Producer manually stopped. Shutting down...")
        finally:
            producer.close()
            print("🔌 Kafka connection closed.")
    else:
        print("❗ Producer initialization failed. Exiting.")
