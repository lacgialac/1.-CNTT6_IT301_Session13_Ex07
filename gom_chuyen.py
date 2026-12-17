def group_by_district(trips, districts):
    # trips: list các cặp (mã chuyến, quận đón khách); districts: list quận cần hiển thị.
    # Trả dict: mỗi quận trong districts (đúng thứ tự, kể cả quận chưa có chuyến) -> list mã chuyến
    # theo thứ tự trong trips; chuyến ở quận ngoài districts gom vào khóa "Khác" (chỉ có khi có ít nhất một chuyến).
    groups = {}
    for district in districts:
        groups[district] = []           # mỗi quận một list riêng (không dùng dict.fromkeys(..., []))
    for code, district in trips:
        if district in groups:          # tra khóa trong dict: O(1)
            groups[district].append(code)
        else:
            groups.setdefault("Khác", []).append(code)   # lần đầu tạo list, các lần sau thêm vào
    return groups


def busiest(groups):
    # Quận có nhiều chuyến nhất; bằng nhau thì lấy quận đứng trước. groups rỗng thì trả None.
    best = None
    for district in groups:
        # chỉ đổi khi nhiều hơn hẳn (>), nên khi bằng nhau giữ quận đứng trước
        if best is None or len(groups[district]) > len(groups[best]):
            best = district
    return best


trips = [("CX101", "Ba Đình"), ("CX102", "Cầu Giấy"), ("CX103", "Ba Đình"), ("CX104", "Long Biên"),
         ("CX105", "Cầu Giấy"), ("CX106", "Ba Đình"), ("CX107", "Gia Lâm")]
groups = group_by_district(trips, ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"])
for district in groups:
    print(district, "->", groups[district])
print("Đông nhất:", busiest(groups))
