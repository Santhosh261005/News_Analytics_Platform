const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");

// Icon imports
const { FaDatabase, FaBolt, FaBrain, FaChartBar, FaServer, FaStream, FaFlask, FaCode } = require("react-icons/fa");
const { MdDashboard, MdTimeline } = require("react-icons/md");

// ── Palette (matching the dark Kafka sample) ──────────────────────────────────
const BG      = "0D0D0F";   // near-black background
const PANEL   = "16181D";   // slightly lighter panel
const YELLOW  = "F5C518";   // gold/yellow accent
const TEAL    = "00B4D8";   // teal accent
const GREEN   = "2ECC71";   // green accent
const WHITE   = "FFFFFF";
const GRAY    = "8A8F9C";
const LGRAY   = "C0C5D4";
const DGRAY   = "1E2130";   // card bg

// ── Icon helper ───────────────────────────────────────────────────────────────
async function iconB64(Icon, color = "#FFFFFF", size = 256) {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(Icon, { color, size: String(size) })
  );
  const buf = await sharp(Buffer.from(svg)).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// ── Shared helpers ────────────────────────────────────────────────────────────
function addSlideNumber(slide, n, total) {
  slide.addText(`${n < 10 ? "0" + n : n} / ${total < 10 ? "0" + total : total}`, {
    x: 8.6, y: 5.25, w: 1.2, h: 0.25,
    fontSize: 9, color: GRAY, align: "right", margin: 0
  });
}

function sectionLabel(slide, num, label) {
  slide.addText(`${num}  /  ${label}`, {
    x: 0.45, y: 0.18, w: 9, h: 0.22,
    fontSize: 8.5, color: GRAY, bold: false, charSpacing: 2, margin: 0
  });
}

function slideTitle(slide, title) {
  slide.addText(title, {
    x: 0.45, y: 0.48, w: 9, h: 0.7,
    fontSize: 26, bold: true, color: WHITE, margin: 0
  });
}

