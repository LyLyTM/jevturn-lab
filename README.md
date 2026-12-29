# jevturn-lab

Mô hình đồ chơi chính xác (exact toy models) quanh các con số headline
của Jev-Interaction: chính sách turn-taking cấu hình được trong hội
thoại giọng nói full-duplex.

**English summary:** Exact, standard-library-only toy models around the
headline numbers of arXiv:2612.40556: 48 replayed requests, a
speech-function-mapped controller switching on 39/48 recordings vs
20/48 for a direct scorer at a 3.2 s voiced-overlap limit (1/48 at the
default 1.2 s), and boundary-stop shares collapsing 166/166 → 99/160 →
0/100 as sentence time left shrinks. No controller, model, recording or
measurement from the paper is reproduced.

## Nguồn số liệu

Chỉ đọc abstract của arXiv:2612.40556, "Jev-Interaction: Configurable
Turn-Taking in Full-Duplex Voice Dialogue" (Zipeng Wu, Qiujie Xue,
Xingyu Lin, Yefei Mao, Huiyuan Chen, Hengjie Yang, Qinfeng Gao, Chuan
Qin, nộp 24/12/2026): phát lại **48** yêu cầu tiếng Anh và tiếng Quan
Thoại trong lúc câu trả lời hai câu cố định đang phát; một lần "switch"
chỉ được tính nếu ở **cả hai lần chạy**, một chính sách cắt ngắn câu
đầu còn chính sách kia phát đúng câu đó. Với giới hạn chồng tiếng
**3,2 s**, bộ điều khiển ánh xạ chức năng lời nói sang hành động switch
trên **39/48** bản ghi, so với **20/48** của bộ chấm trực tiếp bốn hành
động gốc; ở giới hạn mặc định **1,2 s**, bộ ánh xạ chỉ switch **1/48**.
Trong một lần phát lại riêng ở 3,2 s (mô tả ý định người dùng đã khớp,
bộ chấm trực tiếp ba hành động, không gộp điểm stop): còn **6,4–7,9 s**
khi người dùng bắt đầu nói thì trực tiếp/ánh xạ switch **42/41**; còn
khoảng **5 s** thì **24/23**; còn khoảng **3 s** thì **0/0**. Trong các
phiên được lệnh phát hết câu đầu, tỉ lệ phát dừng đúng ranh giới câu
giảm từ **100% (166/166)** xuống **61,9% (99/160)** rồi **0% (0/100)**
khi thời gian còn lại của câu giảm. Abstract không nêu tỉ lệ chia
Anh/Quan Thoại, độ trễ quyết định, hay phân phối thời gian còn lại —
mọi thứ ngoài headline là hình thức hoá tự dựng và ghi rõ như vậy.

## Phát hiện chính (kiểm chứng bằng test + benchmark)

- **Khoảng cách headline là 19/48 ≈ 39,58 điểm phần trăm, tỉ lệ 39/20,
  odds ratio 91/15 ≈ 6,07.** Mapped 39/48 = 13/16 = 81,25%
  (Wilson95 [68,1%; 89,8%]), direct 20/48 = 5/12 ≈ 41,67%
  ([28,8%; 55,7%]) — hai khoảng Wilson không chồng nhau.
- **Ý nghĩa thống kê không phụ thuộc cách ghép cặp chưa biết.** Từ
  marginal ghép cặp 39 vs 20 trên 48, cặp bất đồng (b, c) chỉ có thể
  là (19, 0)…(28, 9), nên McNemar χ² = 361/(b+c) nằm trong
  [9,757; 19,0] — p < 0,01 với **mọi** cách ghép cặp tương thích.
- **Giới hạn chồng tiếng là nút thắt, không phải bộ điều khiển.**
  Nới giới hạn 1,2 s → 3,2 s (×8/3 ≈ 2,67) đưa mapped từ 1/48 lên
  39/48 (×39), độ co giãn log-log ≈ 3,74. Ở mặc định 1,2 s, chính
  sách gần như không bao giờ kịp thể hiện thành hành vi khác nhau.
- **Khoảng cách 19 sụp còn 1 khi đổi ba thứ cùng lúc.** Lần phát lại
  riêng (khớp mô tả ý định + trực tiếp ba hành động + bỏ gộp điểm
  stop) cho gap 42−41 = 1 và 24−23 = 1 — nhưng ba thay đổi đồng thời
  nên abstract không cho phép gán công cho riêng yếu tố nào.
- **Cửa sổ hành động đồ chơi = thời gian còn lại − giới hạn chồng
  tiếng.** Còn ~3 s với giới hạn 3,2 s: cửa sổ âm → 0 switch là hệ quả
  cơ học, không cần giả thuyết về chất lượng quyết định. Còn 5 s: cửa
  sổ 1,8 s (36% thời gian còn lại); còn 6,4/7,9 s: 3,2/4,7 s
  (50,0%/59,5%). Census lưới thời gian còn lại × giới hạn: 52/68 ô có
  cửa sổ dương.
- **Tốc độ sụp theo thời gian còn lại tăng tốc.** Trung bình switch
  41,5 → 23,5 → 0 tại điểm giữa 7,15/5/3 s: dốc 8,37/s rồi 11,75/s.
- **"100%" và "0%" ở ranh giới câu vẫn là ước lượng.** 166/166 cho
  cận dưới chính xác một phía 95% là 98,21%; 0/100 cho cận trên
  2,95%; 99/160 = 61,88% với Wilson95 [54,2%; 69,0%].
- **Định nghĩa switch hai lần chạy nén khoảng cách thật.** Đồ chơi
  độc lập: tỉ lệ cả-hai-lần 39/48 hàm ý xác suất mỗi lần ≈ 90,1%,
  20/48 → 64,5%, 1/48 → 14,4% — khoảng cách mỗi lần nhỏ hơn khoảng
  cách headline.
- **Chia nhóm ngôn ngữ chưa biết vẫn bị chặn.** Nếu 48 chia đều 24/24
  (đồ chơi, abstract không nêu): 39 ép mỗi nhóm trong [15, 24], còn
  20 tương thích [0, 20] — headline mapped không thể đến từ một ngôn
  ngữ duy nhất, headline direct thì có thể.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 14 test
python3 benchmarks/bench.py                # 8 bảng số liệu
```

Thư viện chuẩn thuần, số học chính xác bằng `fractions.Fraction` ở mọi
chỗ có thể. Giấy phép MIT.
