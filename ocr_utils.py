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
        Đọc số, vá chữ theo hàng ngang Y, và thông minh chọn lọc ra 3 tài nguyên chính.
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
        
        # Bước 1: Lọc nhiễu lề phải
        valid_boxes = []
        for (bbox, text, prob) in results:
            x_start = bbox[0][0]
            y_top = bbox[0][1]
            if x_start > (img_width * 0.55):
                continue
            clean_text = text.replace(" ", "").strip()
            if clean_text.isdigit():
                valid_boxes.append({'x': x_start, 'y': y_top, 'text': clean_text})
        
        if not valid_boxes:
            return []

        # Bước 2: Gom nhóm theo hàng ngang (Y)
        valid_boxes.sort(key=lambda b: b['y'])
        grouped_rows = []
        for box in valid_boxes:
            placed = False
            for row in grouped_rows:
                if abs(box['y'] - row[0]['y']) < 15: 
                    row.append(box)
                    placed = True
                    break
            if not placed:
                grouped_rows.append([box])
        
        # Bước 3: Nối các chữ trong cùng một hàng từ trái qua phải
        ket_qua_so = []
        for row in grouped_rows:
            row.sort(key=lambda b: b['x'])
            combined_text = "".join([b['text'] for b in row])
            ket_qua_so.append(int(combined_text))
            
        # --- BỘ LỌC HẬU XỬ LÝ THÔNG MINH (TRÙM CUỐI) ---
        # Chỉ xử lý nếu bị lọt lưới ra 4 giá trị trở lên (ví dụ: [1581825, 1704305, 1, 12168])
        # Nếu chỉ có 3 giá trị, code sẽ bỏ qua và giữ nguyên thứ tự chuẩn chỉnh.
        if len(ket_qua_so) > 3:
            # 1. Đánh dấu vị trí ban đầu (để biết dòng nào ở trên, dòng nào ở dưới)
            indexed_nums = list(enumerate(ket_qua_so)) 
            # Kết quả ví dụ: [(0, 1581825), (1, 1704305), (2, 1), (3, 12168)]
            
            # 2. Sắp xếp theo giá trị số GIẢM DẦN để tìm các dòng "to xác" nhất
            indexed_nums.sort(key=lambda x: x[1], reverse=True)
            
            # 3. Chỉ bốc ra 3 thằng lớn nhất (loại bỏ hoàn toàn các số rác như 1, 2, 3...)
            top_3 = indexed_nums[:3] 
            # Lúc này top_3 sẽ chứa: [(1, 1704305), (0, 1581825), (3, 12168)]
            
            # 4. Sắp xếp NGƯỢC LẠI theo vị trí dòng ban đầu (index) để đưa về đúng quy chuẩn: Vàng -> Dầu -> Dầu đen
            top_3.sort(key=lambda x: x[0])
            # Trở về đúng hàng lối từ trên xuống: [(0, 1581825), (1, 1704305), (3, 12168)]
            
            # 5. Giải nén lấy lại danh sách số thuần túy
            ket_qua_so = [val for idx, val in top_3]
            
        return ket_qua_so