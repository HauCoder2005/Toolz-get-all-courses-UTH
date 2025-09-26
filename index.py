import requests
import json
import sys

BASE_URL = "https://portal.ut.edu.vn/api/v1/dkhp"
TOKEN = "Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIwNjYyMDUwMTA1NzEiLCJpYXQiOjE3NTg4ODcxMDAsImV4cCI6MTc2MTQ3OTEwMH0.pSIfohH9LgDr-aNxYWDEW0y679iJe-Dkp_NXLiF2jsE"

HEADERS = {
    "accept": "application/json, text/plain, */*",
    "authorization": TOKEN,
    "accept-language": "vi-VN,vi;q=0.9,en-US;q=0.6,en;q=0.5",
}

def get_latest_iddot():
    url = f"{BASE_URL}/getDot"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    data = r.json()
    dots = data.get("body", [])
    if not dots:
        raise Exception("Không tìm thấy đợt nào.")
    latest_dot = max(dots, key=lambda d: d.get("id", 0))
    return latest_dot.get("id")

def get_hoc_phan_moi(iddot):
    url = f"{BASE_URL}/getHocPhanHocMoi?idDot={iddot}"
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    data = r.json()
    body = data.get("body", [])
    result = []
    for hp in body:
        result.append({
            "maHocPhan": hp.get("maHocPhan", ""),
            "tenHocPhan": hp.get("tenHocPhan", ""),
            "soTinChi": hp.get("soTinChi", 0),
            "isBatBuoc": hp.get("isBatBuoc", False),
            "hocPhanTruoc": hp.get("hocPhanTruoc"),
            "tenHocPhanTruoc": hp.get("tenHocPhanTruoc"),
            "hocPhanTienQuyet": hp.get("hocPhanTienQuyet"),
            "tenHocPhanTienQuyet": hp.get("tenHocPhanTienQuyet"),
            "hocPhanSongHanh": hp.get("hocPhanSongHanh"),
            "tenHocPhanSongHanh": hp.get("tenHocPhanSongHanh"),
        })
    return result

def get_lop_hoc_phan(iddot, ma_hoc_phan):
    url = (f"{BASE_URL}/getLopHocPhanChoDangKy?"
           f"idDot={iddot}&maHocPhan={ma_hoc_phan}"
           f"&isLocTrung=false&isLocTrungWithoutElearning=false")
    r = requests.get(url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    return r.json().get("body", [])

if __name__ == "__main__":
    try:
        iddot = get_latest_iddot()
    except Exception as e:
        print("Lỗi khi lấy idDot:", e)
        sys.exit(1)

    all_lop = []
    hoc_phan_list = get_hoc_phan_moi(iddot)

    print(f"Tìm thấy {len(hoc_phan_list)} học phần.")

    for hp in hoc_phan_list:
        ma = hp["maHocPhan"]
        ten = hp["tenHocPhan"]
        tin_chi = hp["soTinChi"]
        bat_buoc = hp["isBatBuoc"]

        lop_list = get_lop_hoc_phan(iddot, ma)
        if lop_list:
            print(f"{ma} - {ten} ({tin_chi} TC, Bắt buộc: {bat_buoc}) có {len(lop_list)} lớp học phần")
            for lop in lop_list:
                lop["_maHocPhan"] = ma
                lop["_tenHocPhan"] = ten
                lop["_soTinChi"] = tin_chi
                lop["_isBatBuoc"] = bat_buoc
                lop["_choDangKy"] = lop.get("choDangKy")
                lop["_tenTrangThai"] = lop.get("tenTrangThai")
            all_lop.extend(lop_list)
        else:
            print(f"{ma} - {ten} ({tin_chi} TC, Bắt buộc: {bat_buoc}) không có lớp học phần")

    print(f"Tổng cộng lấy được {len(all_lop)} lớp học phần.")
    with open("all_lop.json", "w", encoding="utf-8") as f:
        json.dump(all_lop, f, ensure_ascii=False, indent=2)
    print("Đã lưu kết quả vào all_lop.json")
