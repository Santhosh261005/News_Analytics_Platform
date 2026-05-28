from flask import Flask, jsonify
from flask_cors import CORS
from pymongo import MongoClient

app = Flask(__name__)
# Enable CORS for frontend requests
CORS(app)

# MongoDB Configuration
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "news_db"
COLLECTION_NAME = "analytics"

# Establish a single client connection for the life of the Flask app
try:
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]
    # Ping to check connection
    client.admin.command('ping')
    print("✅ Connected to MongoDB Backend Database Successfully!")
except Exception as e:
    print(f"❌ Could not connect to MongoDB: {e}")

@app.route('/api/analytics', methods=['GET'])
def get_analytics():
    """
    Returns the aggregated metrics from the most recent 30-second window batch.
    """
    try:
        # Find the max window_end recorded in MongoDB (most recent Spark micro-batch)
        # Using sort based tracking is an easy way to get the latest window batch.
        latest_doc = collection.find().sort([("window_end", -1)]).limit(1)
        latest_batch = list(latest_doc)
        
        if not latest_batch:
            return jsonify({
                "status": "waiting",
                "message": "No data found yet. Is Spark running?",
                "total_articles": 0,
                "category_counts": {},
                "trending_category": "None"
            }), 200
            
        max_window_end = latest_batch[0]["window_end"]
        
        # Now fetch all categories for this same batch (the latest 30-second window)
        records = collection.find({"window_end": max_window_end})
        
        total_articles = 0
        category_counts = {}
        trending_category = "None"
        max_count = 0
        
        for doc in records:
            cat = doc["category"]
            cnt = doc["count"]
            category_counts[cat] = cnt
            total_articles += cnt
            
            # Keep track of the trending category
            if cnt > max_count:
                max_count = cnt
                trending_category = cat

        # Fetch the 10 most recent news articles
        recent_news_cursor = db["recent_news"].find().sort([("timestamp", -1)]).limit(10)
        recent_news = []
        for doc in recent_news_cursor:
            recent_news.append({
                "title": doc.get("title"),
                "source": doc.get("source"),
                "category": doc.get("category"),
                "time": doc.get("timestamp").strftime("%H:%M:%S") if doc.get("timestamp") else ""
            })

        response = {
            "status": "success",
            "batch_id": latest_batch[0]["batch_id"],
            "total_articles": total_articles,
            "category_counts": category_counts,
            "trending_category": trending_category,
            "recent_news": recent_news
        }
        
        return jsonify(response), 200

    except Exception as e:
        print(f"Server Error during parsing MongoDB records: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Flask Analytics Server on port 5000...")
    app.run(debug=True, port=5000, host='0.0.0.0')
