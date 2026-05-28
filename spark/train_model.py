import os
import findspark

# Initialize findspark and Hadoop paths exactly like in spark_stream.py
findspark.init('D:/spark')
os.environ['HADOOP_HOME'] = os.path.join(os.getcwd(), 'hadoop')
os.environ['PATH'] += os.pathsep + os.path.join(os.getcwd(), 'hadoop', 'bin')

from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import Tokenizer, HashingTF, StringIndexer, IndexToString
from pyspark.ml.classification import LogisticRegression

def main():
    print("🚀 Initializing Spark ML Training...")
    spark = SparkSession.builder \
        .appName("NewsMLTrainer") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    data_path = os.path.join(os.getcwd(), "spark", "training_data.csv")
    model_path = os.path.join(os.getcwd(), "spark", "news_model")

    print(f"📄 Loading training data from: {data_path}")
    
    # Load dataset
    df = spark.read.csv(data_path, header=True, inferSchema=True)
    
    # Show sample
    print("Dataset Sample:")
    df.show(5, truncate=False)

    # 1. Tokenizer: Split text into words
    tokenizer = Tokenizer(inputCol="text", outputCol="words")

    # 2. HashingTF: Convert words to feature vectors
    hashingTF = HashingTF(inputCol="words", outputCol="features", numFeatures=100)

    # 3. StringIndexer: Convert string labels into numeric indices
    indexer = StringIndexer(inputCol="label", outputCol="label_index", handleInvalid="skip")
    # Pre-fit indexer to get labels for IndexToString
    indexer_model = indexer.fit(df)

    # 4. Logistic Regression Classifier
    lr = LogisticRegression(featuresCol="features", labelCol="label_index", predictionCol="prediction_index", maxIter=10)

    # 5. IndexToString: Convert numeric prediction back to original string label
    label_converter = IndexToString(inputCol="prediction_index", outputCol="predicted_label", labels=indexer_model.labels)

    # Assemble Pipeline
    pipeline = Pipeline(stages=[tokenizer, hashingTF, indexer_model, lr, label_converter])

    # Fit the Pipeline (Train the model)
    print("🧠 Training ML Pipeline...")
    model = pipeline.fit(df)
    
    # Now that the model is fitted, we must update the IndexToString labels array manually in some older Spark versions,
    # but the Pipeline handles wiring the Indexer metadata automatically to IndexToString if we set labels=model.stages[2].labels
    # Wait, the safest way is to explicitly set the labels on the IndexToString stage before saving if it didn't auto-wire.
    # Actually, IndexToString automatically reads the ML attribute metadata created by StringIndexer!
    
    # Evaluate briefly on training data just to verify
    predictions = model.transform(df)
    print("Predictions Sample:")
    predictions.select("text", "label", "predicted_label").show(10, truncate=False)

    # Save Model
    print(f"💾 Saving trained model to: {model_path}")
    # Overwrite if exists
    model.write().overwrite().save(model_path)
    
    print("✅ Training complete. Model is ready for streaming.")
    spark.stop()

if __name__ == "__main__":
    main()
