import easyocr
import cv2
import numpy as np

class OcrUtils:
    _reader = None

    @classmethod
    def get_reader(cls):
        if cls._reader is None:
            print("[*] Đang khởi tạo bộ đọc OCR...")
            cls._reader = easyocr.Reader(['en'], gpu=True) 
        return cls._reader

    @classmethod
    def pre_process_image(cls, image_path):
        """
        Tiền xử lý nâng cao bằng OpenCV: Chống nhiễu mọi loại nền game
        """
        # 1. Đọc ảnh bằng OpenCV
        img = cv2.imread(image_path)
        
        # 2. Chuyển sang ảnh xám
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 3. Nâng ngưỡng (Threshold) lên 215 để xóa sạch nền cỏ/công trình sáng màu
        _, thresh = cv2.threshold(gray, 215, 255, cv2.THRESH_BINARY)
        
        # 4. Tẩy các đốm nhiễu li ti bằng thuật toán Opening
        kernel = np.ones((2, 2), np.uint8)
        clean_thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        # 5. Nhuộm đen lề trái (16% chiều rộng) để xóa sạch icon
        height, width = clean_thresh.shape
        margin_to_clear = int(width * 0.16)
        clean_thresh[:, 0:margin_to_clear] = 0
        
        # Lưu lại ảnh để kiểm tra cấu trúc
        processed_path = "processed_resource.png"
        cv2.imwrite(processed_path, clean_thresh)
        
        return processed_path, width

    @classmethod
    def extract_numbers(cls, image_path):
        """
        Đọc số và tự động loại bỏ các khối chữ "ma" do nhiễu nền bên phải gây ra
        """
        reader = cls.get_reader()
        
        # Lấy ảnh đã làm sạch và chiều rộng ảnh (img_width)
        clean_image_path, img_width = cls.pre_process_image(image_path)
        
        # Đọc text từ ảnh
        results = reader.readtext(clean_image_path, allowlist='0123456789 ')
        
        ket_qua_so = []
        for (bbox, text, prob) in results:
            # Lấy tọa độ X bắt đầu của khối chữ (nằm ở góc trên bên trái)
            x_start = bbox[0][0]
            
            # --- BỘ LỌC X-FILTER THÔNG MINH ---
            # Số tài nguyên chuẩn luôn bắt đầu ở góc bên trái (ngay sau icon).
            # Nếu khối chữ bắt đầu từ giữa ảnh đổ về bên phải (x_start > 55% chiều rộng ảnh),
            # thì 100% đó là mảng nhiễu nền lọt lưới -> BỎ QUA LUÔN!
            if x_start > (img_width * 0.55):
                continue
                
            clean_text = text.replace(" ", "").strip()
            if clean_text.isdigit():
                ket_qua_so.append(int(clean_text))
                
        return ket_qua_so