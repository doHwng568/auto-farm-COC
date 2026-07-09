import easyocr
from PIL import Image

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
        Tiền xử lý: Biến chữ thành màu trắng, nền thành màu đen 
        để xóa bỏ hoàn toàn nhiễu bụi cây trong game.
        """
        img = Image.open(image_path)
        
        # 1. Chuyển ảnh về hệ ảnh xám (Grayscale)
        gray_img = img.convert('L')
        
        # 2. Nhị phân hóa (Thresholding): Ruột chữ rất sáng (>170) sẽ biến thành Trắng (255)
        # Toàn bộ nền lá cây và viền đen của chữ (<170) sẽ biến thành Đen (0)
        thresh_img = gray_img.point(lambda p: 255 if p > 170 else 0)
        
        # Lưu đè hoặc lưu thành file để kiểm tra (Bạn có thể mở file này lên xem thử)
        processed_path = "processed_resource.png"
        thresh_img.save(processed_path)
        return processed_path

    @classmethod
    def extract_numbers(cls, image_path):
        """
        Đọc ảnh sau khi đã được làm sạch nền.
        """
        reader = cls.get_reader()
        
        # Bước xử lý ảnh trước khi đưa vào AI
        clean_image_path = cls.pre_process_image(image_path)
        
        # Đọc text từ ảnh đã làm sạch
        results = reader.readtext(clean_image_path, allowlist='0123456789 ')
        
        ket_qua_so = []
        for (bbox, text, prob) in results:
            clean_text = text.replace(" ", "").strip()
            if clean_text.isdigit():
                ket_qua_so.append(int(clean_text))
                
        return ket_qua_so