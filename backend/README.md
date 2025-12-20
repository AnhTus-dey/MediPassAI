# MediPass AI Backend

FastAPI backend cho hệ thống sổ khám bệnh điện tử MediPass AI.

## 🚀 Quick Start

### 1. Cài đặt dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Setup môi trường

```bash
cp .env.example .env
# Chỉnh sửa .env với config của bạn
```

### 3. Chạy server

```bash
# Development mode
python -m app.main

# Hoặc với uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Truy cập API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py           # FastAPI application
│   ├── config.py         # Configuration
│   ├── database.py       # Database setup
│   ├── models/           # SQLAlchemy models
│   ├── schemas/          # Pydantic schemas
│   ├── api/              # API endpoints
│   ├── services/         # Business logic
│   ├── ml/               # AI/ML algorithms
│   └── utils/            # Utilities
├── requirements.txt
└── .env
```

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/login` - Login

### eKYC
- `POST /api/ekyc/verify` - Verify identity with eKYC
- `POST /api/ekyc/ocr/insurance` - OCR insurance card
- `GET /api/ekyc/qr/{emr_number}` - Get QR code

### EMR
- `GET /api/emr/patients` - Get all patients
- `GET /api/emr/patient/{patient_id}` - Get patient by ID
- `GET /api/emr/patient/emr/{emr_number}` - Get patient by EMR number
- `POST /api/emr/search` - Search patients
- `PUT /api/emr/patient/{patient_id}` - Update patient

### AI Diagnosis
- `POST /api/diagnosis/analyze` - Analyze symptoms and calculate risk score
- `POST /api/diagnosis/chatbot` - Chatbot for symptom collection
- `GET /api/diagnosis/patient/{patient_id}` - Get patient diagnoses
- `GET /api/diagnosis/{diagnosis_id}` - Get specific diagnosis

### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/dashboard/queue` - Get queue status
- `GET /api/dashboard/recent-patients` - Get recent patients

## 🧪 Testing

### Test credentials
- Admin: `admin` / `admin123`
- Doctor: `doctor` / `doctor123`

### Example API calls

```bash
# Login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Health check
curl http://localhost:8000/health

# Get dashboard stats
curl http://localhost:8000/api/dashboard/stats
```

## 🔧 Configuration

Edit `.env` file:

```env
# Database
DATABASE_URL=sqlite:///./medipass.db

# VNPT API
VNPT_API_KEY=your-api-key-here

# Security
SECRET_KEY=your-secret-key
```

## 📊 Database

SQLite database (development):
- Auto-created on first run
- File: `medipass.db`

For production, use PostgreSQL:
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/medipass_db
```

## 🤖 AI Features

### Risk Score Algorithm
File: `app/ml/risk_score.py`

Tính risk score dựa trên:
- Symptoms (40 điểm)
- Age (10 điểm)  
- Vital signs (25 điểm)
- Medical history (15 điểm)

### Priority Levels
- EMERGENCY: Risk >= 80
- HIGH: Risk 60-79
- NORMAL: Risk < 60

## 📝 Development

### Add new endpoint

1. Create route in `app/api/`
2. Add to `app/main.py`:
   ```python
   app.include_router(your_router, prefix="/api/your-path", tags=["Your Tag"])
   ```

### Add new model

1. Create in `app/models/`
2. Import in `app/models/__init__.py`
3. Create migration (if using Alembic)

## 🐛 Troubleshooting

### Database issues
```bash
# Delete and recreate
rm medipass.db
python -m app.main
```

### Import errors
```bash
# Make sure you're in the backend directory
cd backend
export PYTHONPATH=.
python -m app.main
```

## 📚 Technologies

- **FastAPI**: Modern web framework
- **SQLAlchemy**: ORM
- **Pydantic**: Data validation
- **Scikit-learn**: ML algorithms
- **HTTPX**: Async HTTP client

## 🎯 Next Steps

1. Integrate real VNPT API keys
2. Add authentication middleware
3. Implement full CRUD for appointments
4. Add websockets for real-time updates
5. Deploy to production server
