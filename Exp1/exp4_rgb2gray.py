"""
实验4: 读取一幅RGB彩色图像，将其转换为灰度图像保存为.jpg格式，
       并在同一窗口显示原图像与灰度图像。
"""
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp1/HNNU.jpg"
OUT_GRAY = "/Users/lemusakuya/VSCode/DIPExp/Exp1/HNNU_gray.jpg"
OUT_FIG = "/Users/lemusakuya/VSCode/DIPExp/Exp1/exp4_result.png"

img_bgr = cv2.imread(IMG_PATH)
if img_bgr is None:
    print("e")
    exit()

gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
cv2.imwrite(OUT_GRAY, gray)

# 缩小以便显示
h, w = img_bgr.shape[:2]
scale = 800 / max(h, w)
new_w, new_h = int(w * scale), int(h * scale)
img_small = cv2.resize(img_bgr, (new_w, new_h))
gray_small = cv2.resize(gray, (new_w, new_h))

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
axes[0].imshow(img_small[:, :, ::-1])
axes[0].set_title("Original (RGB)")
axes[0].axis("off")
axes[1].imshow(gray_small, cmap="gray")
axes[1].set_title("Grayscale")
axes[1].axis("off")

plt.tight_layout()
plt.savefig(OUT_FIG, dpi=150, bbox_inches="tight")
plt.close()
