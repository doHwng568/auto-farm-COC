import subprocess
import cv2
import numpy as np
import os
import time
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
        """
        temp_file = "temp_full_capture.png"
        try:
            AdbUtils.screenshot(temp_file)
            img = Image.open(temp_file)
            cropped_img = img.crop(coords)
            
            if output_path:
                cropped_img.save(output_path)
                
            return cropped_img
        except Exception as e:
            print(f"[-] Lỗi khi chụp/cắt màn hình theo tọa độ: {e}")
            return None
        finally:
            if os.path.exists(temp_file):
                os.remove(temp_file)

    @staticmethod
    def drop_troops_line(x1, y1, x2, y2, count=8, delay=0.1):
        """
        Rải lính theo một đường thẳng từ (x1, y1) đến (x2, y2).
        
        :param x1: Tọa độ X bắt đầu
        :param y1: Tọa độ Y bắt đầu
        :param x2: Tọa độ X kết thúc
        :param y2: Tọa độ Y kết thúc
        :param count: Số lượng lính muốn rải (số điểm trên đường thẳng)
        :param delay: Thời gian nghỉ giữa mỗi lần thả lính (giây). Đặt 0 để thả lính siêu tốc.
        """
        if count <= 0:
            return

        if count == 1:
            # Dùng swipe tại chỗ (duration nhỏ) để game nhận diện thao tác chạm thực
            AdbUtils.swipe(x1, y1, x1, y1, duration=30)
            return

        # Tính toán khoảng cách (bước nhảy) giữa các tọa độ trên trục x và y
        dx = (x2 - x1) / (count - 1)
        dy = (y2 - y1) / (count - 1)

        if delay == 0:
            # Chế độ không delay: Gộp các lệnh ADB để gửi đi 1 lần nhằm tăng tốc
            cmds = []
            for i in range(count):
                target_x = int(x1 + i * dx)
                target_y = int(y1 + i * dy)
                cmds.append(f"input swipe {target_x} {target_y} {target_x} {target_y} 100")
            
            cmd_chain = " ; ".join(cmds)
            subprocess.run(["adb", "shell", cmd_chain])
        else:
            # Chế độ có delay: Lặp bình thường theo nhịp
            for i in range(count):
                target_x = int(x1 + i * dx)
                target_y = int(y1 + i * dy)
                
                AdbUtils.swipe(target_x, target_y, target_x, target_y, duration=100)
                time.sleep(delay)