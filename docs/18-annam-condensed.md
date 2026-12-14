# AnNam Condensed — chữ hoa (rule book C1–C12)

Dựng từ AnNam Golden (bản đã build). Font chỉ hoa: gõ chữ thường ra chữ hoa. 4 weight (Regular, Medium, SemiBold, Bold) + variable, dựng từ hai master Regular / Bold.

Quyết định của designer (14/12):
- Độ hẹp: **70 %**, co đều mọi chữ (kể cả chữ / số tròn).
- Nét dày mỏng **giống Golden**: độ dày đo vuông góc của mọi nét (thân, nét mảnh, thanh, nét chéo, bụng) bằng Golden.
- Bụng cong: **oval mềm, độ cong đều**, không có cảm giác bị bóp.
- K: hai nét xéo **dày bằng nhau**.
- Chân loe: **giữ nguyên cỡ Golden**.
- QA kỹ: gãy nét, khấc, hỏng chân chữ…

| Luật | Nội dung | Số đo |
|---|---|---|
| C1 | Co ngang toàn glyph quanh gốc x | × 0.70 |
| C2 | Giữ độ dày vuông góc từng đoạn nét: mép dời ngang δ = T·(1/sinθ′ − k/sinθ)/2 về phía ra khỏi mực (θ, θ′ góc mép–trục ngang trước / sau co); chỗ nối = giao hai mép đã dời (chỉ trượt vào trong mép, không kéo dài đỉnh / mũi); bù lặp tới khi lệch ≤ 1 u | T = Golden |
| C3 | Chân loe, móc tay loe: dời nguyên khối theo mép thân (không co) | = Golden |
| C2b | Lượng dời ngang chỉ xác định ở nét đứng / chéo; neo giữa hai nét ngang (đỉnh cung tiếp tuyến ngang) nhận lượng dời nội suy theo độ dài viền → nét ngang theo thân, không đảo chiều (lỗi tay T) | |
| C4 | Nhịp cong Golden (designer 14/12 "không còn cảm giác bị bóp"): mỗi đoạn cong giữ neo (C2), tiếp tuyến = tiếp tuyến Golden co ngang, độ dài tay nắm tối ưu để biên dạng độ cong κ(s)/κ̄ trùng Golden + độ dày vuông góc tại ¼ ½ ¾ cung bằng Golden (trọng số 0.7) | chỉ số bóp P = κmax/κ̄, so Golden |
| C5 | K: tay trên dày bằng chân dưới | T tay = T chân |
| C6 | Dấu tiếng Việt: co theo chữ, giữ độ dày dấu Golden | |
| C7 | Spacing / kerning tính lại (spacing.py), chữ thường trỏ về chữ hoa | |
| C8 | QA: gãy 0.3–12°, gợn, đoạn siêu ngắn, khấc, chân loe so Golden, độ dày từng đoạn so Golden (≤ 6 %), tương thích R / B | 0 lỗi |
| C9 | Medium / SemiBold nội suy từ Regular / Bold | 1/3, 2/3 |
| C10 | Chữ = chữ gốc + thanh (Đ Ð = D + thanh; designer 14/12 "lẽ ra nó được dựng từ D"): contour lấy đúng chữ gốc Condensed, nút thanh chèn vào cạnh thân, đầu thanh giữ độ vươn bản co | bụng Đ ≡ bụng D |
| C11 | Sừng Ư (một tấm chung với Ơ; designer 14/12 "dấu Ư bị dính vào thân"): sừng + cạnh thân + chân loe đỉnh thân = Golden, tịnh tiến theo mép phải thân Condensed | khe sừng – thân = Golden |
| C3c | Chân loe cao (dy > 110 hoặc dx > 55, như chân A) chỉ nhận khi mọc từ nét thẳng; đáy chéo cong số 2, † ‡ co theo nét (designer 14/12 "lỗi số 2") | |
| C12 | Đoạn thẳng ngắn nối mép thân đứng (đỉnh phẳng số 1, ≤ 40 u nếu nằm ngang, < 25 u nếu không) neo theo phía thân, dài Golden × k; thân đứng không bị kéo nghiêng (designer 14/12 "số 1 lỗi") | |
| C12b | Khe nách đoạn thẳng – thân đứng (K Bold): góc ≥ 0.6 × góc Golden đã co ngang; nhỏ hơn → đoạn giữ hướng Golden × k, neo phía thân (QA spike K Bold) | |
| C13 | Đoạn cong có tay nắm thẳng hàng (Golden dùng C làm đoạn thẳng, như thân a trong @) xử lý như đoạn thẳng: thân đứng giữ đứng, tay nắm đặt lại trên dây cung, refit không uốn | |
