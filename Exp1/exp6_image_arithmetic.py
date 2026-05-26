"""
实验6: 读取两幅图像，进行加、减、乘、除运算，并显示原图像与运算结果。
       由于只有一幅图像，将原图左右分为两半作为两幅输入图像。
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp1/HNNU.jpg"
OUT_FIG = "/Users/lemusakuya/VSCode/DIPExp/Exp1/exp6_result.png"

img = cv2.imread(IMG_PATH)
if img is None:
    print("e")
    exit()

h, w = img.shape[:2]
mid = w // 2
img1 = img[:, :mid]
img2 = img[:, mid:mid * 2]

min_w = min(img1.shape[1], img2.shape[1])
img1 = img1[:, :min_w]
img2 = img2[:, :min_w]

scale = 400 / max(img1.shape[0], img1.shape[1])
new_w, new_h = int(img1.shape[1] * scale), int(img1.shape[0] * scale)
img1_s = cv2.resize(img1, (new_w, new_h))
img2_s = cv2.resize(img2, (new_w, new_h))

img1_f = img1_s.astype(np.float32)
img2_f = img2_s.astype(np.float32)

add_r = cv2.convertScaleAbs(cv2.add(img1_f, img2_f))
sub_r = cv2.convertScaleAbs(cv2.subtract(img1_f, img2_f))
mul_r = cv2.convertScaleAbs(cv2.multiply(img1_f, img2_f))
div_r = cv2.convertScaleAbs(cv2.divide(img1_f + 1.0, img2_f + 1.0))

fig, axes = plt.subplots(2, 3, figsize=(14, 9))

axes[0, 0].imshow(img1_s[:, :, ::-1])
axes[0, 0].set_title("Image 1 (Left Half)")
axes[0, 0].axis("off")

axes[0, 1].imshow(img2_s[:, :, ::-1])
axes[0, 1].set_title("Image 2 (Right Half)")
axes[0, 1].axis("off")

axes[0, 2].imshow(add_r[:, :, ::-1])
axes[0, 2].set_title("Add (img1 + img2)")
axes[0, 2].axis("off")

axes[1, 0].imshow(sub_r[:, :, ::-1])
axes[1, 0].set_title("Subtract (img1 - img2)")
axes[1, 0].axis("off")

axes[1, 1].imshow(mul_r[:, :, ::-1])
axes[1, 1].set_title("Multiply (img1 * img2)")
axes[1, 1].axis("off")

axes[1, 2].imshow(div_r[:, :, ::-1])
axes[1, 2].set_title("Divide (img1 / img2)")
axes[1, 2].axis("off")

plt.tight_layout()
plt.savefig(OUT_FIG, dpi=150, bbox_inches="tight")
plt.close()
