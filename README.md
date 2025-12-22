

# MediPass AI – Focused MVP 

**MediPass AI** là nền tảng hỗ trợ bệnh viện với quy trình **Check-in thông minh – AI phân luồng – Giám sát real-time**, giúp giảm tải quầy tiếp nhận và tối ưu vận hành.

---

## 🌟 Core Features

### 1️⃣ Smart Check-in (eKYC – ~2 phút)

* Upload CCCD mặt trước / sau
* Xác thực khuôn mặt
* Tự động tạo hồ sơ bệnh nhân

### 2️⃣ AI Triage (Phân khoa thông minh)

* Chat triệu chứng
* AI phân tích theo 5 bước
* Gợi ý **khoa + mức độ ưu tiên**

### 3️⃣ Computer Vision (Real-time)

* Giám sát khu vực: phòng chờ / cấp cứu / bãi xe
* Phát hiện & thống kê theo thời gian thực
* Dashboard trực quan

---

## ⚡ Quick Start

### 🔧 Yêu cầu hệ thống

* **Python:** 3.10+
* **Node.js:** 16+
* **RAM:** ≥ 4GB
* **OS:** Windows / macOS / Linux

---

## 🛠️ Cài đặt (lần đầu)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend (terminal khác)

```bash
cd frontend
npm install --force
```

---
### VNPT API 
 
Cập nhật api vnpt từ dòng 13-28 trong các file 
\backend\app\services\vnpt_ekyc_service.py
\backend\app\services\vnpt_smartbot_service.py
\backend\app\services\vnpt_smartreader_service.py
\backend\app\services\vnpt_smartvision_service.py

```python
USERNAME = os.getenv("VNPT_USERNAME", "")
    PASSWORD = os.getenv("VNPT_PASSWORD", "")
    CLIENT_ID = "clientapp"
    CLIENT_SECRET = "password"
    GRANT_TYPE = "password"
    
    TOKEN_ID = os.getenv("VNPT_TOKEN_ID", "")
    TOKEN_KEY = os.getenv("VNPT_TOKEN_KEY", "")
    MAC_ADDRESS = "MEDIPASS-EKYC-001"
```
---

## ▶️ Chạy hệ thống

### Backend

```bash
cd backend
 python -m uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm run dev
```

---

## 🌐 Truy cập

* **Frontend:** [http://localhost:3000](http://localhost:3000)
* **Backend API:** [http://localhost:8000](http://localhost:8000)
* **Swagger Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📁 Cấu trúc thư mục

```
MediPassAI-main/
├── backend/
│   ├── app/
│   │   └── main.py        # FastAPI entry
│   ├── requirements.txt
│   └── venv/
│
├── frontend/
│   ├── src/
│   │   └── pages/         # 3 core features
│   ├── package.json
│   └── node_modules/
│
└── README.md
```

---

## 🧠 Công nghệ sử dụng

### Backend

* FastAPI
* Pydantic
* JWT Auth
* WebSocket
* SQLAlchemy
* SQLite / PostgreSQL

### Frontend

* React 18
* TypeScript
* Tailwind CSS
* Axios

### AI / CV

* VNPT eKYC API
* VNPT SmartBot API
* VNPT SmartVision API
* YOLO (Ultralytics)

---

## 🧪 Demo Workflow (6 phút)

### ⏱️ 1. Smart Check-in (2 phút)

* Upload CCCD
* Face verification
* Nhận hồ sơ bệnh nhân

### ⏱️ 2. AI Triage (2 phút)

* Nhập triệu chứng
* AI phân tích
* Gợi ý khoa & mức độ

### ⏱️ 3. Computer Vision (2 phút)

* Chọn camera
* Theo dõi real-time
* Xem thống kê

---

## 🐞 Troubleshooting
### API VNPT không hoạt động
* Có model và demo mode fallback dự phòng

### Port 8000 bị chiếm

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS / Linux
lsof -ti:8000 | xargs kill -9
```

### Frontend lỗi package

```bash
rm -rf node_modules package-lock.json
npm install
```

### Camera không hoạt động

* Cho phép quyền camera trong trình duyệt



---


## 👤 Thông tin liên hệ

* **Team:** Bee
* **Leader:** Nguyễn Anh Tú
* **Email:** [nat722003@gmail.com](mailto:nat722003@gmail.com)
* **Phone:** 0369 402 309

---

## 📄 License

MIT License

---

🚀 **MediPass AI – Ready for Hackathon Demo**

---

