"""
实验3: 读取一幅RGB彩色图像，在同一窗口输出原图像及R, G, B三个分量图像。
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp1/HNNU.jpg"
OUT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp1/exp3_result.png"

img_bgr = cv2.imread(IMG_PATH)
if img_bgr is None:
    print("e")
    exit()

h, w = img_bgr.shape[:2]
scale = 800 / max(h, w)
new_w, new_h = int(w * scale), int(h * scale)
img_small = cv2.resize(img_bgr, (new_w, new_h))

b, g, r = cv2.split(img_small)
zeros = np.zeros_like(b)
r_channel = cv2.merge([zeros, zeros, r])
g_channel = cv2.merge([zeros, g, zeros])
b_channel = cv2.merge([b, zeros, zeros])

img_rgb_small = img_small[:, :, ::-1]

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
axes[0, 0].imshow(img_rgb_small)
axes[0, 0].set_title("Original (RGB)")
axes[0, 0].axis("off")
axes[0, 1].imshow(r_channel[:, :, ::-1])
axes[0, 1].set_title("R Channel")
axes[0, 1].axis("off")
axes[1, 0].imshow(g_channel[:, :, ::-1])
axes[1, 0].set_title("G Channel")
axes[1, 0].axis("off")
axes[1, 1].imshow(b_channel[:, :, ::-1])
axes[1, 1].set_title("B Channel")
axes[1, 1].axis("off")

plt.tight_layout()
plt.savefig(OUT_PATH, dpi=150, bbox_inches="tight")
plt.close()
