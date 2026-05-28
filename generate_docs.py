from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches as PptxInches, Pt as PptxPt
import os

def create_report():
    print("Generating Report (.docx)...")
    doc = Document()
    
    # Title
    title = doc.add_heading('Real-Time ML News Analytics Pipeline', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph("Submitted by: Jakku Santhosh Reddy").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Roll No: 160123737181").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    # Abstract
    doc.add_heading('ABSTRACT', 1)
    doc.add_paragraph(
        "This project demonstrates a complete, end-to-end real-time news analytics pipeline. "
        "It leverages Apache Kafka for high-throughput data ingestion from the NewsAPI, PySpark Structured "
        "Streaming for real-time windowed aggregation, and PySpark ML (Machine Learning) to classify news "
        "articles into categories such as Sports, Tech, Politics, Business, and General. The classified "
        "data is continuously persisted into MongoDB and served via a Flask REST API to a dynamic HTML/JS "
        "dashboard using TailwindCSS and Chart.js."
    )

    # Chapter 1
    doc.add_heading('CHAPTER 1: INTRODUCTION', 1)
    doc.add_heading('1.1 Introduction', 2)
    doc.add_paragraph(
        "In the digital age, news is generated at an unprecedented velocity. Traditional batch processing systems "
        "are insufficient to analyze breaking news trends in real time. This project addresses the need for instantaneous "
        "news categorization and trend tracking using modern big data streaming technologies."
    )
    doc.add_heading('1.2 Objective / Problem Statement', 2)
    doc.add_paragraph(
        "The objective is to design and implement a fault-tolerant, scalable, and real-time streaming architecture "
        "that ingests live news headlines, applies a Machine Learning classification model to categorize them, "
        "and presents live aggregations on a web-based dashboard."
    )

    # Chapter 2
    doc.add_heading('CHAPTER 2: LITERATURE SURVEY', 1)
    doc.add_heading('2.1 Stream Processing Architectures', 2)
    doc.add_paragraph(
        "Apache Kafka and Apache Spark represent the industry standard for distributed stream processing. Kafka acts "
        "as a robust message broker, while Spark Structured Streaming provides exact-once processing guarantees and "
        "seamless integration with machine learning libraries."
    )

    # Chapter 3
    doc.add_heading('CHAPTER 3: SYSTEM DESIGN AND METHODOLOGY', 1)
    doc.add_heading('3.1 System Architecture Overview', 2)
    doc.add_paragraph(
        "The system comprises five core modules: Data Ingestion (NewsAPI to Kafka), Stream Processing & Classification "
        "(PySpark ML + Structured Streaming), Storage (MongoDB), Backend API (Flask), and Frontend Visualization (Chart.js)."
    )
    doc.add_heading('3.2 Machine Learning Classification', 2)
    doc.add_paragraph(
        "Unlike static keyword-based rule engines, this system uses a PySpark ML Pipeline comprising a Tokenizer, "
        "HashingTF, StringIndexer, and a LogisticRegression classifier. The model is trained offline on a categorized "
        "news dataset and loaded directly into the Spark stream using PipelineModel.load()."
    )

    # Chapter 4
    doc.add_heading('CHAPTER 4: IMPLEMENTATION', 1)
    doc.add_heading('4.1 Development Environment', 2)
    doc.add_paragraph(
        "The pipeline is implemented in Python, utilizing libraries such as kafka-python, pyspark, pymongo, and flask. "
        "The Kafka broker is run locally in KRaft mode, eliminating the need for Zookeeper."
    )
    doc.add_heading('4.2 Streaming Logic', 2)
    doc.add_paragraph(
        "The PySpark application reads the Kafka topic, applies the LogisticRegression transform() method to classify "
        "each article, groups the data into tumbling windows of 30 seconds, and writes the output batches to MongoDB "
        "using a foreachBatch sink."
    )

    # Chapter 5
    doc.add_heading('CHAPTER 5: RESULTS AND ANALYSIS', 1)
    doc.add_heading('5.1 Dashboard Visualization', 2)
    doc.add_paragraph(
        "The frontend dashboard successfully polls the Flask API every 5 seconds, displaying a real-time bar chart of "
        "news distribution across five categories. It also features a live feed of the most recent articles and their "
        "predicted categories, providing immediate visibility into breaking news trends."
    )

    # Chapter 6
    doc.add_heading('CHAPTER 6: CONCLUSION AND FUTURE SCOPE', 1)
    doc.add_heading('6.1 Conclusion', 2)
    doc.add_paragraph(
        "The integration of Apache Kafka, PySpark ML, and MongoDB provides a highly resilient and accurate real-time "
        "analytics platform. By replacing static rules with a machine learning model, the system is highly adaptable "
        "to evolving news topics."
    )
    doc.add_heading('6.2 Future Scope', 2)
    doc.add_paragraph(
        "Future enhancements could include implementing more sophisticated NLP models (like Transformers), deploying "
        "the architecture to a cloud Kubernetes cluster for horizontal scalability, and integrating sentiment analysis."
    )

    doc.save("Project_Report_News_Analytics.docx")
    print("Report saved as Project_Report_News_Analytics.docx")

def create_ppt():
    print("Generating PPT (.pptx)...")
    prs = Presentation()
    
    # Title Slide
    slide_layout = prs.slide_layouts[0] 
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "Real-Time ML News Analytics Pipeline"
    subtitle.text = "By: Jakku Santhosh Reddy\nRoll No: 160123737181"

    # Slide 2
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body = slide.placeholders[1]
    title.text = "Project Objective"
    tf = body.text_frame
    tf.text = "To build a fault-tolerant, scalable, real-time analytics pipeline."
    p = tf.add_paragraph()
    p.text = "Ingest live news via NewsAPI."
    p = tf.add_paragraph()
    p.text = "Process and classify text in real-time using PySpark ML."
    p = tf.add_paragraph()
    p.text = "Visualize categorical trends dynamically on a dashboard."

    # Slide 3
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body = slide.placeholders[1]
    title.text = "Architecture & Tech Stack"
    tf = body.text_frame
    tf.text = "Message Broker: Apache Kafka (KRaft mode)"
    p = tf.add_paragraph()
    p.text = "Stream Processing & ML: Apache Spark (Structured Streaming)"
    p = tf.add_paragraph()
    p.text = "Database: MongoDB"
    p = tf.add_paragraph()
    p.text = "Backend API: Python Flask"
    p = tf.add_paragraph()
    p.text = "Frontend: HTML, TailwindCSS, Chart.js"

    # Slide 4
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body = slide.placeholders[1]
    title.text = "Machine Learning Integration"
    tf = body.text_frame
    tf.text = "Replaced hardcoded keywords with a PySpark ML Pipeline."
    p = tf.add_paragraph()
    p.text = "Pipeline Stages: Tokenizer -> HashingTF -> StringIndexer -> LogisticRegression."
    p = tf.add_paragraph()
    p.text = "Model is trained offline and saved to disk."
    p = tf.add_paragraph()
    p.text = "Spark Stream loads the PipelineModel and runs continuous inference via .transform()."

    # Slide 5
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body = slide.placeholders[1]
    title.text = "Results & Visualization"
    tf = body.text_frame
    tf.text = "Real-Time Dashboard polling every 5 seconds."
    p = tf.add_paragraph()
    p.text = "Dynamic bar charts displaying category volumes."
    p = tf.add_paragraph()
    p.text = "Live feed of recent news items sorted by ingestion time."

    # Slide 6
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    body = slide.placeholders[1]
    title.text = "Conclusion & Future Scope"
    tf = body.text_frame
    tf.text = "Successfully engineered a highly concurrent, end-to-end data pipeline."
    p = tf.add_paragraph()
    p.text = "Future Scope: Cloud deployment (AWS/GCP)."
    p = tf.add_paragraph()
    p.text = "Future Scope: Advanced NLP (Sentiment Analysis, Summarization)."

    prs.save("Project_Presentation_News_Analytics.pptx")
    print("PPT saved as Project_Presentation_News_Analytics.pptx")

if __name__ == "__main__":
    create_report()
    create_ppt()
