from adb_utils import AdbUtils
import time

def main():
    AdbUtils.tap(120, 1000)

    time.sleep(1)

    AdbUtils.tap(300, 800)

    time.sleep(1.5)

    AdbUtils.tap(1900, 980)
    
    time.sleep(2.5)
    
    vung_can_lay = (150, 145, 300, 310)
    AdbUtils.screen_resource(coords=vung_can_lay, output_path="resource.png")
    
if __name__ == "__main__":
    main()