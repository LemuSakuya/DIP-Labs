"""
实验7: 读取并保存视频（.mp4格式）。
       读取 DIP_shipin.mp4，转换为灰度视频并保存为新文件。
"""
import cv2

INPUT_VIDEO = "/Users/lemusakuya/VSCode/DIPExp/Exp1/DIP_shipin.mp4"
OUTPUT_VIDEO = "/Users/lemusakuya/VSCode/DIPExp/Exp1/DIP_shipin_gray.mp4"

capture = cv2.VideoCapture(INPUT_VIDEO)
if not capture.isOpened():
    print("e")
    exit()

frame_width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(capture.get(cv2.CAP_PROP_FPS))
frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))

fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(OUTPUT_VIDEO, fourcc, fps, (frame_width, frame_height), False)

frame_idx = 0
while capture.isOpened():
    ret, frame = capture.read()
    if not ret:
        break
    gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    out.write(gray_frame)
    frame_idx += 1
    if frame_idx % 100 == 0:
        print(f"{frame_idx}/{frame_count} FPS")

capture.release()
out.release()
cv2.destroyAllWindows()
