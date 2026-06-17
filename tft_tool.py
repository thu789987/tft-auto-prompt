import customtkinter as ctk
import pyperclip
import pyautogui
import time
import requests
import json
import os

# Cấu hình giao diện mặc định
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def fetch_latest_tft_champions():
    """Hàm cào dữ liệu tướng mới nhất từ máy chủ Riot (Community Dragon)"""
    url = "https://raw.communitydragon.org/latest/cdragon/tft/vi_vn/tft-data.json"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        latest_set = data['setData'][-1]
        raw_champions = latest_set['champions']
        
        real_champions = []
        for champ in raw_champions:
            name = champ.get('name', '')
            cost = champ.get('cost', 0)
            if cost > 0 and name and "TFT" not in name:
                real_champions.append(name)
                
        return sorted(list(set(real_champions)))
    except Exception as e:
        print(f"Lỗi tải dữ liệu: {e}")
        return []

class TFTAutoTool(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("TFT Auto Prompt - Pro Version (Auto Update)")
        self.geometry("780x650")
        self.attributes("-topmost", True)

        self.shop_list = []
        self.champs_file = "champs.json" # Tên file cache lưu trên máy
        self.champions_list = []

        # Bố cục chia cột
        self.grid_columnconfigure(0, weight=6)
        self.grid_columnconfigure(1, weight=4)

        # --- KHU VỰC 1: ĐỘI HÌNH ƯU TIÊN ---
        self.comp_frame = ctk.CTkFrame(self)
        self.comp_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self.comp_frame, text="Ưu tiên 1:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=5, pady=10)
        self.comp1_entry = ctk.CTkEntry(self.comp_frame, width=200, placeholder_text="VD: Sứ Thanh Hoa...")
        self.comp1_entry.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(self.comp_frame, text="Ưu tiên 2:", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=5, pady=10)
        self.comp2_entry = ctk.CTkEntry(self.comp_frame, width=200, placeholder_text="VD: Exodia...")
        self.comp2_entry.grid(row=0, column=3, padx=5, pady=10)

        # --- KHU VỰC 2: TẤT CẢ TƯỚNG (Có thanh cuộn) ---
        self.pool_frame = ctk.CTkScrollableFrame(self, label_text="DANH SÁCH TƯỚNG")
        self.pool_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        
        # Nút cập nhật mùa mới nằm ngay dưới khung tướng
        self.update_btn = ctk.CTkButton(self, text="🔄 Cập nhật tướng mùa mới", fg_color="#8e44ad", hover_color="#9b59b6", command=self.force_update_champions)
        self.update_btn.grid(row=2, column=0, padx=10, pady=5, sticky="ew")

        # --- KHU VỰC 3: CỬA HÀNG HIỆN TẠI ---
        self.shop_frame = ctk.CTkFrame(self)
        self.shop_frame.grid(row=1, column=1, rowspan=2, padx=10, pady=5, sticky="nsew")
        ctk.CTkLabel(self.shop_frame, text="CỬA HÀNG (Tối đa 5)", font=("Arial", 14, "bold")).pack(pady=10)
        
        self.shop_display = ctk.CTkTextbox(self.shop_frame, font=("Arial", 16), state="disabled")
        self.shop_display.pack(pady=5, padx=10, fill="both", expand=True)

        ctk.CTkButton(self.shop_frame, text="Xóa làm lại", fg_color="#e74c3c", hover_color="#c0392b", command=self.clear_shop).pack(pady=10)

        # --- KHU VỰC 4: NÚT HÀNH ĐỘNG ---
        self.send_btn = ctk.CTkButton(self, text="⚡ HỎI CLAUDE NGAY", font=("Arial", 16, "bold"), fg_color="#2ecc71", hover_color="#27ae60", height=50, command=self.send_to_claude)
        self.send_btn.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.status_label = ctk.CTkLabel(self, text="Trạng thái: Đang nạp dữ liệu...", text_color="yellow")
        self.status_label.grid(row=4, column=0, columnspan=2, pady=(0, 10))

        # --- KHỞI ĐỘNG: NẠP DỮ LIỆU TƯỚNG ---
        self.load_champions_data()

    # --- CÁC HÀM XỬ LÝ DỮ LIỆU ---
    def load_champions_data(self):
        """Kiểm tra xem có file cache chưa, nếu chưa thì tải từ mạng"""
        if os.path.exists(self.champs_file):
            try:
                with open(self.champs_file, "r", encoding="utf-8") as f:
                    self.champions_list = json.load(f)
                self.status_label.configure(text="Trạng thái: Đã nạp tướng từ Cache. Sẵn sàng!", text_color="gray")
            except Exception:
                self.force_update_champions() # Lỗi file thì tải lại
        else:
            self.force_update_champions() # Chưa có file thì tải mạng
            
        self.render_champion_buttons()

    def force_update_champions(self):
        """Hàm ép buộc tải dữ liệu mới từ Riot và lưu đè file json"""
        self.status_label.configure(text="Đang tải dữ liệu ĐTCL mới nhất từ máy chủ Riot...", text_color="yellow")
        self.update() # Bắt giao diện cập nhật ngay lập tức
        
        new_champs = fetch_latest_tft_champions()
        if new_champs:
            self.champions_list = new_champs
            # Lưu vào file cache json
            with open(self.champs_file, "w", encoding="utf-8") as f:
                json.dump(self.champions_list, f, ensure_ascii=False, indent=4)
                
            self.render_champion_buttons()
            self.status_label.configure(text="✅ Đã cập nhật thành công tướng mùa mới nhất!", text_color="#2ecc71")
        else:
            self.status_label.configure(text="❌ Lỗi mạng: Không thể tải dữ liệu tướng. Vui lòng thử lại.", text_color="red")

    def render_champion_buttons(self):
        """Vẽ lại toàn bộ nút tướng lên giao diện"""
        # Xóa các nút cũ đi (nếu có)
        for widget in self.pool_frame.winfo_children():
            widget.destroy()
            
        row_idx = 0
        col_idx = 0
        for champ in self.champions_list:
            btn = ctk.CTkButton(self.pool_frame, text=champ, width=100, fg_color="#2980b9", command=lambda c=champ: self.add_to_shop(c))
            btn.grid(row=row_idx, column=col_idx, padx=5, pady=5)
            col_idx += 1
            if col_idx > 2:
                col_idx = 0
                row_idx += 1

    # --- CÁC HÀM XỬ LÝ LOGIC APP ---
    def add_to_shop(self, champ_name):
        if len(self.shop_list) < 5 and champ_name not in self.shop_list:
            self.shop_list.append(champ_name)
            self.update_shop_display()

    def clear_shop(self):
        self.shop_list.clear()
        self.update_shop_display()

    def update_shop_display(self):
        self.shop_display.configure(state="normal")
        self.shop_display.delete("0.0", "end")
        self.shop_display.insert("0.0", "\n".join(f"⭐ {champ}" for champ in self.shop_list))
        self.shop_display.configure(state="disabled")

    def send_to_claude(self):
        if not self.shop_list:
            self.status_label.configure(text="Lỗi: Cửa hàng đang trống!", text_color="red")
            return

        comp1 = self.comp1_entry.get().strip()
        comp2 = self.comp2_entry.get().strip()
        
        comp_text = ""
        if comp1 or comp2:
            comps = [c for c in (comp1, comp2) if c]
            comp_text = f"Tôi đang ưu tiên hướng tới đội hình: {' hoặc '.join(comps)}. "

        prompt = f"{comp_text}Cửa hàng của tôi hiện tại đang có: {', '.join(self.shop_list)}. Dựa vào định hướng trên và meta hiện tại, tôi nên mua tướng nào, giữ tiền hay roll tiếp?"
        pyperclip.copy(prompt)
        
        self.status_label.configure(text="Đang tự động gửi sang Claude...", text_color="green")
        self.update()

        try:
            time.sleep(0.5) 
            pyautogui.hotkey('alt', 'tab')
            time.sleep(0.3) 
            pyautogui.hotkey('ctrl', 'v')
            time.sleep(0.1)
            pyautogui.press('enter')
            self.status_label.configure(text="Đã gửi thành công!", text_color="white")
        except Exception as e:
            self.status_label.configure(text=f"Lỗi macro: {e}", text_color="red")
        
        self.clear_shop()

if __name__ == "__main__":
    app = TFTAutoTool()
    app.mainloop()