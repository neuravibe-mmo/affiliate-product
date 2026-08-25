# 🛡️ RAG CORPUS: OBJECTION-HANDLING SCRIPTS (BẺ GÃY RÀO CẢN MUA HÀNG)

> **Mục đích RAG**: Dùng để LLM truy vấn các kịch bản đối đáp và minh chứng hành động giải quyết nỗi sợ của khách hàng theo từng phân khúc giá.

---

### 📌 Rào cản `obj_cheap_quality_01` — Price_Skepticism
- **Nỗi sợ của khách**: *"Giá rẻ dưới 50k chắc là hàng dỏm, dùng 3 hôm là hỏng hoặc vỡ!"*
- **Chiến lược KOC**: `Direct_Stress_Test_On_Camera` | Áp dụng: `['Mini_Gadgets', 'Home_Cleaning', 'Tech_Accessories']`
- **Lời thoại bẻ từ chối**: *"Nhiều anh em thấy giá ba mươi mấy nghìn cứ nghĩ là hàng mã dùng vài bữa là vứt, nhưng nhìn mình lấy búa gõ/thả rơi từ tầng 2 xuống này, không hề sứt mẻ một tí nào luôn!"*
- **Hành động minh chứng thị giác**: Thực hiện hành động tra tấn độ bền ngay trên video (bẻ cong, dẫm lên, thả rơi)

---

### 📌 Rào cản `obj_food_hygiene_expiry_02` — Food_Safety_Freshness
- **Nỗi sợ của khách**: *"Đồ ăn vặt mua online sợ ngày sản xuất cũ, bánh bị ỉu, sốt bị chua hỏng!"*
- **Chiến lược KOC**: `Seal_Date_Zoom_Live_Tasting` | Áp dụng: `['Food_FMCG']`
- **Lời thoại bẻ từ chối**: *"Hàng này là xưởng làm mới mỗi ngày, date in nổi rõ ràng trên miệng túi. Mở ra là màng nhôm seal kín khít, bánh tráng dẻo thơm phức mùi bơ mới, không hề bị hôi dầu hay gắt cổ một tí nào nhé!"*
- **Hành động minh chứng thị giác**: Zoom macro vào ngày sản xuất dập nổi và bóc lớp màng seal nhôm sủi bọt

---

### 📌 Rào cản `obj_cleaner_chemical_skin_03` — Health_Skin_Safety
- **Nỗi sợ của khách**: *"Chất tẩy rửa mạnh quá sợ mùi hắc nồng nặc và ăn mòn da tay, hại thiết bị!"*
- **Chiến lược KOC**: `Bare_Hand_Eco_Proof` | Áp dụng: `['Home_Cleaning', 'Cleaning_GadgetCare']`
- **Lời thoại bẻ từ chối**: *"Khác với mấy loại axit mùi nồng nặc ngoài chợ, loại bọt nano này chiết xuất từ gốc thực vật hữu cơ, mình xịt lau tay trần không cần đeo găng mà không hề ngứa hay khô da, mùi táo quế thơm thoang thoảng cực dễ chịu!"*
- **Hành động minh chứng thị giác**: KOC dùng tay không cầm giẻ lau tiếp xúc trực tiếp với bọt mà không đeo găng cao su

---

### 📌 Rào cản `obj_tech_heat_charging_04` — Hardware_Safety_Heat
- **Nỗi sợ của khách**: *"Sạc nhanh 65W/100W sợ nóng máy chai pin iPhone / Laptop!"*
- **Chiến lược KOC**: `Thermal_Camera_Chip_Proof` | Áp dụng: `['Tech']`
- **Lời thoại bẻ từ chối**: *"Củ sạc này dùng công nghệ chip GaN Pro thế hệ mới tự động ngắt và hạ dòng khi pin đầy 80%. Mình cắm đo súng nhiệt độ suốt 2 tiếng chơi game máy chỉ duy trì 36 độ C mát rượi!"*
- **Hành động minh chứng thị giác**: Bắn súng đo nhiệt độ Laser hiển thị màn hình LCD 36.2°C

---

### 📌 Rào cản `obj_keyboard_loud_office_05` — Office_Noise_Disturbance
- **Nỗi sợ của khách**: *"Bàn phím cơ gõ ồn ào sợ đồng nghiệp trong văn phòng khó chịu!"*
- **Chiến lược KOC**: `Decibel_Meter_Sound_Test` | Áp dụng: `['Workspace']`
- **Lời thoại bẻ từ chối**: *"Bản này là switch Silent đã được lót 5 lớp foam tiêu âm triệt để. Anh em nghe thử tiếng gõ nhẹ như tiếng lá rơi, gõ ban đêm vợ con ngủ kế bên cũng không nghe thấy gì luôn!"*
- **Hành động minh chứng thị giác**: Đo máy đo độ ồn Decibel chỉ dao động 38 - 42 dB

---

