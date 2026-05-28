import findspark
findspark.init('D:/spark')

import os
# Inject Hadoop paths automatically so Spark on Windows doesn't crash on checkpointing
os.environ['HADOOP_HOME'] = os.path.join(os.getcwd(), 'hadoop')
os.environ['PATH'] += os.pathsep + os.path.join(os.getcwd(), 'hadoop', 'bin')

import pyspark.sql.functions as F
from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, LongType, TimestampType
from pymongo import MongoClient

# ----------------------------------------------------
# Configuration
# ----------------------------------------------------
KAFKA_BROKER = "localhost:9092"
TOPIC_NAME = "news"
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "news_db"
COLLECTION_NAME = "analytics"

# ----------------------------------------------------
# MongoDB Sink Logic (foreachBatch function)
# ----------------------------------------------------
def write_to_mongo(df, epoch_id):
    """
    Writes the aggregated DataFrame from the current micro-batch into MongoDB.
    Using foreachBatch allows us to avoid complex Spark-MongoDB connector setups.
    """
    # Convert distributed DataFrame back to local Pandas dataframe / dicts for saving
    # Warning: For massive scale, passing through the driver node is sub-optimal,
    # but for this beginner project, it's safe and extremely reliable.
    records = df.collect()
    
    if records:
        try:
            # Initialize MongoDB client inside the worker/driver logic
            client = MongoClient(MONGO_URI)
            db = client[DB_NAME]
            collection = db[COLLECTION_NAME]
            
            for row in records:
                # Row fields: window (start, end), category, count
                doc = {
                    "window_start": row["window"]["start"],
                    "window_end": row["window"]["end"],
                    "category": row["category"],
                    "count": row["count"],
                    # Add a batch timestamp to make it easy to fetch the "latest" window in our backend
                    "batch_id": epoch_id
                }
                
                # We upsert based on window and category (combining real-time aggregations)
                # If a window update comes in late, it updates the same document
                collection.update_one(
                    {"window_start": doc["window_start"], "category": doc["category"]},
                    {"$set": doc},
                    upsert=True
                )
            
            print(f"✅ Batch {epoch_id}: Upserted {len(records)} aggregated records to MongoDB.")
        except Exception as e:
            print(f"❌ Error writing batch {epoch_id} to MongoDB: {e}")
        finally:
            client.close()
    else:
        print(f"ℹ️ Batch {epoch_id}: No new data to write.")

# ----------------------------------------------------
# MongoDB Sink Logic for Raw News
# ----------------------------------------------------
def write_raw_news_to_mongo(df, epoch_id):
    """
    Writes individual news articles to the recent_news collection.
    """
    records = df.collect()
    
    if records:
        try:
            client = MongoClient(MONGO_URI)
            db = client[DB_NAME]
            collection = db["recent_news"]
            
            docs = []
            for row in records:
                docs.append({
                    "title": row["title"],
                    "description": row["description"],
                    "source": row["source"],
                    "category": row["category"],
                    "timestamp": row["timestamp"],
                    "batch_id": epoch_id
                })
            
            if docs:
                collection.insert_many(docs)
                
            # Keep only the latest 50 documents to prevent the database from bloating
            count = collection.count_documents({})
            if count > 50:
                oldest_docs = collection.find().sort("timestamp", 1).limit(count - 50)
                ids_to_delete = [doc["_id"] for doc in oldest_docs]
                collection.delete_many({"_id": {"$in": ids_to_delete}})
                
            print(f"✅ Batch {epoch_id}: Inserted {len(docs)} raw news articles to MongoDB.")
        except Exception as e:
            print(f"❌ Error writing raw news batch {epoch_id} to MongoDB: {e}")
        finally:
            client.close()

