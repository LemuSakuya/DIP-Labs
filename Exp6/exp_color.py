"""
实验六 彩色图像处理
包括：颜色空间转换（RGB/HSV/YCbCr）、直方图均衡化、彩色图像分割、伪彩色处理
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp6/HNNU.jpg"
MEDICAL_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp6/medical_image.JPG"
REF_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp6/reference_image.jpeg"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp6/results/"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

img_bgr = cv2.imread(IMG_PATH)
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
assert img_bgr is not None, "主图像加载失败！"

h, w = img_rgb.shape[:2]
scale = 600 / max(h, w)
img_rgb_s = cv2.resize(img_rgb, (int(w * scale), int(h * scale)))
img_bgr_s = cv2.resize(img_bgr, (int(w * scale), int(h * scale)))

# ============================================================
# 6.1 颜色空间转换 (RGB ↔ HSV ↔ YCbCr)
# ============================================================
print("=== 6.1 颜色空间转换 ===")

hsv = cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2HSV)
ycbcr = cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2YCrCb)
lab = cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2LAB)

# 分离通道
h_ch, s_ch, v_ch = cv2.split(hsv)
y_ch, cb_ch, cr_ch = cv2.split(ycbcr)
l_ch, a_ch, b_ch_lab = cv2.split(lab)

# 转换回RGB验证
rgb_from_hsv = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
rgb_from_ycbcr = cv2.cvtColor(ycbcr, cv2.COLOR_YCrCb2RGB)

fig, axes = plt.subplots(3, 5, figsize=(20, 13))

# RGB 原图与通道
axes[0, 0].imshow(img_rgb_s)
axes[0, 0].set_title("Original RGB")
axes[0, 0].axis('off')

axes[0, 1].imshow(img_rgb_s[:, :, 0], cmap='Reds')
axes[0, 1].set_title("R Channel")
axes[0, 1].axis('off')

axes[0, 2].imshow(img_rgb_s[:, :, 1], cmap='Greens')
axes[0, 2].set_title("G Channel")
axes[0, 2].axis('off')

axes[0, 3].imshow(img_rgb_s[:, :, 2], cmap='Blues')
axes[0, 3].set_title("B Channel")
axes[0, 3].axis('off')

axes[0, 4].text(0.5, 0.5, "RGB Color Space\n\nAdditive Model\n(R, G, B) ∈ [0,255]³",
                ha='center', va='center', transform=axes[0, 4].transAxes, fontsize=10)
axes[0, 4].axis('off')

# HSV
axes[1, 0].imshow(cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB))
axes[1, 0].set_title("HSV Image")
axes[1, 0].axis('off')

axes[1, 1].imshow(h_ch, cmap='hsv')
axes[1, 1].set_title("H (Hue)")
axes[1, 1].axis('off')

axes[1, 2].imshow(s_ch, cmap='gray')
axes[1, 2].set_title("S (Saturation)")
axes[1, 2].axis('off')

axes[1, 3].imshow(v_ch, cmap='gray')
axes[1, 3].set_title("V (Value)")
axes[1, 3].axis('off')

axes[1, 4].text(0.5, 0.5, "HSV Color Space\n\nH ∈ [0,179]\nS, V ∈ [0,255]",
                ha='center', va='center', transform=axes[1, 4].transAxes, fontsize=10)
axes[1, 4].axis('off')

# YCbCr
axes[2, 0].imshow(cv2.cvtColor(ycbcr, cv2.COLOR_YCrCb2RGB))
axes[2, 0].set_title("YCbCr Image")
axes[2, 0].axis('off')

axes[2, 1].imshow(y_ch, cmap='gray')
axes[2, 1].set_title("Y (Luminance)")
axes[2, 1].axis('off')

axes[2, 2].imshow(cb_ch, cmap='gray')
axes[2, 2].set_title("Cb (Blue Chroma)")
axes[2, 2].axis('off')

axes[2, 3].imshow(cr_ch, cmap='gray')
axes[2, 3].set_title("Cr (Red Chroma)")
axes[2, 3].axis('off')

axes[2, 4].text(0.5, 0.5, "YCbCr Color Space\n\nLuminance + Chrominance\nSeparates brightness\nfrom color info",
                ha='center', va='center', transform=axes[2, 4].transAxes, fontsize=10)
axes[2, 4].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp1_color_spaces.png", dpi=150, bbox_inches='tight')
plt.close()
print("颜色空间转换已保存")

# ============================================================
# 6.2 彩色直方图均衡化
# ============================================================
print("=== 6.2 彩色直方图均衡化 ===")

# 方法1: 分别对RGB每个通道均衡化
r, g, b = cv2.split(img_bgr_s)
r_eq = cv2.equalizeHist(r)
g_eq = cv2.equalizeHist(g)
b_eq = cv2.equalizeHist(b)
rgb_eq_split = cv2.merge([b_eq, g_eq, r_eq])

# 方法2: 在HSV空间仅对V通道均衡化（推荐方法）
h, s, v = cv2.split(hsv)
v_eq = cv2.equalizeHist(v)
hsv_eq = cv2.merge([h, s, v_eq])
hsv_eq_rgb = cv2.cvtColor(hsv_eq, cv2.COLOR_HSV2BGR)

# 方法3: 在YCbCr空间仅对Y通道均衡化
y_ch_new, cb_ch, cr_ch = cv2.split(ycbcr)
y_eq = cv2.equalizeHist(y_ch_new)
ycbcr_eq = cv2.merge([y_eq, cb_ch, cr_ch])
ycbcr_eq_rgb = cv2.cvtColor(ycbcr_eq, cv2.COLOR_YCrCb2BGR)

# 方法4: CLAHE 在V通道
clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
v_clahe = clahe.apply(v)
hsv_clahe = cv2.merge([h, s, v_clahe])
hsv_clahe_rgb = cv2.cvtColor(hsv_clahe, cv2.COLOR_HSV2BGR)

fig, axes = plt.subplots(2, 4, figsize=(18, 10))

axes[0, 0].imshow(cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2RGB))
axes[0, 0].set_title("Original")
axes[0, 0].axis('off')

axes[0, 1].imshow(cv2.cvtColor(rgb_eq_split, cv2.COLOR_BGR2RGB))
axes[0, 1].set_title("RGB Split Equalization\n(color distortion)")
axes[0, 1].axis('off')

axes[0, 2].imshow(cv2.cvtColor(hsv_eq_rgb, cv2.COLOR_BGR2RGB))
axes[0, 2].set_title("HSV V-Channel Equalization\n(preserves color)")
axes[0, 2].axis('off')

axes[0, 3].imshow(cv2.cvtColor(ycbcr_eq_rgb, cv2.COLOR_BGR2RGB))
axes[0, 3].set_title("YCbCr Y-Channel Equalization\n(preserves color)")
axes[0, 3].axis('off')

axes[1, 0].imshow(cv2.cvtColor(hsv_clahe_rgb, cv2.COLOR_BGR2RGB))
axes[1, 0].set_title("HSV CLAHE (V-Channel)")
axes[1, 0].axis('off')

# 直方图对比
for i, (img, name, color) in enumerate([
    (v, "Original V", 'blue'),
    (v_eq, "Equalized V", 'orange'),
    (v_clahe, "CLAHE V", 'green')
]):
    hist = cv2.calcHist([img], [0], None, [256], [0, 256])
    axes[1, 1].plot(hist, color=color, label=name, alpha=0.7)
axes[1, 1].legend(fontsize=8)
axes[1, 1].set_title("V-Channel Histogram")
axes[1, 1].set_xlim([0, 255])

# RGB直方图对比
for ch, name, color in [(r, 'R', 'red'), (g, 'G', 'green'), (b, 'B', 'blue')]:
    hist_eq_ch = cv2.calcHist([cv2.equalizeHist(ch)], [0], None, [256], [0, 256])
    axes[1, 2].plot(hist_eq_ch, color=color, label=f"{name}_eq", alpha=0.7)
axes[1, 2].legend(fontsize=8)
axes[1, 2].set_title("RGB Split Eq Histograms")
axes[1, 2].set_xlim([0, 255])

# 图像质量指标
psnr_rgb = cv2.PSNR(img_bgr_s, rgb_eq_split)
psnr_hsv = cv2.PSNR(img_bgr_s, hsv_eq_rgb)
psnr_ycbcr = cv2.PSNR(img_bgr_s, ycbcr_eq_rgb)
axes[1, 3].text(0.5, 0.5,
    f"PSNR Comparison (vs Original)\n\n"
    f"RGB Split:  {psnr_rgb:.2f} dB\n"
    f"HSV V-Ch:   {psnr_hsv:.2f} dB\n"
    f"YCbCr Y-Ch: {psnr_ycbcr:.2f} dB\n\n"
    f"Lower PSNR for RGB method\n"
    f"indicates color distortion\n"
    f"from separate channel equalization.",
    ha='center', va='center', transform=axes[1, 3].transAxes, fontsize=9)
axes[1, 3].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp2_color_equalization.png", dpi=150, bbox_inches='tight')
plt.close()
print("彩色直方图均衡化已保存")

# ============================================================
# 6.3 彩色图像分割
# ============================================================
print("=== 6.3 彩色图像分割 ===")

# 6.3.1 基于颜色的阈值分割 (HSV空间)
# 提取蓝色天空/建筑区域
lower_blue = np.array([90, 20, 20])
upper_blue = np.array([140, 255, 255])
mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)
segmented_blue = cv2.bitwise_and(img_bgr_s, img_bgr_s, mask=mask_blue)

# 提取绿色植被
lower_green = np.array([30, 20, 20])
upper_green = np.array([85, 255, 255])
mask_green = cv2.inRange(hsv, lower_green, upper_green)
segmented_green = cv2.bitwise_and(img_bgr_s, img_bgr_s, mask=mask_green)

# 6.3.2 K-means 聚类分割
def kmeans_segmentation(img, k=3):
    pixels = img.reshape(-1, 3).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    centers = np.uint8(centers)
    segmented = centers[labels.flatten()]
    return segmented.reshape(img.shape)

kmeans_k3 = kmeans_segmentation(img_bgr_s, 3)
kmeans_k5 = kmeans_segmentation(img_bgr_s, 5)
kmeans_k8 = kmeans_segmentation(img_bgr_s, 8)

fig, axes = plt.subplots(2, 4, figsize=(18, 10))

axes[0, 0].imshow(cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2RGB))
axes[0, 0].set_title("Original Image")
axes[0, 0].axis('off')

axes[0, 1].imshow(mask_blue, cmap='gray')
axes[0, 1].set_title("Blue Mask\n(HSV Threshold)")
axes[0, 1].axis('off')

axes[0, 2].imshow(cv2.cvtColor(segmented_blue, cv2.COLOR_BGR2RGB))
axes[0, 2].set_title("Blue Region Extracted")
axes[0, 2].axis('off')

axes[0, 3].imshow(cv2.cvtColor(segmented_green, cv2.COLOR_BGR2RGB))
axes[0, 3].set_title("Green Region Extracted")
axes[0, 3].axis('off')

axes[1, 0].imshow(cv2.cvtColor(kmeans_k3, cv2.COLOR_BGR2RGB))
axes[1, 0].set_title("K-Means (K=3)")
axes[1, 0].axis('off')

axes[1, 1].imshow(cv2.cvtColor(kmeans_k5, cv2.COLOR_BGR2RGB))
axes[1, 1].set_title("K-Means (K=5)")
axes[1, 1].axis('off')

axes[1, 2].imshow(cv2.cvtColor(kmeans_k8, cv2.COLOR_BGR2RGB))
axes[1, 2].set_title("K-Means (K=8)")
axes[1, 2].axis('off')

# HSV颜色空间中的像素分布
pixels_sample = hsv.reshape(-1, 3)[::50]  # 采样
axes[1, 3].scatter(pixels_sample[:, 1], pixels_sample[:, 2],
                   c=pixels_sample[:, 0], cmap='hsv', alpha=0.5, s=5)
axes[1, 3].set_xlabel("Saturation")
axes[1, 3].set_ylabel("Value")
axes[1, 3].set_title("Pixel Distribution in SV Space\n(Color = Hue)")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_color_segmentation.png", dpi=150, bbox_inches='tight')
plt.close()
print("彩色图像分割已保存")

# ============================================================
# 6.4 伪彩色处理
# ============================================================
print("=== 6.4 伪彩色处理 ===")

img_gray_s = cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2GRAY)

# 多种伪彩色映射
colormaps = {
    "Jet": cv2.COLORMAP_JET,
    "Hot": cv2.COLORMAP_HOT,
    "Cool": cv2.COLORMAP_COOL,
    "Rainbow": cv2.COLORMAP_RAINBOW,
    "Bone": cv2.COLORMAP_BONE,
    "Spring": cv2.COLORMAP_SPRING,
    "Summer": cv2.COLORMAP_SUMMER,
    "Autumn": cv2.COLORMAP_AUTUMN,
    "Winter": cv2.COLORMAP_WINTER,
    "HSV": cv2.COLORMAP_HSV,
    "Pink": cv2.COLORMAP_PINK,
    "Ocean": cv2.COLORMAP_OCEAN,
}

fig, axes = plt.subplots(3, 4, figsize=(18, 14))

axes[0, 0].imshow(img_gray_s, cmap='gray')
axes[0, 0].set_title("Original Grayscale")
axes[0, 0].axis('off')

for i, (name, cmap) in enumerate(colormaps.items()):
    row, col = (i + 1) // 4, (i + 1) % 4
    if row < 3:
        pseudo = cv2.applyColorMap(img_gray_s, cmap)
        axes[row, col].imshow(cv2.cvtColor(pseudo, cv2.COLOR_BGR2RGB))
        axes[row, col].set_title(f"{name}")
        axes[row, col].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_pseudo_color.png", dpi=150, bbox_inches='tight')
plt.close()
print("伪彩色处理已保存")

# ============================================================
# 6.5 色彩调整与增强
# ============================================================
print("=== 6.5 色彩调整 ===")

# 饱和度增强
hsv_enhanced = hsv.copy()
hsv_enhanced[:, :, 1] = np.clip(hsv[:, :, 1].astype(np.float32) * 1.5, 0, 255).astype(np.uint8)
sat_enhanced = cv2.cvtColor(hsv_enhanced, cv2.COLOR_HSV2BGR)

# 色调偏移
hsv_shifted = hsv.copy()
hsv_shifted[:, :, 0] = (hsv[:, :, 0].astype(np.int32) + 30) % 180
hsv_shifted = hsv_shifted.astype(np.uint8)
hue_shifted = cv2.cvtColor(hsv_shifted, cv2.COLOR_HSV2BGR)

# 亮度增强 (V通道)
hsv_bright = hsv.copy()
hsv_bright[:, :, 2] = np.clip(hsv[:, :, 2].astype(np.float32) * 1.3, 0, 255).astype(np.uint8)
bright_enhanced = cv2.cvtColor(hsv_bright, cv2.COLOR_HSV2BGR)

# Gamma校正 on V
gamma = 0.6
v_float = hsv[:, :, 2].astype(np.float32) / 255.0
v_gamma = np.power(v_float, gamma) * 255
hsv_gamma = hsv.copy()
hsv_gamma[:, :, 2] = np.clip(v_gamma, 0, 255).astype(np.uint8)
gamma_corrected = cv2.cvtColor(hsv_gamma, cv2.COLOR_HSV2BGR)

fig, axes = plt.subplots(2, 3, figsize=(15, 10))

axes[0, 0].imshow(cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2RGB))
axes[0, 0].set_title("Original")
axes[0, 0].axis('off')

axes[0, 1].imshow(cv2.cvtColor(sat_enhanced, cv2.COLOR_BGR2RGB))
axes[0, 1].set_title("Saturation ×1.5")
axes[0, 1].axis('off')

axes[0, 2].imshow(cv2.cvtColor(hue_shifted, cv2.COLOR_BGR2RGB))
axes[0, 2].set_title("Hue +30°")
axes[0, 2].axis('off')

axes[1, 0].imshow(cv2.cvtColor(bright_enhanced, cv2.COLOR_BGR2RGB))
axes[1, 0].set_title("Brightness ×1.3")
axes[1, 0].axis('off')

axes[1, 1].imshow(cv2.cvtColor(gamma_corrected, cv2.COLOR_BGR2RGB))
axes[1, 1].set_title("Gamma Correction (γ=0.6)")
axes[1, 1].axis('off')

# 调整前后各通道对比
for ch_name, orig, enhanced in [
    ('Saturation', hsv[:,:,1], hsv_enhanced[:,:,1]),
    ('Value', hsv[:,:,2], hsv_bright[:,:,2]),
]:
    hist_orig = cv2.calcHist([orig], [0], None, [256], [0, 256])
    hist_enh = cv2.calcHist([enhanced], [0], None, [256], [0, 256])
    axes[1, 2].plot(hist_orig, alpha=0.5, label=f'{ch_name} Orig')
    axes[1, 2].plot(hist_enh, alpha=0.5, label=f'{ch_name} Enh')
axes[1, 2].legend(fontsize=8)
axes[1, 2].set_title("Channel Histogram Changes")
axes[1, 2].set_xlim([0, 255])

plt.tight_layout()
plt.savefig(OUT_DIR + "exp5_color_enhancement.png", dpi=150, bbox_inches='tight')
plt.close()
print("色彩调整已保存")

# ============================================================
# 6.6 彩色图像滤波
# ============================================================
print("=== 6.6 彩色图像滤波 ===")

# 给彩色图像添加噪声
def add_salt_pepper_color(img, prob=0.02):
    noisy = img.copy()
    for ch in range(3):
        mask_salt = np.random.random(img[:,:,ch].shape) < (prob / 2)
        mask_pepper = np.random.random(img[:,:,ch].shape) < (prob / 2)
        noisy[:,:,ch][mask_salt] = 255
        noisy[:,:,ch][mask_pepper] = 0
    return noisy

noisy_color = add_salt_pepper_color(img_bgr_s.copy(), 0.03)

# 分别对每个通道中值滤波
median_color = np.zeros_like(noisy_color)
for ch in range(3):
    median_color[:, :, ch] = cv2.medianBlur(noisy_color[:, :, ch], 5)

# 高斯滤波每通道
gauss_color = cv2.GaussianBlur(noisy_color, (5, 5), 1.5)

# 双边滤波 (保持边缘)
bilateral_color = cv2.bilateralFilter(noisy_color, 9, 75, 75)

fig, axes = plt.subplots(2, 3, figsize=(15, 10))

axes[0, 0].imshow(cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2RGB))
axes[0, 0].set_title("Original")
axes[0, 0].axis('off')

axes[0, 1].imshow(cv2.cvtColor(noisy_color, cv2.COLOR_BGR2RGB))
axes[0, 1].set_title(f"S&P Noise p=0.03\nPSNR: {cv2.PSNR(img_bgr_s, noisy_color):.2f}dB")
axes[0, 1].axis('off')

axes[0, 2].imshow(cv2.cvtColor(gauss_color, cv2.COLOR_BGR2RGB))
axes[0, 2].set_title(f"Gaussian 5×5\nPSNR: {cv2.PSNR(img_bgr_s, gauss_color):.2f}dB")
axes[0, 2].axis('off')

axes[1, 0].imshow(cv2.cvtColor(median_color, cv2.COLOR_BGR2RGB))
axes[1, 0].set_title(f"Median 5×5\nPSNR: {cv2.PSNR(img_bgr_s, median_color):.2f}dB")
axes[1, 0].axis('off')

axes[1, 1].imshow(cv2.cvtColor(bilateral_color, cv2.COLOR_BGR2RGB))
axes[1, 1].set_title(f"Bilateral 9×9\nPSNR: {cv2.PSNR(img_bgr_s, bilateral_color):.2f}dB")
axes[1, 1].axis('off')

# PSNR 对比柱状图
psnrs = [
    cv2.PSNR(img_bgr_s, noisy_color),
    cv2.PSNR(img_bgr_s, gauss_color),
    cv2.PSNR(img_bgr_s, median_color),
    cv2.PSNR(img_bgr_s, bilateral_color),
]
labels = ['Noisy', 'Gaussian', 'Median', 'Bilateral']
colors_bar = ['red', 'orange', 'green', 'blue']
axes[1, 2].bar(labels, psnrs, color=colors_bar)
axes[1, 2].set_ylabel("PSNR (dB)")
axes[1, 2].set_title("PSNR Comparison")
for i, v in enumerate(psnrs):
    axes[1, 2].text(i, v + 0.3, f'{v:.1f}', ha='center', fontsize=9)

plt.tight_layout()
plt.savefig(OUT_DIR + "exp6_color_filtering.png", dpi=150, bbox_inches='tight')
plt.close()
print("彩色图像滤波已保存")

# ============================================================
# 综合对比图
# ============================================================
fig, axes = plt.subplots(3, 4, figsize=(18, 14))

results = [
    ("Original", cv2.cvtColor(img_bgr_s, cv2.COLOR_BGR2RGB)),
    ("HSV V-Ch Eq", cv2.cvtColor(hsv_eq_rgb, cv2.COLOR_BGR2RGB)),
    ("K-Means K=5", cv2.cvtColor(kmeans_k5, cv2.COLOR_BGR2RGB)),
    ("Jet PseudoColor", cv2.cvtColor(cv2.applyColorMap(img_gray_s, cv2.COLORMAP_JET), cv2.COLOR_BGR2RGB)),
    ("Saturation ×1.5", cv2.cvtColor(sat_enhanced, cv2.COLOR_BGR2RGB)),
    ("Hue Shifted +30°", cv2.cvtColor(hue_shifted, cv2.COLOR_BGR2RGB)),
    ("Gamma γ=0.6", cv2.cvtColor(gamma_corrected, cv2.COLOR_BGR2RGB)),
    ("Bilateral Denoised", cv2.cvtColor(bilateral_color, cv2.COLOR_BGR2RGB)),
    ("Blue Region", cv2.cvtColor(segmented_blue, cv2.COLOR_BGR2RGB)),
    ("Green Region", cv2.cvtColor(segmented_green, cv2.COLOR_BGR2RGB)),
    ("Hot PseudoColor", cv2.cvtColor(cv2.applyColorMap(img_gray_s, cv2.COLORMAP_HOT), cv2.COLOR_BGR2RGB)),
    ("Rainbow PseudoColor", cv2.cvtColor(cv2.applyColorMap(img_gray_s, cv2.COLORMAP_RAINBOW), cv2.COLOR_BGR2RGB)),
]

for i, (name, img) in enumerate(results):
    row, col = i // 4, i % 4
    axes[row, col].imshow(img)
    axes[row, col].set_title(name, fontsize=10)
    axes[row, col].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp7_comprehensive.png", dpi=150, bbox_inches='tight')
plt.close()
print("综合对比图已保存")

print("\n=== 实验六全部完成 ===")
