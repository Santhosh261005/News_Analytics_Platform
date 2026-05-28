# Real-Time ML News Analytics Pipeline 🚀

This project is a complete end-to-end real-time streaming pipeline built using Apache Kafka, Apache Spark (Structured Streaming), Machine Learning (PySpark ML), MongoDB, Flask, and an HTML/JS dashboard. It fetches live news, classifies it using a trained ML model, and visualizes the trending categories in a beautiful dashboard.
---
## 🏗️ Architecture

1. **NewsAPI Producer (`news_producer.py`)**: Fetches top headlines from India every 15 seconds and pushes JSON messages to a Kafka topic named `news`.
2. **Kafka Broker**: Acts as the message backbone (running in KRaft mode, no Zookeeper).
3. **ML Training Module (`train_model.py`)**: An offline PySpark ML Pipeline (Tokenizer ➔ HashingTF ➔ StringIndexer ➔ LogisticRegression ➔ IndexToString) trained on a dataset to accurately classify news articles.
4. **PySpark Stream (`spark_stream.py`)**: Reads the Kafka topic continuously, loads the pre-trained ML model to classify incoming news, windows the data into 30-second intervals, and writes both raw news and aggregations to MongoDB.
5. **Flask Backend (`app.py`)**: Connects to MongoDB, retrieves the latest 30-second window batch aggregations, and serves them as a REST API.
6. **Dashboard (`index.html`)**: A sleek TailwindCSS & Chart.js dashboard that polls the backend every 5 seconds and visualizes real-time metrics.

---

## ⚙️ Requirements & Setup

### 1. Database & Services
* **MongoDB Community Server**: Running locally on `localhost:27017`.
* **Apache Kafka**: Extracted locally (e.g. `D:\Santhu\kafka`).
* **Hadoop Winutils**: Crucial for running PySpark on Windows. 

### 2. Python Environment
Open PowerShell or Command Prompt in the `BDA_PROJ` folder:
```powershell
python -m venv venv
.\venv\Scripts\activate

# Install the required libraries for our tools
pip install requests kafka-python pyspark pymongo flask flask-cors numpy
```

---

## 🧠 Machine Learning Setup

Before running the streaming pipeline, you must train the ML model!

1. **Train the Model**:
   ```powershell
   .\venv\Scripts\activate
   python spark\train_model.py
   ```
   *(This reads `spark/training_data.csv`, trains a Logistic Regression pipeline, and saves it to `spark/news_model`)*

2. **(Optional) Evaluate the Model**:
   ```powershell
   python spark\evaluate_model.py
   ```

---

## 🏃‍♂️ How to Run the Pipeline

You must run these components in **separate terminal windows**. Make sure your Python `venv` is activated in each terminal that requires Python!

### Step 1: Start Kafka
Navigate to your Kafka installation directory and start it in KRaft mode.
```powershell
cd D:\Santhu\kafka
.\bin\windows\kafka-server-start.bat .\config\kraft\server.properties
```

### Step 2: Start PySpark Streaming
This connects to Kafka, loads the ML model, and processes live data.
```powershell
# In BDA_PROJ project folder
.\venv\Scripts\activate
python spark\spark_stream.py
```
*(Note: Do NOT use `spark-submit`. The Kafka packages and loopback configurations are built directly into the script)*

### Step 3: Start the Producer
This fetches live India news and pushes it into Kafka.
```powershell
# In BDA_PROJ project folder
.\venv\Scripts\activate
python producer\news_producer.py
```

### Step 4: Start the Flask Backend
```powershell
# In BDA_PROJ project folder
.\venv\Scripts\activate
python backend\app.py
```

### Step 5: Open the Dashboard
Simply double-click the `frontend\index.html` file in your File Explorer to open it in Google Chrome or Edge. It will automatically connect to the backend and update your charts!

---

## 🛑 Stopping the Pipeline
Click `Ctrl + C` in each terminal to gracefully shut everything down.
