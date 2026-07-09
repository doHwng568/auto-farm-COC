import subprocess
import cv2
import numpy as np
import os
from PIL import Image

class AdbUtils:

    @staticmethod
    def screenshot(save_path=None):
        """
        Chụp màn hình điện thoại.

        Returns:
            numpy.ndarray: Ảnh dạng OpenCV BGR
        """
        result = subprocess.run(
            ["adb", "exec-out", "screencap", "-p"],
            capture_output=True
        )

        image = np.frombuffer(result.stdout, np.uint8)
        image = cv2.imdecode(image, cv2.IMREAD_COLOR)

        if save_path:
            cv2.imwrite(save_path, image)

        return image

    @staticmethod
    def tap(x, y):
        """
        Click vào tọa độ x, y
        """
        subprocess.run(
            ["adb", "shell", "input", "tap", str(x), str(y)]
        )

    @staticmethod
    def swipe(x1, y1, x2, y2, duration=300):
        """
        Vuốt từ điểm A đến điểm B
        """
        subprocess.run(
            [
                "adb",
                "shell",
                "input",
                "swipe",
                str(x1),
                str(y1),
                str(x2),
                str(y2),
                str(duration)
            ]
        )

    @staticmethod
    def back():
        """
        Nhấn nút Back
        """
        subprocess.run(
            ["adb", "shell", "input", "keyevent", "4"]
        )

    @staticmethod
    def home():
        """
        Nhấn nút Home
        """
        subprocess.run(
            ["adb", "shell", "input", "keyevent", "3"]
        )

    @staticmethod
    def open_app(package_name):
        """
        Mở ứng dụng theo package name
        """
        subprocess.run(
            [
                "adb",
                "shell",
                "monkey",
                "-p",
                package_name,
                "-c",
                "android.intent.category.LAUNCHER",
                "1"
            ]
        )

    @staticmethod
    def screen_resource(coords, output_path="cropped_screen.png"):
        """
        Chụp màn hình dựa trên toạ độ được cung cấp
        
        :param coords: Tuple hoặc List chứa 4 tọa độ (x1, y1, x2, y2)
        x1: tung độ điểm đầu
        y1: hoành độ điểm đầu 
        x2: tung độ điểm cuối
        y2: hoành độ điểm cuối
        """
        # Tạo tên file tạm để lưu ảnh full màn hình
        temp_file = "temp_full_capture.png"
        
        try:
            # 1. Gọi hàm screenshot có sẵn của Class để chụp full màn hình
            AdbUtils.screenshot(temp_file)
            
            # 2. Mở ảnh và cắt theo tọa độ vùng cung cấp
            img = Image.open(temp_file)
            cropped_img = img.crop(coords)
            
            # 3. Lưu lại thành file mới theo đường dẫn output_path
            if output_path:
                cropped_img.save(output_path)
                
            return cropped_img
            
        except Exception as e:
            print(f"[-] Lỗi khi chụp/cắt màn hình theo tọa độ: {e}")
            return None
            
        finally:
            # 4. Luôn luôn xóa file ảnh tạm để không làm rác thư viện code
            if os.path.exists(temp_file):
                os.remove(temp_file)