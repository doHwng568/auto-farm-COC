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
        Tiền xử lý nâng cao bằng OpenCV như cũ
        """
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 215, 255, cv2.THRESH_BINARY)
        
        kernel = np.ones((2, 2), np.uint8)
        clean_thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        
        height, width = clean_thresh.shape
        margin_to_clear = int(width * 0.16)
        clean_thresh[:, 0:margin_to_clear] = 0
        
        processed_path = "processed_resource.png"
        cv2.imwrite(processed_path, clean_thresh)
        
        return processed_path, width

    @classmethod
    def extract_numbers(cls, image_path):
        """
        Đọc số và tự động vá các số bị tách rời dựa trên tọa độ hàng ngang (Y)
        """
        reader = cls.get_reader()
        clean_image_path, img_width = cls.pre_process_image(image_path)
        
        results = reader.readtext(
            clean_image_path, 
            allowlist='0123456789 ',
            text_threshold=0.3,
            low_text=0.2,
            add_margin=0.2
        )
        
        # Bước 1: Lọc bỏ nhiễu lề phải và chuẩn hóa dữ liệu tọa độ
        valid_boxes = []
        for (bbox, text, prob) in results:
            x_start = bbox[0][0] # Tọa độ X (bên trái)
            y_top = bbox[0][1]   # Tọa độ Y (bên trên)
            
            if x_start > (img_width * 0.55):
                continue
                
            clean_text = text.replace(" ", "").strip()
            if clean_text.isdigit():
                valid_boxes.append({
                    'x': x_start,
                    'y': y_top,
                    'text': clean_text
                })
        
        if not valid_boxes:
            return []

        # Bước 2: Sắp xếp tất cả các hộp theo chiều từ trên xuống dưới (Y tăng dần)
        valid_boxes.sort(key=lambda b: b['y'])
        
        # Bước 3: Gom nhóm các hộp nằm trên cùng một dòng ngang (sai lệch Y không quá 15 pixel)
        grouped_rows = []
        for box in valid_boxes:
            placed = False
            for row in grouped_rows:
                # Nếu hộp này có độ cao Y suýt soát với hộp đầu tiên của hàng đó
                if abs(box['y'] - row[0]['y']) < 15: 
                    row.append(box)
                    placed = True
                    break
            if not placed:
                grouped_rows.append([box])
        
        # Bước 4: Với mỗi hàng, xếp các chữ từ trái qua phải (X tăng dần) rồi nối lại
        ket_qua_so = []
        for row in grouped_rows:
            row.sort(key=lambda b: b['x']) # Xếp từ trái sang phải
            combined_text = "".join([b['text'] for b in row]) # Nối chuỗi số lại
            ket_qua_so.append(int(combined_text))
            
        return ket_qua_so