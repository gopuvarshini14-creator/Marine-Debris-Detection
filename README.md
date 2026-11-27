# MarineGuard AI
### Vision Transformer-Based Marine Debris Detection and Pollution Severity Assessment

MarineGuard AI is an intelligent marine pollution monitoring system that uses **Vision Transformer (ViT)** and computer vision techniques to detect and classify marine debris from underwater images and videos. It identifies pollution hotspots, estimates pollution severity, maps geographical locations using GPS, and generates automated environmental reports in PDF format using Retrieval-Augmented Generation (RAG) and Large Language Models (LLMs).

The system aims to support marine pollution monitoring, environmental assessment, and marine cleanup operations.

---

## 1. Project Overview

Marine pollution caused by marine debris is a major environmental concern. Traditional marine monitoring methods require considerable manual effort and time.

MarineGuard AI provides an automated approach using Vision Transformer-based detection to identify marine debris and assess pollution severity.

The system provides the following capabilities:

- Underwater image and video processing.
- Vision Transformer-based marine debris detection.
- Marine debris classification.
- Bounding box visualization around detected debris.
- Pollution severity assessment.
- GPS-based pollution hotspot identification.
- Interactive geographical mapping.
- Automated environmental impact assessment.
- RAG-based AI assistant for survey information.
- LLM-assisted environmental report generation.
- PDF report generation and downloading.
- User authentication and dashboard.
- Analytics and detection history.

## 2. Key Features

### 2.1 Vision Transformer-Based Detection

- Uses a Vision Transformer (ViT) model for marine debris detection.
- Processes underwater images and videos.
- Identifies and classifies different categories of marine debris.
- Generates bounding boxes around detected objects when supported by the detection checkpoint.
- Displays processed images and videos with detection results.
- Uses a pretrained Vision Transformer checkpoint.

**Model checkpoint:**
`backend/models_weights/vision_transformer.pt`

**Note:** The checkpoint must contain a compatible object-detection architecture and detection head to generate bounding boxes. A standard image-classification-only ViT checkpoint is not sufficient.

### 2.2 Pollution Severity Assessment

The system evaluates marine pollution based on detection results and available environmental indicators.

The assessment can consider:
- Total detected debris objects.
- Debris distribution.
- Spatial density.
- Hazardous material ratio.
- Image or frame coverage.
- Detection confidence.

The system calculates a pollution severity score and presents the assessment through a severity gauge.

### 2.3 GPS-Based Hotspot Mapping

- Records geographical coordinates of pollution observations.
- Identifies pollution hotspots.
- Displays pollution locations on an interactive map.
- Provides geographical visualization using Leaflet.
- Supports GPS data import through CSV files.

### 2.4 AI-Powered Environmental Reports

The system generates environmental reports containing:

- Marine debris detection summary.
- Debris category distribution.
- Pollution severity score.
- Environmental impact assessment.
- GPS hotspot information.
- Detection statistics.
- Charts and visualizations.

Reports are generated in PDF format.

### 2.5 RAG-Based AI Assistant

The system integrates Retrieval-Augmented Generation (RAG) with Large Language Models.

Features include:

- Retrieves relevant information from stored survey data.
- Answers questions about marine pollution observations.
- Provides summaries of detection results.
- Supports environmental data analysis.
- Generates contextual responses using retrieved information.

An LLM API can be configured for AI-generated responses.

### 2.6 Analytics Dashboard

The dashboard provides:
- Total detections.
- Marine debris category distribution.
- Pollution severity distribution.
- Monthly detection trends.
- Detection history.
- Environmental statistics.

### 2.7 User Authentication

- User registration.
- Secure login.
- JWT-based authentication.
- Password hashing.
- User-specific survey information.

---

## 3. Technology Stack

| Component | Technology |
|---|---|
| Detection Architecture | Vision Transformer (ViT) |
| Deep Learning | PyTorch |
| Backend | Python, FastAPI |
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Database | SQLite |
| Authentication | JWT, Bcrypt |
| Mapping | Leaflet |
| Data Visualization | Recharts, Matplotlib |
| PDF Generation | ReportLab |
| AI Assistant | RAG, LLM |
| Containerization | Docker |
| Multi-container Management | Docker Compose |

---

## 4. System Architecture

The project follows a modular full-stack architecture.

