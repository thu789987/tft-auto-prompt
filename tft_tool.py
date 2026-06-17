import customtkinter as ctk
import pyperclip
import pyautogui
import time

# Cấu hình giao diện mặc định
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class TFTAutoTool(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("TFT Auto Prompt - Pro Version")
        self.geometry("750x600") # Mở rộng cửa sổ
        self.attributes("-topmost", True)

        self.shop_list = []

        # Bố cục chia cột
        self.grid_columnconfigure(0, weight=6) # Cột trái rộng hơn chứa tướng
        self.grid_columnconfigure(1, weight=4) # Cột phải chứa cửa hàng

        # --- KHU VỰC 1: ĐỘI HÌNH ƯU TIÊN (Nằm trên cùng) ---
        self.comp_frame = ctk.CTkFrame(self)
        self.comp_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self.comp_frame, text="Ưu tiên 1:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=5, pady=10)
        self.comp1_entry = ctk.CTkEntry(self.comp_frame, width=200, placeholder_text="VD: Sứ Thanh Hoa, Bắn Tỉa...")
        self.comp1_entry.grid(row=0, column=1, padx=5, pady=10)

        ctk.CTkLabel(self.comp_frame, text="Ưu tiên 2:", font=("Arial", 12, "bold")).grid(row=0, column=2, padx=5, pady=10)
        self.comp2_entry = ctk.CTkEntry(self.comp_frame, width=200, placeholder_text="VD: Exodia 5 Vàng...")
        self.comp2_entry.grid(row=0, column=3, padx=5, pady=10)

        # --- KHU VỰC 2: TẤT CẢ TƯỚNG (Có thanh cuộn) ---
        self.pool_frame = ctk.CTkScrollableFrame(self, label_text="DANH SÁCH TƯỚNG (Cuộn chuột)")
        self.pool_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        
        # Danh sách toàn bộ tướng (Bạn có thể tự thêm/sửa tên tướng tùy mùa)
        champions = [
            "Ahri", "Caitlyn", "Cho'Gath", "Darius", "Garen", "Kha'Zix", "Kog'Maw", "Malphite", "Sivir", "Yasuo",
            "Aatrox", "Gnar", "Janna", "Kindred", "Lux", "Neeko", "Qiyana", "Riven", "Senna", "Shen", "Teemo",
            "Amumu", "Aphelios", "Bard", "Diana", "Illaoi", "Soraka", "Tahm Kench", "Thresh", "Tristana", "Volibear",
            "Annie", "Ashe", "Galio", "Kai'Sa", "Kayn", "Lee Sin", "Lillia", "Morgana", "Nautilus", "Ornn", "Sylas", "Syndra",
            "Azir", "Hwei", "Irelia", "Lissandra", "Rakan", "Sett", "Udyr", "Wukong", "Xayah"
        ]
        
        # Xếp tướng thành dạng lưới (Grid) 3 cột
        row_idx = 0
        col_idx = 0
        for champ in champions:
            btn = ctk.CTkButton(self.pool_frame, text=champ, width=100, fg_color="#2980b9", command=lambda c=champ: self.add_to_shop(c))
            btn.grid(row=row_idx, column=col_idx, padx=5, pady=5)
            col_idx += 1
            if col_idx > 2: # Đạt 3 cột thì xuống dòng
                col_idx = 0
                row_idx += 1

        # --- KHU VỰC 3: CỬA HÀNG HIỆN TẠI ---
        self.shop_frame = ctk.CTkFrame(self)
        self.shop_frame.grid(row=1, column=1, padx=10, pady=5, sticky="nsew")
        ctk.CTkLabel(self.shop_frame, text="CỬA HÀNG (Tối đa 5)", font=("Arial", 14, "bold")).pack(pady=10)
        
        self.shop_display = ctk.CTkTextbox(self.shop_frame, font=("Arial", 16), state="disabled")
        self.shop_display.pack(pady=5, padx=10, fill="both", expand=True)

        ctk.CTkButton(self.shop_frame, text="Xóa làm lại", fg_color="#e74c3c", hover_color="#c0392b", command=self.clear_shop).pack(pady=10)

        # --- KHU VỰC 4: NÚT HÀNH ĐỘNG ---
        self.send_btn = ctk.CTkButton(self, text="⚡ HỎI CLAUDE NGAY", font=("Arial", 16, "bold"), fg_color="#2ecc71", hover_color="#27ae60", height=50, command=self.send_to_claude)
        self.send_btn.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.status_label = ctk.CTkLabel(self, text="Trạng thái: Sẵn sàng!", text_color="gray")
        self.status_label.grid(row=3, column=0, columnspan=2, pady=(0, 10))

    # --- HÀM XỬ LÝ LOGIC ---
    def add_to_shop(self, champ_name):
        # TFT chỉ có 5 slot tướng trong cửa hàng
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

        # 1. Lấy thông tin định hướng đội hình
        comp1 = self.comp1_entry.get().strip()
        comp2 = self.comp2_entry.get().strip()
        
        comp_text = ""
        if comp1 or comp2:
            comps = [c for c in (comp1, comp2) if c]
            comp_text = f"Tôi đang ưu tiên hướng tới đội hình: {' hoặc '.join(comps)}. "

        # 2. Tạo câu lệnh hoàn chỉnh
        prompt = f"{comp_text}Cửa hàng của tôi hiện tại đang có: {', '.join(self.shop_list)}. Dựa vào định hướng trên và meta hiện tại, tôi nên mua tướng nào, giữ tiền hay roll tiếp?"
        pyperclip.copy(prompt)
        
        self.status_label.configure(text="Đang tự động gửi sang Claude...", text_color="green")
        self.update()

        # 3. Auto-macro gửi tin nhắn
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