// ── MAIN ─────────────────────────────────────────────────────────────────────
(async () => {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_16x9";
  pres.title  = "Real-Time ML News Analytics Pipeline";

  const TOTAL = 8;

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 1 — Title
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };

    // Large watermark text
    s.addText("KAFKA", {
      x: 3.5, y: 0.5, w: 7, h: 4,
      fontSize: 130, bold: true, color: "1A1D25",
      align: "center", valign: "middle", margin: 0
    });

    // Yellow bolt icon (big)
    const boltIcon = await iconB64(FaBolt, "#" + YELLOW, 512);
    s.addImage({ data: boltIcon, x: 0.35, y: 0.5, w: 0.7, h: 0.7 });

    // Title block
    s.addText("Real-Time ML News", {
      x: 0.45, y: 1.05, w: 7, h: 0.85,
      fontSize: 38, bold: true, color: WHITE, margin: 0
    });
    s.addText("Analytics Pipeline", {
      x: 0.45, y: 1.85, w: 7.5, h: 0.85,
      fontSize: 38, bold: true, color: YELLOW, margin: 0
    });
    s.addText("with Apache Kafka + PySpark ML", {
      x: 0.45, y: 2.72, w: 6, h: 0.4,
      fontSize: 15, color: LGRAY, margin: 0
    });

    // Assignment tag
    s.addText("BDA ASSIGNMENT — II", {
      x: 0.45, y: 3.35, w: 4, h: 0.28,
      fontSize: 9, color: GRAY, bold: false, charSpacing: 3, margin: 0
    });

    // Name line
    s.addShape(pres.shapes.LINE, {
      x: 0.45, y: 3.8, w: 4.5, h: 0,
      line: { color: DGRAY, width: 1 }
    });
    s.addText("Student Name   ·   Roll No.", {
      x: 0.45, y: 3.9, w: 5, h: 0.28,
      fontSize: 10, color: GRAY, margin: 0
    });

    // Pipeline overview mini-bar (right side)
    const miniItems = ["NewsAPI Producer", "Kafka Broker", "PySpark ML Stream", "Flask + Dashboard"];
    const miniIcons = [FaStream, FaServer, FaBrain, MdDashboard];
    const miniColors = [YELLOW, TEAL, GREEN, YELLOW];
    for (let i = 0; i < miniItems.length; i++) {
      const ic = await iconB64(miniIcons[i], "#" + miniColors[i], 128);
      s.addImage({ data: ic, x: 7.3, y: 1.1 + i * 0.9, w: 0.28, h: 0.28 });
      s.addText(miniItems[i], {
        x: 7.65, y: 1.08 + i * 0.9, w: 2.1, h: 0.32,
        fontSize: 10, color: LGRAY, margin: 0
      });
    }

    // "PIPELINE OVERVIEW" label
    s.addText("PIPELINE OVERVIEW", {
      x: 7.3, y: 0.78, w: 2.5, h: 0.22,
      fontSize: 7.5, color: GRAY, charSpacing: 2, margin: 0
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 2 — Project Overview
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };
    sectionLabel(s, "01", "PROJECT OVERVIEW");
    slideTitle(s, "What is this project?");
    addSlideNumber(s, 2, TOTAL);

    // Divider
    s.addShape(pres.shapes.LINE, {
      x: 0.45, y: 1.28, w: 9.1, h: 0,
      line: { color: DGRAY, width: 1 }
    });

    // 3 feature cards
    const cards = [
      { title: "Live News Ingestion", icon: FaStream, color: YELLOW,
        body: "NewsAPI producer fetches top India headlines every 15 seconds and pushes structured JSON to the Kafka 'news' topic." },
      { title: "ML Classification", icon: FaBrain, color: TEAL,
        body: "PySpark ML Pipeline (Tokenizer → HashingTF → LogisticRegression) classifies incoming articles into categories in real-time." },
      { title: "Live Analytics Dashboard", icon: MdDashboard, color: GREEN,
        body: "A TailwindCSS + Chart.js dashboard polls Flask REST API every 5 seconds and visualises trending news categories." }
    ];

    for (let i = 0; i < cards.length; i++) {
      const cx = 0.3 + i * 3.2, cy = 1.5, cw = 2.95, ch = 2.8;
      s.addShape(pres.shapes.RECTANGLE, {
        x: cx, y: cy, w: cw, h: ch,
        fill: { color: DGRAY }, line: { color: "25293A", width: 1 }
      });
      // top accent bar
      s.addShape(pres.shapes.RECTANGLE, {
        x: cx, y: cy, w: cw, h: 0.05,
        fill: { color: cards[i].color }, line: { color: cards[i].color, width: 0 }
      });
      const ic = await iconB64(cards[i].icon, "#" + cards[i].color, 128);
      s.addImage({ data: ic, x: cx + 0.2, y: cy + 0.2, w: 0.38, h: 0.38 });
      s.addText(cards[i].title, {
        x: cx + 0.15, y: cy + 0.68, w: cw - 0.3, h: 0.42,
        fontSize: 13, bold: true, color: WHITE, margin: 0
      });
      s.addText(cards[i].body, {
        x: cx + 0.15, y: cy + 1.15, w: cw - 0.3, h: 1.5,
        fontSize: 10.5, color: LGRAY, margin: 0, wrap: true
      });
    }

    // Bottom info strip
    const infos = [
      { label: "Topic", val: "news" },
      { label: "Broker", val: "localhost:9092" },
      { label: "Model", val: "Logistic Regression" },
      { label: "Source", val: "NewsAPI.org" },
    ];
    for (let i = 0; i < infos.length; i++) {
      s.addText(`${infos[i].label}: `, {
        x: 0.45 + i * 2.4, y: 4.58, w: 1, h: 0.25,
        fontSize: 9, color: GRAY, margin: 0
      });
      s.addText(infos[i].val, {
        x: 0.45 + i * 2.4 + 0.65, y: 4.58, w: 1.7, h: 0.25,
        fontSize: 9, color: TEAL, bold: true, margin: 0
      });
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 3 — System Architecture
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };
    sectionLabel(s, "02", "SYSTEM ARCHITECTURE");
    slideTitle(s, "End-to-End Data Pipeline");
    addSlideNumber(s, 3, TOTAL);

    s.addShape(pres.shapes.LINE, {
      x: 0.45, y: 1.28, w: 9.1, h: 0,
      line: { color: DGRAY, width: 1 }
    });

    // Pipeline flow nodes
    const nodes = [
      { label: "NewsAPI\nProducer", sub: "news_producer.py", icon: FaStream, color: YELLOW },
      { label: "Kafka\nBroker", sub: "news topic", icon: FaServer, color: TEAL },
      { label: "PySpark\nML Stream", sub: "spark_stream.py", icon: FaBrain, color: GREEN },
      { label: "MongoDB", sub: "raw + agg data", icon: FaDatabase, color: "E67E22" },
      { label: "Flask +\nDashboard", sub: "app.py + index.html", icon: MdDashboard, color: YELLOW },
    ];

    const startX = 0.3, nodeW = 1.5, gap = 0.48;
    for (let i = 0; i < nodes.length; i++) {
      const nx = startX + i * (nodeW + gap);
      const ny = 1.55;
      // circle bg
      s.addShape(pres.shapes.OVAL, {
        x: nx + 0.35, y: ny, w: 0.8, h: 0.8,
        fill: { color: "1E2130" }, line: { color: nodes[i].color, width: 2 }
      });
      const ic = await iconB64(nodes[i].icon, "#" + nodes[i].color, 128);
      s.addImage({ data: ic, x: nx + 0.52, y: ny + 0.15, w: 0.45, h: 0.45 });
      s.addText(nodes[i].label, {
        x: nx, y: ny + 1.0, w: nodeW, h: 0.5,
        fontSize: 10, bold: true, color: WHITE, align: "center", margin: 0
      });
      s.addText(nodes[i].sub, {
        x: nx, y: ny + 1.5, w: nodeW, h: 0.3,
        fontSize: 8.5, color: GRAY, align: "center", margin: 0
      });
      // Arrow
      if (i < nodes.length - 1) {
        s.addText("›", {
          x: nx + nodeW + 0.08, y: ny + 0.1, w: 0.35, h: 0.5,
          fontSize: 22, color: GRAY, align: "center", margin: 0
        });
      }
    }

    // Tech stack row
    s.addText("TECHNOLOGY STACK", {
      x: 0.45, y: 3.55, w: 4, h: 0.25,
      fontSize: 8, color: GRAY, charSpacing: 2, margin: 0
    });
    const techs = ["Python 3.x", "Apache Kafka", "PySpark ML", "MongoDB", "Flask", "Chart.js"];
    for (let i = 0; i < techs.length; i++) {
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.45 + i * 1.6, y: 3.85, w: 1.45, h: 0.35,
        fill: { color: DGRAY }, line: { color: "2A2E40", width: 1 }
      });
      s.addText(techs[i], {
        x: 0.45 + i * 1.6, y: 3.85, w: 1.45, h: 0.35,
        fontSize: 9, color: LGRAY, align: "center", valign: "middle", margin: 0
      });
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 4 — Kafka Producer
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };
    sectionLabel(s, "03", "KAFKA PRODUCER");
    slideTitle(s, "news_producer.py — How news is published");
    addSlideNumber(s, 4, TOTAL);

    s.addShape(pres.shapes.LINE, {
      x: 0.45, y: 1.28, w: 9.1, h: 0,
      line: { color: DGRAY, width: 1 }
    });

    // 3 numbered steps (left side)
    const steps = [
      { n: "01", title: "NewsAPI Fetch", body: "Calls NewsAPI /top-headlines for India every 15 seconds. Returns JSON with title, description, and source for each article." },
      { n: "02", title: "Message Structuring", body: "Each article is mapped to a JSON message with title, description, source, category_hint and timestamp fields." },
      { n: "03", title: "Kafka Publish", body: "KafkaProducer serializes the JSON to UTF-8 and sends it to the 'news' topic on localhost:9092 for downstream consumers." },
    ];
    const stepColors = [YELLOW, TEAL, GREEN];
    for (let i = 0; i < steps.length; i++) {
      const sy = 1.5 + i * 1.2;
      // number circle
      s.addShape(pres.shapes.OVAL, {
        x: 0.3, y: sy, w: 0.48, h: 0.48,
        fill: { color: stepColors[i] }, line: { color: stepColors[i], width: 0 }
      });
      s.addText(steps[i].n, {
        x: 0.3, y: sy, w: 0.48, h: 0.48,
        fontSize: 11, bold: true, color: BG, align: "center", valign: "middle", margin: 0
      });
      s.addText(steps[i].title, {
        x: 0.88, y: sy, w: 4.5, h: 0.3,
        fontSize: 12, bold: true, color: WHITE, margin: 0
      });
      s.addText(steps[i].body, {
        x: 0.88, y: sy + 0.32, w: 4.6, h: 0.72,
        fontSize: 10, color: LGRAY, margin: 0, wrap: true
      });
    }

    // Right: Sample payload box
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.7, y: 1.4, w: 4.0, h: 3.8,
      fill: { color: "0A0C10" }, line: { color: "25293A", width: 1 }
    });
    s.addText("SAMPLE MESSAGE PAYLOAD", {
      x: 5.85, y: 1.5, w: 3.7, h: 0.25,
      fontSize: 7.5, color: GRAY, charSpacing: 2, margin: 0
    });
    const payload = `{
  "title": "India launches new
           space mission",
  "description": "ISRO confirms...",
  "source": "The Hindu",
  "category_hint": "science",
  "timestamp":
    "2024-01-15T10:23:11Z"
}`;
    s.addText(payload, {
      x: 5.85, y: 1.82, w: 3.7, h: 3.1,
      fontSize: 9.5, color: GREEN, fontFace: "Courier New", margin: 0
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 5 — PySpark ML Stream
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };
    sectionLabel(s, "04", "PYSPARK ML STREAM");
    slideTitle(s, "spark_stream.py — Real-Time Classification");
    addSlideNumber(s, 5, TOTAL);

    s.addShape(pres.shapes.LINE, {
      x: 0.45, y: 1.28, w: 9.1, h: 0,
      line: { color: DGRAY, width: 1 }
    });

    // 3 panels
    const panels = [
      { icon: FaStream, color: YELLOW, title: "Kafka Consumer", body: "Reads from the 'news' topic continuously using Spark Structured Streaming with a 30-second trigger interval." },
      { icon: FaBrain, color: TEAL, title: "ML Classification", body: "Loads pre-trained PySpark Pipeline Model and applies it to each micro-batch: Tokenizer → HashingTF → LogisticRegression." },
      { icon: FaDatabase, color: GREEN, title: "MongoDB Writer", body: "Writes raw classified articles AND 30-second window category aggregations (counts) into MongoDB collections." }
    ];

    for (let i = 0; i < panels.length; i++) {
      const px = 0.3 + i * 3.2, py = 1.5, pw = 3.0, ph = 2.4;
      s.addShape(pres.shapes.RECTANGLE, {
        x: px, y: py, w: pw, h: ph,
        fill: { color: DGRAY }, line: { color: "25293A", width: 1 }
      });
      // accent left border
      s.addShape(pres.shapes.RECTANGLE, {
        x: px, y: py, w: 0.06, h: ph,
        fill: { color: panels[i].color }, line: { color: panels[i].color, width: 0 }
      });
      const ic = await iconB64(panels[i].icon, "#" + panels[i].color, 128);
      s.addImage({ data: ic, x: px + 0.18, y: py + 0.18, w: 0.36, h: 0.36 });
      s.addText(panels[i].title, {
        x: px + 0.12, y: py + 0.65, w: pw - 0.2, h: 0.35,
        fontSize: 12, bold: true, color: WHITE, margin: 0
      });
      s.addText(panels[i].body, {
        x: px + 0.12, y: py + 1.06, w: pw - 0.2, h: 1.2,
        fontSize: 10, color: LGRAY, margin: 0, wrap: true
      });
    }

    // ML pipeline visual
    s.addText("ML PIPELINE STAGES", {
      x: 0.45, y: 4.1, w: 4, h: 0.22,
      fontSize: 7.5, color: GRAY, charSpacing: 2, margin: 0
    });
    const stages = ["Tokenizer", "HashingTF", "StringIndexer", "LogisticRegression", "IndexToString"];
    const stageColors = [YELLOW, TEAL, GREEN, "E67E22", TEAL];
    for (let i = 0; i < stages.length; i++) {
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.3 + i * 1.9, y: 4.38, w: 1.7, h: 0.35,
        fill: { color: "1A1D28" }, line: { color: stageColors[i], width: 1 }
      });
      s.addText(stages[i], {
        x: 0.3 + i * 1.9, y: 4.38, w: 1.7, h: 0.35,
        fontSize: 8.5, color: stageColors[i], align: "center", valign: "middle", margin: 0
      });
      if (i < stages.length - 1) {
        s.addText("→", {
          x: 0.3 + i * 1.9 + 1.72, y: 4.42, w: 0.18, h: 0.28,
          fontSize: 10, color: GRAY, align: "center", margin: 0
        });
      }
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 6 — Flask Backend & Dashboard
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };
    sectionLabel(s, "05", "FLASK BACKEND & DASHBOARD");
    slideTitle(s, "app.py — Real-Time Visualisation");
    addSlideNumber(s, 6, TOTAL);

    s.addShape(pres.shapes.LINE, {
      x: 0.45, y: 1.28, w: 9.1, h: 0,
      line: { color: DGRAY, width: 1 }
    });

    // Left: Feature boxes
    const features = [
      { icon: FaChartBar, color: YELLOW, title: "Category Charts", body: "Bar and doughnut charts show top trending news categories from the latest 30-second aggregation window." },
      { icon: MdTimeline, color: TEAL, title: "Live Feed", body: "Scrolling article feed showing most recent classified news with category badge, source, and timestamp." },
      { icon: FaBolt, color: GREEN, title: "REST API", body: "Flask exposes /api/trends and /api/articles endpoints, polled every 5 seconds by the HTML dashboard." }
    ];

    for (let i = 0; i < features.length; i++) {
      const fy = 1.5 + i * 1.2;
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.3, y: fy, w: 5.0, h: 1.05,
        fill: { color: DGRAY }, line: { color: "25293A", width: 1 }
      });
      const ic = await iconB64(features[i].icon, "#" + features[i].color, 128);
      s.addImage({ data: ic, x: 0.5, y: fy + 0.32, w: 0.33, h: 0.33 });
      s.addText(features[i].title, {
        x: 0.95, y: fy + 0.1, w: 4.2, h: 0.3,
        fontSize: 12, bold: true, color: WHITE, margin: 0
      });
      s.addText(features[i].body, {
        x: 0.95, y: fy + 0.42, w: 4.2, h: 0.55,
        fontSize: 10, color: LGRAY, margin: 0, wrap: true
      });
    }

    // Right: code snippet
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.6, y: 1.4, w: 4.1, h: 3.75,
      fill: { color: "0A0C10" }, line: { color: "25293A", width: 1 }
    });
    s.addText("FLASK ENDPOINT — app.py", {
      x: 5.75, y: 1.5, w: 3.8, h: 0.25,
      fontSize: 7.5, color: GRAY, charSpacing: 2, margin: 0
    });
    const code = `@app.route('/api/trends')
def get_trends():
  db = get_mongo()
  aggs = db.aggregations
    .find_one(sort=[
      ('window_end',-1)
    ])
  return jsonify({
    'categories':
      aggs['category_counts'],
    'window': aggs['window_end']
  })`;
    s.addText(code, {
      x: 5.75, y: 1.82, w: 3.8, h: 3.1,
      fontSize: 9, color: TEAL, fontFace: "Courier New", margin: 0
    });

    // Bottom note
    s.addText("Dashboard polls backend every 5 seconds via fetch() — CORS enabled via flask-cors", {
      x: 0.45, y: 5.1, w: 8.5, h: 0.3,
      fontSize: 9, color: GRAY, margin: 0, italic: true
    });
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 7 — Setup & How to Run
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };
    sectionLabel(s, "06", "SETUP & EXECUTION");
    slideTitle(s, "How to Run the Pipeline");
    addSlideNumber(s, 7, TOTAL);

    s.addShape(pres.shapes.LINE, {
      x: 0.45, y: 1.28, w: 9.1, h: 0,
      line: { color: DGRAY, width: 1 }
    });

    // 5 steps as numbered cards (left column)
    const runSteps = [
      { n: "01", title: "Train the ML Model", cmd: "python spark/train_model.py" },
      { n: "02", title: "Start Kafka (KRaft Mode)", cmd: "kafka-server-start.bat server.properties" },
      { n: "03", title: "Start PySpark Stream", cmd: "python spark/spark_stream.py" },
      { n: "04", title: "Start News Producer", cmd: "python producer/news_producer.py" },
      { n: "05", title: "Start Flask + Open Dashboard", cmd: "python backend/app.py  →  open index.html" },
    ];
    const sc = [YELLOW, TEAL, GREEN, "E67E22", YELLOW];
    for (let i = 0; i < runSteps.length; i++) {
      const sy = 1.45 + i * 0.78;
      s.addShape(pres.shapes.OVAL, {
        x: 0.3, y: sy + 0.03, w: 0.38, h: 0.38,
        fill: { color: sc[i] }, line: { color: sc[i], width: 0 }
      });
      s.addText(runSteps[i].n, {
        x: 0.3, y: sy + 0.03, w: 0.38, h: 0.38,
        fontSize: 9, bold: true, color: BG, align: "center", valign: "middle", margin: 0
      });
      s.addText(runSteps[i].title, {
        x: 0.78, y: sy, w: 4.3, h: 0.28,
        fontSize: 11, bold: true, color: WHITE, margin: 0
      });
      // cmd box
      s.addShape(pres.shapes.RECTANGLE, {
        x: 0.78, y: sy + 0.3, w: 4.9, h: 0.3,
        fill: { color: "0A0C10" }, line: { color: "1E2130", width: 1 }
      });
      s.addText(runSteps[i].cmd, {
        x: 0.88, y: sy + 0.3, w: 4.7, h: 0.3,
        fontSize: 8.5, color: GREEN, fontFace: "Courier New",
        valign: "middle", margin: 0
      });
    }

    // Right: Requirements box
    s.addShape(pres.shapes.RECTANGLE, {
      x: 5.85, y: 1.4, w: 3.8, h: 3.8,
      fill: { color: DGRAY }, line: { color: "25293A", width: 1 }
    });
    s.addText("REQUIREMENTS", {
      x: 6.0, y: 1.55, w: 3.4, h: 0.25,
      fontSize: 8, color: GRAY, charSpacing: 2, margin: 0
    });
    const reqs = [
      { label: "MongoDB", sub: "localhost:27017" },
      { label: "Apache Kafka", sub: "KRaft mode (no Zookeeper)" },
      { label: "Python venv", sub: "pip install kafka-python pyspark\npymongo flask flask-cors numpy" },
      { label: "Hadoop Winutils", sub: "Required for PySpark on Windows" },
    ];
    for (let i = 0; i < reqs.length; i++) {
      s.addText(reqs[i].label, {
        x: 6.0, y: 1.95 + i * 0.8, w: 3.4, h: 0.28,
        fontSize: 11, bold: true, color: WHITE, margin: 0
      });
      s.addText(reqs[i].sub, {
        x: 6.0, y: 2.23 + i * 0.8, w: 3.4, h: 0.4,
        fontSize: 9, color: GRAY, margin: 0
      });
    }
  }

  // ═══════════════════════════════════════════════════════════════════════════
  // SLIDE 8 — Conclusion
  // ═══════════════════════════════════════════════════════════════════════════
  {
    const s = pres.addSlide();
    s.background = { color: BG };
    sectionLabel(s, "07", "CONCLUSION");
    addSlideNumber(s, 8, TOTAL);

    // Big "Key Takeaways" left title
    s.addText("Key", {
      x: 0.45, y: 0.65, w: 5, h: 0.9,
      fontSize: 52, bold: true, color: WHITE, margin: 0
    });
    s.addText("Takeaways", {
      x: 0.45, y: 1.45, w: 5, h: 0.9,
      fontSize: 52, bold: true, color: YELLOW, margin: 0
    });

    // Bullet points
    const bullets = [
      "Kafka decouples the news ingestion layer from the ML processing layer, enabling non-blocking real-time streaming.",
      "PySpark Structured Streaming delivers sub-second latency classification using the pre-trained Logistic Regression pipeline.",
      "MongoDB stores both raw and aggregated results for efficient time-windowed dashboard queries.",
      "The Flask + Chart.js stack closes the loop with a live, auto-refreshing web dashboard.",
    ];
    const bColors = [YELLOW, TEAL, GREEN, YELLOW];
    for (let i = 0; i < bullets.length; i++) {
      s.addShape(pres.shapes.OVAL, {
        x: 0.3, y: 2.62 + i * 0.65, w: 0.18, h: 0.18,
        fill: { color: bColors[i] }, line: { color: bColors[i], width: 0 }
      });
      s.addText(bullets[i], {
        x: 0.6, y: 2.55 + i * 0.65, w: 5.4, h: 0.55,
        fontSize: 10, color: LGRAY, margin: 0, wrap: true
      });
    }

    // Right panel: assignment info
    s.addShape(pres.shapes.RECTANGLE, {
      x: 6.3, y: 0.5, w: 3.4, h: 4.8,
      fill: { color: DGRAY }, line: { color: "25293A", width: 1 }
    });
    s.addText("BDA ASSIGNMENT — II", {
      x: 6.45, y: 0.75, w: 3.1, h: 0.25,
      fontSize: 8, color: GRAY, charSpacing: 2, margin: 0
    });

    const boltIc = await iconB64(FaBolt, "#" + YELLOW, 256);
    s.addImage({ data: boltIc, x: 7.2, y: 1.2, w: 1.0, h: 1.0 });

    s.addText("A. MAITHILI", {
      x: 6.45, y: 2.45, w: 3.1, h: 0.5,
      fontSize: 20, bold: true, color: WHITE, margin: 0
    });
    s.addText("1601-23-737-141", {
      x: 6.45, y: 2.95, w: 3.1, h: 0.3,
      fontSize: 11, color: GRAY, margin: 0
    });
    s.addShape(pres.shapes.LINE, {
      x: 6.45, y: 3.4, w: 3.0, h: 0,
      line: { color: "2A2E40", width: 1 }
    });
    const roles = [
      { role: "Producer", val: "NewsAPI → Kafka Topic" },
      { role: "Consumer", val: "PySpark Structured Stream" },
      { role: "ML", val: "LogisticRegression Pipeline" },
      { role: "UI", val: "Flask + Chart.js Dashboard" },
    ];
    for (let i = 0; i < roles.length; i++) {
      s.addText(roles[i].role + ":", {
        x: 6.45, y: 3.55 + i * 0.38, w: 1.0, h: 0.3,
        fontSize: 9, color: GRAY, margin: 0
      });
      s.addText(roles[i].val, {
        x: 7.5, y: 3.55 + i * 0.38, w: 2.0, h: 0.3,
        fontSize: 9, color: LGRAY, margin: 0
      });
    }
  }

  // ── Write out ────────────────────────────────────────────────────────────────
  await pres.writeFile({ fileName: "/home/claude/ML_News_Analytics_Pipeline.pptx" });
  console.log("Done.");
})();