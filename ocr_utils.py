import easyocr
from PIL import Image, ImageDraw  # Thêm ImageDraw để xóa icon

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
        Tiền xử lý nâng cao: Nhị phân hóa + Xóa bỏ lề chứa Icon nhiễu
        """
        img = Image.open(image_path)
        
        # 1. Chuyển ảnh về hệ ảnh xám (Grayscale)
        gray_img = img.convert('L')
        
        # 2. Nhị phân hóa (Thresholding)
        thresh_img = gray_img.point(lambda p: 255 if p > 170 else 0)
        
        # 3. XÓA ICON NHIỄU Ở LỀ TRÁI:
        # Lấy kích thước ảnh
        width, height = thresh_img.size
        # Tính toán độ rộng cần xóa (ví dụ: lấy 16% chiều rộng bên trái nơi chứa icon)
        margin_to_clear = int(width * 0.16)
        
        # Vẽ một hình chữ nhật màu đen (giá trị 0) đè lên vùng icon
        canvas = ImageDraw.Draw(thresh_img)
        canvas.rectangle([0, 0, margin_to_clear, height], fill=0)
        
        # Lưu lại file ảnh đã làm sạch hoàn toàn
        processed_path = "processed_resource.png"
        thresh_img.save(processed_path)
        return processed_path

    @classmethod
    def extract_numbers(cls, image_path):
        """
        Đọc ảnh sau khi đã được dọn sạch cả nền lẫn icon nhiễu.
        """
        reader = cls.get_reader()
        
        # Gọi hàm làm sạch ảnh
        clean_image_path = cls.pre_process_image(image_path)
        
        # Đọc text từ ảnh đã làm sạch
        results = reader.readtext(clean_image_path, allowlist='0123456789 ')
        
        ket_qua_so = []
        for (bbox, text, prob) in results:
            clean_text = text.replace(" ", "").strip()
            if clean_text.isdigit():
                ket_qua_so.append(int(clean_text))
                
        return ket_qua_so