```text
                 USER
                   |
                   v
          NEXT.JS FRONTEND
                   |
                   v
             FASTAPI BACKEND
                   |
        +----------+----------+
        |          |          |
        v          v          v
    IMAGE/VIDEO  AUTH       DATABASE
      UPLOAD       |        SQLITE
        |          |          |
        v          |          |
   PREPROCESSING   |          |
        |          |          |
        v          |          |
  VISION TRANSFORMER          |
    DETECTION MODEL           |
        |                     |
        v                     |
  DEBRIS DETECTION             |
        |                     |
        v                     |
  BOUNDING BOXES               |
        |                     |
        v                     |
 POLLUTION SEVERITY            |
        |                     |
        +----------+----------+
                   |
          +--------+--------+
          |        |        |
          v        v        v
         GPS      RAG      ANALYTICS
        MAPPING    |          |
          |        v          |
          |       LLM         |
          |        |          |
          +--------+----------+
                   |
                   v
          ENVIRONMENTAL REPORT
                   |
                   v
               PDF OUTPUT
```

---

## 5. Project Structure

```text
marineguard-ai/
│
├── backend/
│   ├── app/
│   │   ├── ai/
│   │   │   ├── inference.py
│   │   │   ├── pipeline.py
│   │   │   ├── preprocessing.py
│   │   │   ├── severity.py
│   │   │   └── tracking.py
│   │   │
│   │   ├── api/
│   │   │   ├── admin.py
│   │   │   ├── analytics.py
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── detect.py
│   │   │   ├── gps.py
│   │   │   ├── reports.py
│   │   │   └── upload.py
│   │   │
│   │   ├── chat/
│   │   │   └── rag_engine.py
│   │   │
│   │   ├── gps/
│   │   ├── models/
│   │   ├── reports/
│   │   │   ├── environmental_impact.py
│   │   │   ├── hotspot_map.py
│   │   │   └── pdf_generator.py
│   │   │
│   │   ├── schemas/
│   │   ├── utils/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── celery_app.py
│   │   └── main.py
│   │
│   ├── models_weights/
│   │   └── vision_transformer.pt
│   │
│   ├── storage/
│   │   ├── uploads/
│   │   ├── processed/
│   │   └── reports/
│   │
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── app/
│   │   ├── admin/
│   │   ├── analytics/
│   │   ├── dashboard/
│   │   ├── detection/
│   │   ├── history/
│   │   ├── login/
│   │   ├── map/
│   │   ├── register/
│   │   ├── reports/
│   │   ├── settings/
│   │   ├── upload/
│   │   ├── globals.css
│   │   ├── layout.tsx
│   │   └── page.tsx
│   │
│   ├── components/
│   ├── lib/
│   ├── public/
│   ├── Dockerfile
│   └── package.json
│
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## 6. Model Checkpoint

The project uses a pretrained Vision Transformer checkpoint.

**Checkpoint location:**

```text
backend/models_weights/vision_transformer.pt
```

The model is intended to perform marine debris detection and classification.

The inference pipeline should:

1. Load the Vision Transformer checkpoint.
2. Read the uploaded image or video.
3. Preprocess the input.
4. Pass the input through the Vision Transformer.
5. Obtain object classes, bounding box coordinates and confidence scores.
6. Draw bounding boxes around detected debris.
7. Pass detection results to the pollution severity module.
8. Store the results for analytics and reporting.

**Important:** The model architecture, checkpoint format, class labels and preprocessing configuration must match. The checkpoint must be validated with a real inference test before deployment.

No alternative object-detection architecture is used in the proposed detection pipeline.

---

## 7. Installation and Setup

### Option 1: Run Using Docker Compose (Recommended)

**Prerequisites:**
- Docker Desktop
- Git
- Internet connection for initial dependency downloads

**Step 1: Clone the repository**

```bash
git clone https://github.com/gopuvarshini14-creator/Marine-Debris-Detection.git
```

**Step 2: Open the project directory**

```bash
cd Marine-Debris-Detection
```

**Step 3: Build and start the application**

```bash
docker compose up --build
```

**Step 4: Access the application**

| Component | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Documentation | http://localhost:8000/api/docs |

Stop the application:

```bash
docker compose down
```

### Option 2: Manual Backend Setup

**Step 1: Open the backend directory**

```bash
cd backend
```

**Step 2: Create a virtual environment**

Windows:

```bash
python -m venv .venv
```

**Step 3: Activate the environment**

```bash
.venv\Scripts\activate
```

**Step 4: Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 5: Configure environment variables**

Copy `.env.example` to `.env` and configure the required settings.

**Step 6: Start the backend**

```bash
uvicorn app.main:app --reload --port 8000
```

Backend API:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/api/docs
```

### Manual Frontend Setup

**Step 1: Open another terminal**

```bash
cd frontend
```

**Step 2: Install dependencies**

```bash
npm install --legacy-peer-deps
```

**Step 3: Configure environment variables**

Copy `.env.example` to `.env.local`.

Configure the backend API URL as required.

**Step 4: Start the frontend**

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

---

## 8. Application Workflow

