# DataPulse

**Live app:** [https://datapulse-csv-analyzer-1.onrender.com/](https://datapulse-csv-analyzer-1.onrender.com/)

**Automated Data Quality & Analytics** — a production-style data engineering portfolio application. Upload a CSV file and receive a comprehensive, deterministic data-quality and statistical analysis report.

## Features

- CSV ingestion with validation and encoding fallbacks
- Automated schema profiling (types, nulls, distributions)
- Data-quality scoring with explainable deductions
- Missing-data analysis with severity classification
- Duplicate detection
- Statistical profiling (means, percentiles, correlations)
- IQR-based anomaly detection
- Rule-based automated recommendations
- Interactive dashboard with Chart.js visualizations
- Full printable analysis report
- Dockerized development environment
- Automated test suite

## Architecture

```
CSV Upload
    ↓
Ingestion (validation, parsing)
    ↓
Profiler (schema & column stats)
    ↓
Quality Engine (checks & scoring)
    ↓
Statistics (correlations, insights)
    ↓
Anomaly Detection (IQR outliers)
    ↓
Report Generator (recommendations)
    ↓
Dashboard / Report (Jinja2 + Chart.js)
```

**Metadata** (filename, row count, quality score) is stored in **PostgreSQL**. Uploaded CSV files and analysis results (JSON) are stored on the local filesystem under `data/`.

## Tech Stack

| Technology | Purpose |
|---|---|
| **Python 3.12** | Core language |
| **FastAPI** | Async web framework with automatic OpenAPI docs |
| **Uvicorn** | ASGI server |
| **Pandas / NumPy** | Data manipulation and numerical analysis |
| **SQLAlchemy** | ORM for PostgreSQL metadata storage |
| **PostgreSQL** | Persistent dataset metadata |
| **Pydantic** | Data validation and schema definitions |
| **Jinja2** | Server-rendered HTML templates |
| **Chart.js** | Client-side chart visualizations |
| **Docker** | Containerized deployment |
| **pytest** | Test framework |

## Running Locally

### With Docker (recommended)

```bash
docker compose up --build
```

Open [http://localhost:8000](http://localhost:8000)

### Without Docker

1. Start PostgreSQL and create a database.
2. Copy `.env.example` to `.env` and set `DATABASE_URL`.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Run the application:

```bash
uvicorn app.main:app --reload
```

## Running Tests

```bash
pip install -r requirements.txt
pytest
```

Tests use an in-memory SQLite database and temporary directories — no PostgreSQL required.

## Example Dataset

`sample_data/ecommerce.csv` contains ~152 rows of synthetic e-commerce orders with intentional data-quality issues:

- Missing `customer_age` values (~8%)
- Duplicate rows
- Negative revenue and suspicious outlier values
- Quantity and age outliers
- Repeated customer IDs across orders
- Multiple product categories and regions

Upload this file to see the full analysis pipeline in action.

## Engineering Decisions

**Deterministic analysis** — All profiling, quality checks, statistics, and recommendations are rule-based. No LLM dependency ensures reproducible, explainable results suitable for data engineering workflows.

**Pandas** — Industry-standard for tabular data exploration. Handles CSV parsing, type inference, and statistical operations in a concise, readable API.

**PostgreSQL for metadata only** — Storing full CSVs in a database adds complexity without benefit for an MVP. Files live on disk; only lightweight metadata goes to PostgreSQL.

**IQR anomaly detection** — Simple, explainable, and well-understood. Appropriate for portfolio demonstration without requiring ML infrastructure.

**Jinja2 over React** — Server-rendered templates keep the frontend simple, avoid build tooling, and align with the "internal analytics tool" aesthetic.

**Modular services** — Each analysis component (`DatasetProfiler`, `DataQualityService`, etc.) is independently callable and testable without the web layer.

## Future Improvements

- Scheduled / recurring ingestion pipelines
- Object storage (S3) for uploaded files
- Chunked processing for larger datasets
- Data lineage tracking
- User authentication and multi-tenancy
- LLM-generated narrative summaries
- Background job processing for large files

## Project Structure

```
datapulse/
├── app/
│   ├── api/           # FastAPI route handlers
│   ├── services/      # Analysis engine (framework-independent)
│   ├── models/        # SQLAlchemy models
│   ├── schemas/       # Pydantic schemas
│   ├── templates/     # Jinja2 HTML templates
│   └── static/        # CSS and JavaScript
├── tests/             # pytest test suite
├── sample_data/       # Example CSV dataset
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```
