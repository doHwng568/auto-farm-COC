from adb_utils import AdbUtils
from ocr_utils import OcrUtils
import time

def main():
    #attack find
    AdbUtils.tap(120, 1000)

    time.sleep(1)

    #find match
    AdbUtils.tap(300, 800)

    time.sleep(1.5)

    #attack
    AdbUtils.tap(1900, 980)
    
    time.sleep(6)
    
    # vung_can_lay = (120, 145, 320, 310)
    # AdbUtils.screen_resource(coords=vung_can_lay, output_path="resource.png")
    
    # resource = OcrUtils.extract_numbers("resource.png")
        
    # if(resource[0] >= 600000 and resource[1] >= 600000):
    #vuot len
    AdbUtils.swipe(1200, 300, 1200, 600)
    time.sleep(1)
    
    # goblin
    AdbUtils.tap(550, 1000)
    
    # Giúp game kịp nhận diện nếu bấm nhanh quá bị nuốt lệnh
    AdbUtils.drop_troops_line(1170, 100, 300, 700)  
    AdbUtils.drop_troops_line(1170, 100, 1900, 700)   # (1170, 100)  -> (300, 700)
    
    #cong thanh binh
    AdbUtils.tap(450, 1000)
    AdbUtils.drop_troops_line(1170, 100, 1900, 700, 3, 0.3)  # (1150, 100) -> (1850, 700)
    AdbUtils.drop_troops_line(1170, 100, 300, 700, 3, 0.3)
    time.sleep(0.3)
    
    # goblin turn 2
    AdbUtils.tap(550, 1000)
    AdbUtils.drop_troops_line(1170, 100, 1900, 700)  # (1150, 100) -> (1850, 700)
    AdbUtils.drop_troops_line(1170, 100, 300, 700)
    
    #vuot xuong
    AdbUtils.swipe(1200, 600, 1200, 300)
    AdbUtils.swipe(1200, 600, 1200, 300)
    AdbUtils.swipe(1200, 600, 1200, 300)
    
    # goblin turn 1
    AdbUtils.drop_troops_line(1170, 820, 290, 200)
    AdbUtils.drop_troops_line(1170, 820, 2100, 160)
    
    #cong thanh binh
    AdbUtils.tap(450, 1000)
    AdbUtils.drop_troops_line(1170, 820, 290, 200, 3, 0.3)  # (1150, 100) -> (1850, 700)
    AdbUtils.drop_troops_line(1170, 820, 2100, 160, 3, 0.3)
    time.sleep(0.3)
    
    # goblin turn 2
    AdbUtils.tap(550, 1000)
    AdbUtils.drop_troops_line(1170, 820, 290, 200)
    AdbUtils.drop_troops_line(1170, 820, 2100, 160)
    
    time.sleep(3)
    
    # click end
    AdbUtils.tap(200, 800)
    time.sleep(0.3)
    
    # confirm
    AdbUtils.tap(1480, 750)
    time.sleep(0.3)
    # return home
    AdbUtils.tap(1120, 920)
    time.sleep(5)
    
if __name__ == "__main__":
    while True:
        main()