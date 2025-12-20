# MediPass AI Frontend

React frontend với Vite + Tailwind CSS

## 🚀 Quick Start

### 1. Cài đặt dependencies

```bash
cd frontend
npm install
```

### 2. Chạy development server

```bash
npm run dev
```

Frontend sẽ chạy tại: **http://localhost:3000**

## 📁 Project Structure

```
frontend/
├── src/
│   ├── pages/               # React pages
│   │   ├── Home.jsx        # Landing page
│   │   ├── PatientRegistration.jsx  # eKYC flow
│   │   ├── SymptomChecker.jsx       # AI diagnosis
│   │   └── Dashboard.jsx            # Admin dashboard
│   ├── services/            # API services
│   │   └── api.js          # Axios API calls
│   ├── App.jsx             # Main app + routing
│   ├── main.jsx            # Entry point
│   └── index.css           # Tailwind CSS
├── package.json
├── vite.config.js
└── tailwind.config.js
```

## 🎨 Pages

### 1. Home (`/`)
- Landing page
- Feature highlights
- Statistics
- How it works

### 2. Patient Registration (`/register`)
- Step 1: Upload CCCD
- Step 2: Face photo
- Step 3: Success + EMR created
- Mock eKYC integration

### 3. Symptom Checker (`/symptom-checker`)
- Step 1: Input symptoms
- Step 2: Vital signs
- Step 3: AI analysis results
- Risk Score display
- Department suggestion

### 4. Dashboard (`/dashboard`)
- Real-time statistics
- Queue management
- Department status
- Performance metrics

## 🎨 Design System

### Colors
- Primary: `#0066FF` (Blue)
- Secondary: `#00C9A7` (Teal)
- Danger: `#FF4757` (Red)
- Warning: `#FFA502` (Orange)

### Components
- `.btn-primary` - Primary button
- `.btn-secondary` - Secondary button
- `.card` - Card container
- `.input-field` - Input field
- `.badge-emergency` - Emergency badge
- `.badge-high` - High priority badge
- `.badge-normal` - Normal badge

## 🔌 API Integration

Frontend gọi backend API thông qua `src/services/api.js`:

```javascript
import { diagnosisAPI } from '../services/api';

// Analyze symptoms
const result = await diagnosisAPI.analyze({
  patient_id: 1,
  chief_complaint: "đau ngực",
  symptoms: ["chest pain", "difficulty breathing"],
  symptom_severity: "Severe"
});
```

## 🛠️ Technologies

- **React 18** - UI library
- **Vite** - Build tool
- **React Router** - Routing
- **Tailwind CSS** - Styling
- **Axios** - HTTP client
- **Lucide React** - Icons

## 📝 Available Scripts

```bash
# Development
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## 🔧 Configuration

### Vite Proxy
API requests to `/api/*` are proxied to `http://localhost:8000`

### Tailwind Config
Custom colors and utilities in `tailwind.config.js`

## 🎯 Features Implemented

### ✅ Completed
- [x] Landing page with features
- [x] Patient registration flow
- [x] eKYC simulation
- [x] Symptom checker interface
- [x] AI diagnosis results display
- [x] Dashboard with statistics
- [x] Queue management view
- [x] Responsive design
- [x] API integration structure

### 🚧 TODO
- [ ] Real-time updates with WebSocket
- [ ] File upload for real images
- [ ] Authentication flow
- [ ] Patient history view
- [ ] Appointment booking
- [ ] QR code scanner
- [ ] Print functionality
- [ ] Multi-language support

## 🐛 Troubleshooting

### Port already in use
```bash
# Change port in vite.config.js
server: {
  port: 3001  // Use different port
}
```

### API connection errors
Make sure backend is running at `http://localhost:8000`

### Module not found
```bash
rm -rf node_modules package-lock.json
npm install
```

## 📱 Responsive Design

- Mobile: < 768px
- Tablet: 768px - 1024px
- Desktop: > 1024px

All pages are fully responsive!

## 🎨 Screenshots

### Home Page
- Hero section with CTA
- Feature cards
- Statistics
- How it works

### Patient Registration
- Step-by-step wizard
- Image upload preview
- Success confirmation

### Symptom Checker
- Symptom selection
- Vital signs input
- AI results visualization

### Dashboard
- Statistics cards
- Queue status
- Performance metrics
- Real-time updates

## 🔗 API Endpoints Used

- `POST /api/ekyc/verify` - eKYC verification
- `POST /api/diagnosis/analyze` - AI diagnosis
- `GET /api/dashboard/stats` - Dashboard stats
- `GET /api/dashboard/queue` - Queue status

## 💡 Tips

1. **Mock Data**: Frontend có mock data để demo khi backend chưa sẵn sàng
2. **Error Handling**: Có fallback UI khi API fail
3. **Loading States**: Hiển thị loading indicator khi processing
4. **Responsive**: Test trên nhiều devices

## 🚀 Deployment

### Build for production
```bash
npm run build
```

Dist folder sẽ chứa static files để deploy.

### Deploy options
- Vercel
- Netlify
- GitHub Pages
- AWS S3 + CloudFront

## 🆘 Need Help?

- Check console for errors
- Verify backend is running
- Check network tab in DevTools
- Contact: nat722003@gmail.com

---

**Happy Coding! 🎨**
