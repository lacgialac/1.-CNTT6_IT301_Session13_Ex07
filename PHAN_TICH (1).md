# PHÂN TÍCH LỖI – Gom chuyến theo quận (Xanh SM)

Mã hiện tại có **ba lỗi**: `dict.fromkeys(districts, [])` (chung một list), `groups["Khác"] = [code]` (ghi đè), `max(groups, key=len)` (so độ dài tên quận).

## 1. Chạy tay `group_by_district` (mã hiện tại)

Khởi tạo: `groups = {Ba Đình: L, Cầu Giấy: L, Hai Bà Trưng: L}` với **cùng một list `L`** (rỗng).

| Sau chuyến | `groups` (rút gọn) | Số list khác nhau |
|---|---|---|
| CX101 (Ba Đình) | cả 3 quận: `[CX101]` | 1 |
| CX102 (Cầu Giấy) | cả 3 quận: `[CX101, CX102]` | 1 |
| CX103 (Ba Đình) | cả 3 quận: `[CX101, CX102, CX103]` | 1 |
| CX104 (Long Biên, ngoài danh sách) | 3 quận như trên; `Khác = [CX104]` (list mới) | 2 |
| CX105 (Cầu Giấy) | cả 3 quận: `[..., CX105]`; `Khác = [CX104]` | 2 |
| CX106 (Ba Đình) | cả 3 quận: `[CX101, CX102, CX103, CX105, CX106]`; `Khác = [CX104]` | 2 |
| CX107 (Gia Lâm, ngoài danh sách) | 3 quận không đổi; **`Khác = [CX107]`** (ghi đè list cũ) | 2 |

Cuối cùng có **2 đối tượng list khác nhau** trong `groups`: một list dùng chung cho cả ba quận và một list của "Khác". Kiểm chứng bằng `id(...)`: `id(groups["Ba Đình"]) == id(groups["Cầu Giấy"]) == id(groups["Hai Bà Trưng"])`, còn `id(groups["Khác"])` khác.

## 2. Vì sao `dict.fromkeys(districts, [])` làm mọi quận dùng chung một list?

`[]` được **tạo đúng một lần** trước khi gọi `fromkeys`; `fromkeys` gán **cùng đối tượng đó** cho mọi khóa (không sao chép). Append vào list của một quận là append vào list chung nên quận nào cũng thấy. Sửa: tạo list mới cho từng khóa:

```python
groups = {}
for district in districts:
    groups[district] = []      # mỗi quận một list riêng
# hoặc: groups = {district: [] for district in districts}
```

## 3. Dòng gây ra "Khác" chỉ còn chuyến cuối

`groups["Khác"] = [code]`: mỗi lần có chuyến ngoài danh sách, dòng này **gán list mới thay list cũ**, nên CX104 bị CX107 ghi đè. Sửa:

```python
groups.setdefault("Khác", []).append(code)
# hoặc
if "Khác" not in groups:
    groups["Khác"] = []
groups["Khác"].append(code)
```

Hai cách **cùng độ phức tạp** O(1) mỗi lần (tra khóa trong dict trung bình O(1) và `append` O(1)); `setdefault` chỉ gọn hơn.

## 4. `max(groups, key=len)` so sánh cái gì? Viết lại `busiest`

`max(groups, ...)` duyệt các **khóa**, nên `key=len` gọi `len(khóa)`: độ dài **tên quận** (chuỗi), không phải số chuyến. Với kịch bản: `len("Ba Đình") = 7`, `len("Cầu Giấy") = 8`, `len("Hai Bà Trưng") = 12`, `len("Khác") = 4` → "Hai Bà Trưng" (12) lớn nhất, dù không có chuyến nào.

Viết lại bằng vòng lặp (so số chuyến, chỉ đổi khi nhiều hơn hẳn):

```python
def busiest(groups):
    best = None
    for district in groups:
        if best is None or len(groups[district]) > len(groups[best]):
            best = district
    return best
```

`groups` rỗng → vòng lặp không chạy → trả `None`. Khi bằng nhau, điều kiện `>` là sai nên giữ quận đứng trước.

## 5. Đổi `>` thành `>=`

Với `>=`, khi hai quận bằng số chuyến thì **quận đứng sau** thay thế quận trước, nên được chọn quận đứng sau, trái đặc tả. Cần quy tắc rõ ràng khi bằng nhau để kết quả **xác định và lặp lại được** (không phụ thuộc cách viết hay thứ tự duyệt), và để trưởng ca biết chắc xe dự phòng được điều tới đâu; nếu không, hai bản cài đặt đều "đúng" mà cho hai quận khác nhau.

## 6. Big-O

Với n chuyến và k quận theo dõi:
- Khởi tạo k list: O(k).
- Mỗi chuyến: `district in groups` (tra khóa dict, băm) trung bình **O(1)** + `append` O(1).
- Tổng: **O(n + k)** (thêm vòng `busiest`: O(k)).

Kiểm tra `district in districts` trên **list** phải so sánh lần lượt tới k phần tử: O(k) mỗi chuyến → tổng O(n·k). Dùng `in groups` (dict) nhanh hơn nhiều, và còn đúng khi một chuyến có quận là "Khác"/đã gom.

## 7. Năm bộ dữ liệu thử

| Bộ | Gọi | Kết quả mong đợi |
|---|---|---|
| Không có chuyến | `group_by_district([], ["A","B"])`; `busiest(...)` | `{"A": [], "B": []}` (không có "Khác"); `busiest` = `"A"` (bằng nhau → quận đứng trước) |
| Mọi chuyến ngoài danh sách | `group_by_district([("C1","X"),("C2","Y")], ["A"])` | `{"A": [], "Khác": ["C1","C2"]}`; `busiest` = `"Khác"` |
| Danh sách quận rỗng | `group_by_district([("C1","A")], [])` | `{"Khác": ["C1"]}`; với `groups` rỗng `busiest({})` = `None` |
| Hai quận bằng số chuyến | `group_by_district([("C1","B"),("C2","A")], ["A","B"])` | `{"A": ["C2"], "B": ["C1"]}`; `busiest` = `"A"` |
| Tên dài nhất nhưng ít chuyến nhất | chuyến: Ba Đình ×2, Hai Bà Trưng ×1; quận `["Hai Bà Trưng","Ba Đình"]` | `busiest` = `"Ba Đình"` (không phải quận có tên dài nhất) |

Ngoài ra kiểm tra `groups["A"] is not groups["B"]` (mỗi quận list riêng).

## 8. Thứ tự khóa và vì sao "Khác" luôn cuối

Dict giữ **thứ tự chèn** (Python 3.7+). Các khóa quận được chèn trước, theo đúng thứ tự `districts`; "Khác" chỉ được chèn **sau đó, trong vòng lặp qua các chuyến**, nên tự đứng cuối mà không cần sắp xếp. Thứ tự kết quả: các quận theo `districts`, rồi "Khác" (nếu có). (Trường hợp đặc biệt: nếu chính `districts` đã chứa "Khác" thì khóa đó nằm đúng vị trí trong `districts`.)
