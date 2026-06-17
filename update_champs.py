import requests
import json

def fetch_latest_tft_champions():
    print("Đang tải dữ liệu ĐTCL mới nhất từ máy chủ Riot...")
    
    # Đường link chứa toàn bộ dữ liệu TFT Tiếng Việt mới nhất
    url = "https://raw.communitydragon.org/latest/cdragon/tft/vi_vn/tft-data.json"
    
    try:
        response = requests.get(url)
        response.raise_for_status() # Kiểm tra lỗi mạng
        data = response.json()
        
        # Dữ liệu của CDragon gộp tất cả các mùa. Mùa mới nhất thường nằm ở cuối danh sách.
        # Chúng ta lấy phần tử cuối cùng [-1] trong mảng 'setData'
        latest_set = data['setData'][-1]
        raw_champions = latest_set['champions']
        
        real_champions = []
        
        for champ in raw_champions:
            name = champ.get('name', '')
            cost = champ.get('cost', 0)
            
            # Lọc rác: Game thường chứa các tướng ẩn như Quái vật, Bù nhìn, Sứ giả...
            # Tướng thật luôn có giá tiền từ 1 đến 5 vàng (cost > 0)
            # Tên tướng thật không được trống và không chứa chữ "TFT" của hệ thống
            if cost > 0 and name and "TFT" not in name:
                real_champions.append(name)
                
        # Loại bỏ các tướng bị trùng tên và sắp xếp theo bảng chữ cái A-Z
        unique_champions = sorted(list(set(real_champions)))
        
        return unique_champions
        
    except Exception as e:
        print(f"Lỗi khi tải dữ liệu: {e}")
        return []

# Chạy thử
if __name__ == "__main__":
    champs = fetch_latest_tft_champions()
    if champs:
        print(f"\n✅ Đã tải thành công {len(champs)} tướng của mùa hiện tại:")
        print(champs)
        
        # Bạn có thể lưu mảng này vào một file text hoặc tự động nạp thẳng vào app CustomTkinter