1. User registers or logs into MarineGuard AI.
2. User uploads an underwater image or video.
3. The backend receives the uploaded media.
4. The preprocessing module prepares the input.
5. The Vision Transformer model processes the input.
6. The system identifies and classifies marine debris.
7. Bounding boxes are generated for detected objects.
8. Pollution severity is calculated using detection results.
9. GPS coordinates are used for geographical hotspot mapping when available.
10. Results are stored in the database.
11. The analytics dashboard displays detection statistics.
12. The RAG assistant retrieves relevant survey information.
13. Environmental reports are generated and downloaded as PDFs.

---

## 9. Pollution Severity Assessment

The system calculates a pollution severity score based on available detection and environmental indicators.

The assessment considers:

- Number of detected debris objects.
- Distribution of detected debris.
- Spatial density.
- Hazardous material ratio.
- Frame coverage.
- Detection confidence.

The resulting score is displayed on the dashboard to help users understand the estimated pollution level.

Severity thresholds and scoring weights should be configured and validated against appropriate environmental reference data.

---

## 10. GPS Hotspot Identification

GPS mapping helps identify geographical locations associated with marine debris observations.

Features include:

- Recording latitude and longitude.
- Storing survey locations.
- Displaying pollution hotspots.
- Interactive map visualization.
- Heatmap representation.
- CSV-based GPS data import.

The map uses Leaflet for geographical visualization.

GPS coordinates must be supplied by a supported GPS source or survey record; they cannot be reliably inferred from an ordinary underwater image.

---

## 11. Environmental Report Generation

MarineGuard AI generates downloadable PDF reports containing:

- Project and survey information.
- Total debris detections.
- Debris classification results.
- Pollution severity assessment.
- Environmental impact information.
- GPS hotspot visualization when coordinates are available.
- Detection charts.
- Pollution statistics.
- Summary and recommendations.

Report generation is implemented using Python ReportLab and Matplotlib.

---

## 12. Database

The project uses SQLite as its default database.

The database stores:

- User information.
- Authentication details.
- Uploaded media information.
- Detection results.
- Survey and mission information.
- GPS coordinates.
- Pollution severity scores.
- Generated report information.

The database configuration can be changed through the environment variables.

---

## 13. Environment Configuration

Refer to the following files:

```text
backend/.env.example
frontend/.env.example
```

Important configuration values include:

- `SECRET_KEY` – Authentication security.
- `DATABASE_URL` – Database connection.
- `MODEL_PATH` – Vision Transformer checkpoint location.
- `DEVICE` – CPU or CUDA execution.
- `CORS_ORIGINS` – Allowed frontend origins.
- `ANTHROPIC_API_KEY` – Optional LLM integration.
- `NEXT_PUBLIC_API_URL` – Backend URL used by the frontend.

Use secure values for production deployment. Never upload actual API keys, passwords or secret credentials to GitHub.

---

## 14. Testing and Validation

The following areas should be tested before deployment:

| Module | Validation |
|---|---|
| Authentication | Registration and login |
| Image Upload | Image upload and processing |
| Video Upload | Video upload and processing |
| ViT Detection | Checkpoint loading and inference |
| Bounding Boxes | Detection coordinate visualization |
| Classification | Correct debris categories |
| Severity | Score calculation |
| GPS Mapping | Location display |
| Analytics | Detection statistics |
| RAG Assistant | Survey-based responses |
| PDF Reports | Report generation and download |
| Docker | Frontend and backend connectivity |

Model performance should be evaluated using appropriate metrics such as precision, recall, F1-score and mean Average Precision (mAP), where applicable.

---

## 15. Future Enhancements

- Improve Vision Transformer detection accuracy.
- Expand marine debris classification categories.
- Improve detection in low-visibility underwater environments.
- Integrate real-time underwater camera feeds.
- Improve geographical pollution hotspot analysis.
- Enhance environmental impact prediction.
- Integrate additional marine survey datasets.
- Improve automated environmental reporting.
- Support larger-scale marine monitoring operations.

---

## 16. Expected Outcomes

MarineGuard AI aims to provide an intelligent platform for automated marine debris monitoring.

The expected outcomes include:

- Automated detection and classification of marine debris.
- Visual identification of debris using bounding boxes.
- Estimation of marine pollution severity.
- Identification of pollution hotspots using GPS.
- Interactive visualization of marine pollution data.
- Automated environmental assessment reports.
- AI-assisted interpretation of survey results.
- Support for marine cleanup and conservation activities.

---

## 17. Contributors

**Project:** MarineGuard AI

**Institution:** Keshav Memorial Institute of Technology (KMIT)

**Department:** Computer Science and Engineering (Artificial Intelligence and Machine Learning)

---

## 18. License

This project is developed for academic and research purposes.

---

**MarineGuard AI – Towards Intelligent Marine Pollution Monitoring and Environmental Protection.**