def main():
    print("🚀 Initializing Spark Structured Streaming Pipeline...")
    
    # Needs the spark-sql-kafka dependency
    # When running, we will inject the dependency via --packages
    spark = SparkSession.builder \
        .appName("RealTimeNewsAnalytics") \
        .config("spark.sql.shuffle.partitions", "2") \
        .config("spark.driver.host", "127.0.0.1") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .config("spark.jars.packages", "org.apache.spark:spark-sql-kafka-0-10_2.13:4.1.1") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    # ----------------------------------------------------
    # Explicit Schema Definition
    # ----------------------------------------------------
    json_schema = StructType([
        StructField("title", StringType(), True),
        StructField("description", StringType(), True),
        StructField("source", StringType(), True),
        StructField("publishedAt", StringType(), True),
        StructField("ingestionTime", LongType(), True) 
    ])

    # ----------------------------------------------------
    # Read Stream from Kafka
    # ----------------------------------------------------
    print(f"📡 Connecting to Kafka broker {KAFKA_BROKER}, topic '{TOPIC_NAME}'...")
    raw_df = spark.readStream \
        .format("kafka") \
        .option("kafka.bootstrap.servers", KAFKA_BROKER) \
        .option("subscribe", TOPIC_NAME) \
        .option("startingOffsets", "latest") \
        .load()

    # Data from Kafka is in a binary "value" column
    parsed_df = raw_df.selectExpr("CAST(value AS STRING)") \
        .select(F.from_json(F.col("value"), json_schema).alias("data")) \
        .select("data.*")
    
    # Convert epoch millis ingestion timestamp to proper Spark Timestamp instance
    processed_df = parsed_df.withColumn("timestamp", F.to_timestamp(F.col("ingestionTime") / 1000.0))

    # ----------------------------------------------------
    # ML Classification
    # ----------------------------------------------------
    from pyspark.ml import PipelineModel
    model_path = os.path.join(os.getcwd(), "spark", "news_model")
    print(f"🧠 Loading ML Model from {model_path}...")
    try:
        model = PipelineModel.load(model_path)
    except Exception as e:
        print(f"❌ Failed to load ML model. Did you run train_model.py? Error: {e}")
        return

    # Create the 'text' column required by the ML Pipeline
    # We also add a dummy 'label' column because the Pipeline's StringIndexer 
    # requires the 'label' column to exist during .transform() even though it's inference.
    text_df = processed_df.withColumn(
        "text", F.lower(F.concat_ws(" ", F.col("title"), F.col("description")))
    ).withColumn("label", F.lit("general"))
    
    # Apply ML Model
    predictions_df = model.transform(text_df)
    
    # Rename 'predicted_label' (output of IndexToString) to 'category' to match pipeline expectations
    classified_df = predictions_df.withColumnRenamed("predicted_label", "category")

    # ----------------------------------------------------
    # Tumbling Window Aggregation (30 seconds)
    # ----------------------------------------------------
    # Group by a 30 second tumbling window and the category, then count occurrences
    aggregated_df = classified_df \
        .withWatermark("timestamp", "1 minute") \
        .groupBy(
            F.window(F.col("timestamp"), "30 seconds"),
            F.col("category")
        ) \
        .count()

    # ----------------------------------------------------
    # Write Stream Output
    # ----------------------------------------------------
    print("⏳ Starting stream processing loop...")
    
    # Write aggregated metrics to MongoDB
    mongo_query = aggregated_df.writeStream \
        .outputMode("update") \
        .foreachBatch(write_to_mongo) \
        .trigger(processingTime="30 seconds") \
        .option("checkpointLocation", os.path.join(os.getcwd(), "spark_checkpoints", "aggregated")) \
        .start()

    # Write raw recent news to MongoDB
    raw_mongo_query = classified_df.writeStream \
        .outputMode("append") \
        .foreachBatch(write_raw_news_to_mongo) \
        .trigger(processingTime="10 seconds") \
        .option("checkpointLocation", os.path.join(os.getcwd(), "spark_checkpoints", "raw")) \
        .start()

    # Also log parsed raw data to console for local debugging visibility
    console_query = classified_df.writeStream \
        .outputMode("append") \
        .format("console") \
        .option("truncate", "false") \
        .option("checkpointLocation", os.path.join(os.getcwd(), "spark_checkpoints", "console")) \
        .start()

    # Wait for termination
    spark.streams.awaitAnyTermination()

if __name__ == "__main__":
    main()
