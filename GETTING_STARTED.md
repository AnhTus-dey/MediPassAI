# 🚀 Getting Started - MediPass AI MVP

## ⚡ Quick Start (5 phút)

### Option 1: Run với Script (Recommended)

```bash
# 1. Di chuyển vào thư mục project
cd medipass-ai-mvp

# 2. Chạy backend (script sẽ tự động setup)
./run_backend.sh
```

### Option 2: Manual Setup

```bash
# 1. Setup backend
cd medipass-ai-mvp/backend

# 2. Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc
venv\Scripts\activate  # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment file
cp .env.example .env

# 5. Run server
python -m app.main
```

## 📡 Access Points

Sau khi server chạy:

- **API Server**: http://localhost:8000
- **API Documentation (Swagger)**: http://localhost:8000/docs
- **Alternative Docs (ReDoc)**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## 🧪 Test APIs

### Method 1: Run Test Script

```bash
# Mở terminal mới (để backend vẫn chạy)
cd medipass-ai-mvp
python test_api.py
```

### Method 2: Use Swagger UI

1. Mở browser: http://localhost:8000/docs
2. Click vào endpoint bất kỳ
3. Click "Try it out"
4. Nhập data và click "Execute"

### Method 3: Use cURL

```bash
# Health check
curl http://localhost:8000/health

# Login
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Dashboard stats
curl http://localhost:8000/api/dashboard/stats
```

## 🎯 Core Features Demo

### 1. eKYC & Patient Registration

```bash
curl -X POST http://localhost:8000/api/ekyc/verify \
  -H "Content-Type: application/json" \
  -d '{
    "citizen_id_image": "base64_mock_image",
    "face_image": "base64_mock_image"
  }'
```

### 2. AI Pre-Diagnosis (Emergency Case)

```bash
curl -X POST http://localhost:8000/api/diagnosis/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "patient_id": 1,
    "chief_complaint": "đau ngực trái dữ dội",
    "symptoms": ["chest pain", "difficulty breathing"],
    "symptom_duration": "30 minutes",
    "symptom_severity": "Severe",
    "temperature": 37.5,
    "blood_pressure_systolic": 160,
    "blood_pressure_diastolic": 95,
    "heart_rate": 110
  }'
```

**Expected Response:**
```json
{
  "risk_score": 85.5,
  "risk_category": "EMERGENCY",
  "priority_level": "EMERGENCY",
  "suggested_department": "Cardiology",
  "ai_reasoning": "⚠️ Red flags detected...",
  "recommended_actions": ["Immediate attention required"]
}
```

### 3. View Dashboard

```bash
curl http://localhost:8000/api/dashboard/stats
curl http://localhost:8000/api/dashboard/queue
```

## 🔑 Test Credentials

```
Admin:  admin / admin123
Doctor: doctor / doctor123
```

## 📁 Project Structure

```
medipass-ai-mvp/
├── backend/              # ✅ Đã hoàn thành
│   ├── app/
│   │   ├── main.py      # FastAPI app
│   │   ├── api/         # API endpoints
│   │   ├── models/      # Database models
│   │   ├── ml/          # AI algorithms
│   │   └── services/    # VNPT integration
│   └── requirements.txt
│
├── frontend/            # 🚧 Coming next
│   └── src/
│
├── test_api.py          # Test script
├── run_backend.sh       # Run script
└── README.md
```

## ✅ What's Working

### Backend APIs
- ✅ Health check & system info
- ✅ Authentication (mock)
- ✅ eKYC verification structure
- ✅ Patient EMR creation & management
- ✅ **AI Pre-Diagnosis** (Core feature!)
  - Risk Score calculation
  - Department suggestion
  - Priority assignment
- ✅ Dashboard statistics
- ✅ Queue management

### AI Features
- ✅ Risk Score Algorithm (0-100)
- ✅ Emergency symptom detection
- ✅ Vital signs analysis
- ✅ Age-based risk adjustment
- ✅ Department mapping
- ✅ Priority levels (Emergency/High/Normal)

## 🚧 Next Steps

### Week 2 (Current)
- [ ] Frontend React setup
- [ ] Patient registration UI
- [ ] Symptom checker interface
- [ ] Dashboard visualization

### Week 3
- [ ] Integration testing
- [ ] Real VNPT API keys
- [ ] Chatbot UI
- [ ] Queue display

### Week 4
- [ ] Polish & bug fixes
- [ ] Demo scenarios
- [ ] Documentation
- [ ] Presentation materials

## 🐛 Troubleshooting

### Port already in use
```bash
# Find and kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Module not found
```bash
# Make sure you're in the right directory
cd medipass-ai-mvp/backend
export PYTHONPATH=.
```

### Database errors
```bash
# Delete and recreate database
rm medipass.db
python -m app.main
```

### Import errors
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

## 📚 Documentation

- [Main README](README.md) - Project overview
- [Backend README](backend/README.md) - Backend details
- [API Docs](http://localhost:8000/docs) - Interactive API docs

## 🎥 Demo Flow

1. **Start server**: `./run_backend.sh`
2. **Open Swagger**: http://localhost:8000/docs
3. **Demo eKYC**: POST /api/ekyc/verify
4. **Demo AI Diagnosis**: POST /api/diagnosis/analyze
   - Show emergency case (high risk)
   - Show normal case (low risk)
5. **Show Dashboard**: GET /api/dashboard/stats

## 💡 Tips

1. **Keep terminal open** khi server đang chạy
2. **Use Swagger UI** để test APIs nhanh nhất
3. **Check logs** nếu có error
4. **Database auto-creates** khi lần đầu chạy
5. **APIs are async** - có thể handle nhiều requests cùng lúc

## 🎯 Success Criteria

Bạn biết MVP đang hoạt động tốt khi:
- ✅ Server starts without errors
- ✅ http://localhost:8000/health returns 200
- ✅ Swagger UI loads properly
- ✅ AI diagnosis returns risk scores
- ✅ Dashboard shows statistics

## 📞 Support

Nếu gặp vấn đề:
1. Check terminal logs
2. Check http://localhost:8000/health
3. Review error messages
4. Check README.md
5. Contact: nat722003@gmail.com

---

**Happy coding! 🚀**
