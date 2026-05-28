import os
import findspark

# Initialize findspark and Hadoop paths
findspark.init('D:/spark')
os.environ['HADOOP_HOME'] = os.path.join(os.getcwd(), 'hadoop')
os.environ['PATH'] += os.pathsep + os.path.join(os.getcwd(), 'hadoop', 'bin')

from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel
from pyspark.ml.evaluation import MulticlassClassificationEvaluator

def main():
    print("🚀 Initializing Spark ML Evaluation...")
    
    # Ensure IPv4 loopback to avoid Windows IPv6 resolution issues
    spark = SparkSession.builder \
        .appName("NewsMLEvaluator") \
        .config("spark.driver.host", "127.0.0.1") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .getOrCreate()
    
    spark.sparkContext.setLogLevel("WARN")

    data_path = os.path.join(os.getcwd(), "spark", "training_data.csv")
    model_path = os.path.join(os.getcwd(), "spark", "news_model")

    print(f"📄 Loading evaluation dataset from: {data_path}")
    df = spark.read.csv(data_path, header=True, inferSchema=True)
    
    print(f"🧠 Loading trained ML Model from: {model_path}")
    try:
        model = PipelineModel.load(model_path)
    except Exception as e:
        print(f"❌ Failed to load model. Please run train_model.py first. Error: {e}")
        return

    # Apply the model to generate predictions
    predictions = model.transform(df)

    print("📊 Calculating Performance Metrics...\n")
    
    # Initialize Evaluators
    # We evaluate against the numeric indices generated internally by the Pipeline
    acc_evaluator = MulticlassClassificationEvaluator(
        labelCol="label_index", predictionCol="prediction_index", metricName="accuracy"
    )
    f1_evaluator = MulticlassClassificationEvaluator(
        labelCol="label_index", predictionCol="prediction_index", metricName="f1"
    )
    precision_evaluator = MulticlassClassificationEvaluator(
        labelCol="label_index", predictionCol="prediction_index", metricName="weightedPrecision"
    )
    recall_evaluator = MulticlassClassificationEvaluator(
        labelCol="label_index", predictionCol="prediction_index", metricName="weightedRecall"
    )

    # Compute metrics
    accuracy = acc_evaluator.evaluate(predictions)
    f1 = f1_evaluator.evaluate(predictions)
    precision = precision_evaluator.evaluate(predictions)
    recall = recall_evaluator.evaluate(predictions)

    print("="*50)
    print("           MODEL EVALUATION METRICS")
    print("="*50)
    print(f"Accuracy:             {accuracy * 100:.2f}%")
    print(f"F1 Score:             {f1:.4f}")
    print(f"Weighted Precision:   {precision:.4f}")
    print(f"Weighted Recall:      {recall:.4f}")
    print("="*50)
    
    # Display misclassifications if any exist
    mismatches = predictions.filter(predictions.label != predictions.predicted_label)
    if mismatches.count() > 0:
        print("\n⚠️ Examples of Misclassifications:")
        mismatches.select("text", "label", "predicted_label").show(5, truncate=False)
    else:
        print("\n✅ Perfect Score! No misclassifications found on this dataset.")

    spark.stop()

if __name__ == "__main__":
    main()
