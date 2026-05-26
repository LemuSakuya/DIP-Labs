"""
实验2: 读取并显示一幅.jpg格式的图像，并将新图像存储成bmp, png格式并显示出来。
"""
import cv2

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp1/HNNU.jpg"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp1/"

img = cv2.imread(IMG_PATH)
if img is None:
    print("e")
    exit()

# 保存为 BMP 和 PNG
cv2.imwrite(OUT_DIR + "HNNU_copy.bmp", img)
cv2.imwrite(OUT_DIR + "HNNU_copy.png", img)

# 同时保存缩略图用于展示
h, w = img.shape[:2]
scale = 800 / max(h, w)
small = cv2.resize(img, (int(w * scale), int(h * scale)))
cv2.imwrite(OUT_DIR + "exp2_result_preview.png", small)
