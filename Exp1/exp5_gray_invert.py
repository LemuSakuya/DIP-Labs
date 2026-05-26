"""
实验5: 将实验4中得到的灰度图像进行翻转操作（反转），
       同一窗口显示灰度图像及反转操作得到的图像。
"""
import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp1/HNNU.jpg"
OUT_FIG = "/Users/lemusakuya/VSCode/DIPExp/Exp1/exp5_result.png"

img_bgr = cv2.imread(IMG_PATH)
if img_bgr is None:
    print("e")
    exit()

gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
inverted = 255 - gray

h, w = gray.shape
scale = 800 / max(h, w)
new_w, new_h = int(w * scale), int(h * scale)
gray_small = cv2.resize(gray, (new_w, new_h))
inverted_small = cv2.resize(inverted, (new_w, new_h))

fig, axes = plt.subplots(1, 2, figsize=(10, 5))
axes[0].imshow(gray_small, cmap="gray")
axes[0].set_title("Grayscale")
axes[0].axis("off")
axes[1].imshow(inverted_small, cmap="gray")
axes[1].set_title("Inverted (255 - gray)")
axes[1].axis("off")

plt.tight_layout()
plt.savefig(OUT_FIG, dpi=150, bbox_inches="tight")
plt.close()
