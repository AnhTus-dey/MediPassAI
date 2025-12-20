# 🎯 MediPass AI - FOCUSED MVP 

## Dựa trên Feedback từ Mentor

---

## ❌ VẤN ĐỀ HIỆN TẠI:

1. **MVP quá lớn** - 12 features, không thể demo hết
2. **Không có credentials** - Không demo được VNPT APIs
3. **Thiếu pain-point rõ ràng** - Chưa có story thuyết phục
4. **Thiếu AI Agent workflow** - Chưa thể hiện tư duy AI
5. **Thiếu business model** - Chưa rõ cách kiếm tiền

---

## ✅ FOCUSED MVP - CHỈ 2 TÍNH NĂNG CỐT LÕI

### 1. Smart Check-in (VNPT eKYC)

**Pain Point:**
- Hiện tại: 20-30 phút đăng ký thủ công
- Lỗi thông tin, trùng lặp hồ sơ
- Xếp hàng dài tại quầy

**Giải pháp:**
- eKYC tự động: 2 phút hoàn tất
- Quét CCCD → Xác thực khuôn mặt → Xong
- 0 nhập tay, 0 lỗi

**Workflow:**
```
Bệnh nhân đến → Quét CCCD (30s) → Face verify (10s) → Tạo hồ sơ tự động → Done!
```

### 2. AI Triage Assistant (SmartBot + AI Agent)

**Pain Point:**
- Bác sĩ quá tải câu hỏi cơ bản
- Bệnh nhân không biết khám khoa nào
- Phân luồng thủ công, chậm

**Giải pháp:**
- Chatbot AI hỏi triệu chứng
- Phân tích + gợi ý khoa khám
- AI Agent tự động ra quyết định

**AI Agent Workflow:**
```
Nhập triệu chứng 
→ AI phân tích độ nghiêm trọng
→ Kiểm tra lịch sử bệnh án
→ Gợi ý khoa khám
→ Đề xuất xét nghiệm
→ Xuất báo cáo phân luồng
```

---

## 📊 BEFORE vs AFTER

### BEFORE (Truyền thống):
```
1. Đến bệnh viện → Quầy lễ tân
2. Điền form giấy (10 phút)
3. Nhập liệu thủ công (5 phút)  
4. Chờ bác sĩ (không biết bao lâu)
5. Bác sĩ hỏi lại từ đầu
6. Sai khoa → Xếp hàng lại

TỔNG: 30-60 phút mới gặp được bác sĩ
```

### AFTER (MediPass AI):
```
1. Đến bệnh viện → Kiosk MediPass
2. Quét CCCD (30 giây)
3. Face verify (10 giây)
4. Chat AI (2 phút)
5. Tự động phân khoa
6. Số thứ tự + thời gian chờ

TỔNG: 3 phút, đúng khoa ngay
```

| Chỉ số | Trước | Sau | Cải thiện |
|--------|-------|-----|-----------|
| Thời gian đăng ký | 15 phút | 2 phút | **87% nhanh hơn** |
| Độ chính xác | 85% | 99% | **14% tốt hơn** |
| Phân luồng | Thủ công | AI tự động | **40% nhanh hơn** |

---

## 💰 BUSINESS MODEL

### Target: Bệnh viện công + tư (Việt Nam)

**Pricing:**

1. **Theo giao dịch:**
   - 10,000 VND/lượt eKYC
   - 5,000 VND/lượt AI tư vấn

2. **Theo tháng:**
   - BV nhỏ (<100 BN/ngày): 50M VND/năm
   - BV vừa (100-300 BN/ngày): 150M VND/năm
   - BV lớn (>300 BN/ngày): 300M VND/năm

**ROI cho Bệnh viện:**
```
Tiết kiệm:
- Giảm 2 nhân viên lễ tân: 180M VND/năm
- Giảm lỗi y khoa: 50M VND/năm
- Tăng công suất 30%: +300M VND/năm

Tổng tiết kiệm: 530M VND/năm
Chi phí MediPass: 150M VND/năm
Lợi nhuận ròng: 380M VND/năm

ROI: 253%
```

---

## 📜 TUÂN THỦ PHÁP LUẬT (Nghị định 13/2023)

✅ Xin phép thu thập dữ liệu
✅ Mã hóa lưu trữ (AES-256)
✅ Phân quyền truy cập
✅ Lưu trữ 10 năm
✅ Quyền xem/xóa dữ liệu
✅ Audit log

---

## 🎬 DEMO SCRIPT (5 phút)

**Phút 1:** Vấn đề
"Ở VN, BN chờ 30-60 phút CHỈ để đăng ký. Tại sao?"

**Phút 2:** Giải pháp
"MediPass AI với 2 tính năng:
1. Smart Check-in: 2 phút
2. AI Triage: Đúng khoa"

**Phút 3:** Demo trực tiếp
[Video]
- Quét CCCD
- Face verify
- Chat AI
- Nhận số TT

**Phút 4:** Kết quả
"87% nhanh hơn, 99% chính xác, 380M VND tiết kiệm/BV/năm"

**Phút 5:** Kêu gọi
"Sẵn sàng pilot tại BV Bạch Mai. Cần: VNPT credentials để deploy trong 30 ngày"

---

## 🗺️ ROADMAP

- **Phase 1 (2 tháng):** MVP - 2 tính năng cốt lõi ✅
- **Phase 2 (3 tháng):** Pilot tại 1-2 BV
- **Phase 3 (6 tháng):** Scale lên 10 BV
- **Phase 4 (12 tháng):** 100+ BV toàn quốc

---

## ✅ CHECKLIST DEMO

### Technical:
- [ ] Xin VNPT demo credentials
- [ ] Quay video demo
- [ ] Chuẩn bị offline fallback

### Business:
- [ ] Story pain-point
- [ ] Tính ROI chi tiết
- [ ] Pitch deck

### Compliance:
- [ ] Tài liệu Nghị định 13/2023
- [ ] Bảo mật dữ liệu

---

## 🎯 TẠI SAO FOCUSED MVP TỐT HƠN?

| Original | Focused |
|----------|---------|
| 12 features | 2 features |
| Không demo được | Demo được |
| Giá trị mơ hồ | 380M VND rõ ràng |
| Phức tạp | Đơn giản, tập trung |

---

**🎊 FOCUSED = WINNING!**

"MediPass AI: Từ 30 phút xuống 3 phút. Từ thủ công lên AI."
