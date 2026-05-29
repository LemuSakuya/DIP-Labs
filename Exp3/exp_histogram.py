"""
实验三 图像直方图处理
包括：RGB通道直方图、直方图均衡化、直方图匹配、相似性度量
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

# 配置路径
IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp3/HNNU.jpg"
REF_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp3/reference_image.jpeg"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp3/results/"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

# 读取图像
img_color = cv2.imread(IMG_PATH)
img_gray = cv2.imread(IMG_PATH, 0)
img_ref_color = cv2.imread(REF_PATH)
img_ref_gray = cv2.imread(REF_PATH, 0)

assert img_color is not None, "主图像加载失败！"
assert img_ref_color is not None, "参考图像加载失败！"

h, w = img_gray.shape
scale = 800 / max(h, w)
img_color_s = cv2.resize(img_color, (int(w * scale), int(h * scale)))
img_gray_s = cv2.resize(img_gray, (int(w * scale), int(h * scale)))

# ============================================================
# 3.1 计算并绘制RGB通道直方图
# ============================================================
print("=== 3.1 RGB通道直方图 ===")

b, g, r = cv2.split(img_color)
hist_r = cv2.calcHist([r], [0], None, [256], [0, 256])
hist_g = cv2.calcHist([g], [0], None, [256], [0, 256])
hist_b = cv2.calcHist([b], [0], None, [256], [0, 256])
hist_gray = cv2.calcHist([img_gray], [0], None, [256], [0, 256])

# 构建纯色通道显示
zeros = np.zeros_like(b)
r_img = cv2.merge([zeros, zeros, r])
g_img = cv2.merge([zeros, g, zeros])
b_img = cv2.merge([b, zeros, zeros])

fig = plt.figure(figsize=(16, 12))

# 原图
ax1 = fig.add_subplot(3, 4, 1)
ax1.imshow(cv2.cvtColor(cv2.resize(img_color, (int(w * 0.3), int(h * 0.3))), cv2.COLOR_BGR2RGB))
ax1.set_title("Original Image")
ax1.axis('off')

# R通道
ax2 = fig.add_subplot(3, 4, 2)
ax2.imshow(cv2.resize(r_img, (int(w * 0.3), int(h * 0.3))))
ax2.set_title("Red Component")
ax2.axis('off')

# G通道
ax3 = fig.add_subplot(3, 4, 3)
ax3.imshow(cv2.resize(g_img, (int(w * 0.3), int(h * 0.3))))
ax3.set_title("Green Component")
ax3.axis('off')

# B通道
ax4 = fig.add_subplot(3, 4, 4)
ax4.imshow(cv2.resize(b_img, (int(w * 0.3), int(h * 0.3))))
ax4.set_title("Blue Component")
ax4.axis('off')

# R直方图
ax5 = fig.add_subplot(3, 4, 6)
ax5.plot(hist_r, color='red')
ax5.set_title("Red Histogram")
ax5.set_xlim([0, 256])

# G直方图
ax6 = fig.add_subplot(3, 4, 7)
ax6.plot(hist_g, color='green')
ax6.set_title("Green Histogram")
ax6.set_xlim([0, 256])

# B直方图
ax7 = fig.add_subplot(3, 4, 8)
ax7.plot(hist_b, color='blue')
ax7.set_title("Blue Histogram")
ax7.set_xlim([0, 256])

# 灰度图
ax8 = fig.add_subplot(3, 4, 9)
ax8.imshow(cv2.resize(img_gray, (int(w * 0.3), int(h * 0.3))), cmap='gray')
ax8.set_title("Grayscale Image")
ax8.axis('off')

# 灰度直方图
ax9 = fig.add_subplot(3, 4, 10)
ax9.fill_between(range(256), hist_gray.ravel(), alpha=0.5, color='gray')
ax9.plot(hist_gray, color='black', linewidth=0.5)
ax9.set_title("Grayscale Histogram")
ax9.set_xlim([0, 256])

# RGB直方图对比
ax10 = fig.add_subplot(3, 1, 3)
ax10.plot(hist_r, color='red', label='Red', alpha=0.7)
ax10.plot(hist_g, color='green', label='Green', alpha=0.7)
ax10.plot(hist_b, color='blue', label='Blue', alpha=0.7)
ax10.set_title("RGB Histograms Comparison")
ax10.set_xlabel("Pixel Value")
ax10.set_ylabel("Frequency")
ax10.set_xlim([0, 256])
ax10.legend()

plt.tight_layout()
plt.savefig(OUT_DIR + "exp1_histogram_channels.png", dpi=150, bbox_inches='tight')
plt.close()
print("RGB通道直方图已保存")

# ============================================================
# 3.2 直方图均衡化
# ============================================================
print("=== 3.2 直方图均衡化 ===")

# 灰度直方图均衡化
equalized_gray = cv2.equalizeHist(img_gray_s)
hist_equalized = cv2.calcHist([equalized_gray], [0], None, [256], [0, 256])

# 手动实现均衡化（验证原理）
def manual_equalize(img):
    hist, _ = np.histogram(img.ravel(), 256, [0, 256])
    cdf = hist.cumsum()
    cdf_norm = (cdf - cdf.min()) * 255 / (cdf.max() - cdf.min())
    return cdf_norm[img].astype(np.uint8)

manual_eq = manual_equalize(img_gray_s)

# CLAHE (自适应直方图均衡化)
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
clahe_img = clahe.apply(img_gray_s)

fig, axes = plt.subplots(3, 3, figsize=(15, 12))

# 原图
axes[0, 0].imshow(img_gray_s, cmap='gray')
axes[0, 0].set_title(f"Original Grayscale\nMean: {img_gray_s.mean():.1f}")
axes[0, 0].axis('off')

# OpenCV均衡化
axes[0, 1].imshow(equalized_gray, cmap='gray')
axes[0, 1].set_title(f"OpenCV equalizeHist\nMean: {equalized_gray.mean():.1f}")
axes[0, 1].axis('off')

# 手动均衡化
axes[0, 2].imshow(manual_eq, cmap='gray')
axes[0, 2].set_title(f"Manual Equalization\nMean: {manual_eq.mean():.1f}")
axes[0, 2].axis('off')

# CLAHE
axes[1, 0].imshow(clahe_img, cmap='gray')
axes[1, 0].set_title(f"CLAHE (8x8, clip=2.0)\nMean: {clahe_img.mean():.1f}")
axes[1, 0].axis('off')

# 原图直方图
axes[1, 1].fill_between(range(256), hist_gray.ravel()[:256], alpha=0.5)
axes[1, 1].plot(hist_gray.ravel()[:256])
axes[1, 1].set_title("Original Histogram")
axes[1, 1].set_xlim([0, 255])

# 均衡化后直方图
axes[1, 2].fill_between(range(256), hist_equalized.ravel()[:256], alpha=0.5, color='orange')
axes[1, 2].plot(hist_equalized.ravel()[:256], color='orange')
axes[1, 2].set_title("Equalized Histogram")
axes[1, 2].set_xlim([0, 255])

# 原图CDF
hist_orig, _ = np.histogram(img_gray_s.ravel(), 256, [0, 256])
cdf_orig = hist_orig.cumsum() / hist_orig.sum()
axes[2, 0].plot(cdf_orig, label='Original CDF')
axes[2, 0].set_title("Original CDF")
axes[2, 0].set_xlim([0, 255])
axes[2, 0].grid(True, alpha=0.3)

# 均衡化后CDF
hist_eq, _ = np.histogram(equalized_gray.ravel(), 256, [0, 256])
cdf_eq = hist_eq.cumsum() / hist_eq.sum()
axes[2, 1].plot(cdf_eq, color='orange', label='Equalized CDF')
axes[2, 1].plot([0, 255], [0, 1], 'k--', alpha=0.3)
axes[2, 1].set_title("Equalized CDF (near-linear)")
axes[2, 1].set_xlim([0, 255])
axes[2, 1].grid(True, alpha=0.3)

# 直方图对比
axes[2, 2].hist(img_gray_s.ravel(), 256, [0, 256], alpha=0.5, label='Original', color='blue')
axes[2, 2].hist(equalized_gray.ravel(), 256, [0, 256], alpha=0.5, label='Equalized', color='orange')
axes[2, 2].legend(fontsize=8)
axes[2, 2].set_title("Histogram Comparison")
axes[2, 2].set_xlabel("Intensity")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp2_histogram_equalization.png", dpi=150, bbox_inches='tight')
plt.close()
print("直方图均衡化已保存")

# ============================================================
# 3.3 直方图匹配（规定化）
# ============================================================
print("=== 3.3 直方图匹配 ===")

def histogram_matching(source, reference):
    """手动实现直方图匹配"""
    src_hist, _ = np.histogram(source.ravel(), 256, [0, 256])
    ref_hist, _ = np.histogram(reference.ravel(), 256, [0, 256])
    src_cdf = src_hist.cumsum() / src_hist.sum()
    ref_cdf = ref_hist.cumsum() / ref_hist.sum()
    mapping = np.zeros(256, dtype=np.uint8)
    j = 0
    for i in range(256):
        while j < 255 and ref_cdf[j] < src_cdf[i]:
            j += 1
        mapping[i] = j
    return mapping[source]

# 缩小参考图像以匹配显示
h_ref, w_ref = img_ref_gray.shape
scale_ref = min(img_gray_s.shape[0] / h_ref, img_gray_s.shape[1] / w_ref, 1.0)
img_ref_s = cv2.resize(img_ref_gray, (int(w_ref * scale_ref), int(h_ref * scale_ref)))

matched = histogram_matching(img_gray_s, img_ref_s)

hist_src = cv2.calcHist([img_gray_s], [0], None, [256], [0, 256])
hist_ref = cv2.calcHist([img_ref_s], [0], None, [256], [0, 256])
hist_matched = cv2.calcHist([matched], [0], None, [256], [0, 256])

fig, axes = plt.subplots(2, 3, figsize=(15, 10))

axes[0, 0].imshow(img_gray_s, cmap='gray')
axes[0, 0].set_title(f"Source Image\nMean: {img_gray_s.mean():.1f}")
axes[0, 0].axis('off')

axes[0, 1].imshow(img_ref_s, cmap='gray')
axes[0, 1].set_title(f"Reference Image\nMean: {img_ref_s.mean():.1f}")
axes[0, 1].axis('off')

axes[0, 2].imshow(matched, cmap='gray')
axes[0, 2].set_title(f"Matched Result\nMean: {matched.mean():.1f}")
axes[0, 2].axis('off')

axes[1, 0].fill_between(range(256), hist_src.ravel()[:256], alpha=0.5)
axes[1, 0].plot(hist_src.ravel()[:256])
axes[1, 0].set_title("Source Histogram")
axes[1, 0].set_xlim([0, 255])

axes[1, 1].fill_between(range(256), hist_ref.ravel()[:256], alpha=0.5, color='green')
axes[1, 1].plot(hist_ref.ravel()[:256], color='green')
axes[1, 1].set_title("Reference Histogram")
axes[1, 1].set_xlim([0, 255])

axes[1, 2].fill_between(range(256), hist_matched.ravel()[:256], alpha=0.5, color='orange')
axes[1, 2].plot(hist_matched.ravel()[:256], color='orange')
axes[1, 2].set_title("Matched Histogram")
axes[1, 2].set_xlim([0, 255])

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_histogram_matching.png", dpi=150, bbox_inches='tight')
plt.close()
print("直方图匹配已保存")

# ============================================================
# 3.4 直方图相似性度量
# ============================================================
print("=== 3.4 直方图相似性度量 ===")

def bhattacharyya_distance(h1, h2):
    h1_n = h1.ravel() / h1.sum()
    h2_n = h2.ravel() / h2.sum()
    bc = np.sum(np.sqrt(h1_n * h2_n))
    return np.sqrt(1 - bc)

def chi_square_distance(h1, h2):
    h1_h = h1.ravel()
    h2_h = h2.ravel()
    denom = h1_h + h2_h
    denom[denom == 0] = 1
    return np.sum((h1_h - h2_h) ** 2 / denom)

def correlation_coefficient(h1, h2):
    h1_h = h1.ravel()
    h2_h = h2.ravel()
    mean1, mean2 = h1_h.mean(), h2_h.mean()
    numer = np.sum((h1_h - mean1) * (h2_h - mean2))
    denom = np.sqrt(np.sum((h1_h - mean1) ** 2) * np.sum((h2_h - mean2) ** 2))
    return numer / denom if denom != 0 else 0

# 使用 cv2.compareHist 进行比较
methods = {
    "Correlation": cv2.HISTCMP_CORREL,
    "Chi-Square": cv2.HISTCMP_CHISQR,
    "Bhattacharyya": cv2.HISTCMP_BHATTACHARYYA,
    "Intersection": cv2.HISTCMP_INTERSECT
}

# 比较原图与均衡化后、原图与匹配后
comparisons = {
    "Source vs Equalized": (hist_gray, hist_equalized),
    "Source vs Matched": (hist_gray, hist_matched),
    "Equalized vs Matched": (hist_equalized, hist_matched),
    "Source vs Reference": (hist_gray, hist_ref),
}

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

for idx, (label, (h1, h2)) in enumerate(comparisons.items()):
    ax = axes[idx // 2, idx % 2]
    ax.plot(h1.ravel(), label=label.split(" vs ")[0], alpha=0.7)
    ax.plot(h2.ravel(), label=label.split(" vs ")[1], alpha=0.7)
    ax.set_title(label)
    ax.set_xlim([0, 256])
    ax.legend(fontsize=8)
    ax.set_xlabel("Pixel Value")
    ax.set_ylabel("Frequency")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_histogram_comparisons.png", dpi=150, bbox_inches='tight')
plt.close()

# 打印（生成表格图）
fig, ax = plt.subplots(figsize=(10, 5))
ax.axis('off')
data_rows = []
for label, (h1, h2) in comparisons.items():
    row = [label]
    for name, method in methods.items():
        val = cv2.compareHist(h1, h2, method)
        row.append(f"{val:.4f}")
    data_rows.append(row)

columns = ["Comparison", "Correlation", "Chi-Square", "Bhattacharyya", "Intersection"]
table = ax.table(cellText=data_rows, colLabels=columns, cellLoc='center', loc='center')
table.auto_set_font_size(False)
table.set_fontsize(9)
table.scale(1.2, 1.5)
ax.set_title("Histogram Similarity Metrics", fontsize=14, pad=20)

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_similarity_metrics.png", dpi=150, bbox_inches='tight')
plt.close()
print("相似性度量已保存")

# ============================================================
# 综合对比图
# ============================================================
fig, axes = plt.subplots(3, 4, figsize=(18, 14))

images = [
    (img_color_s, "Original Color", 'color'),
    (img_gray_s, "Grayscale", 'gray'),
    (equalized_gray, "Histogram Equalized", 'gray'),
    (clahe_img, "CLAHE", 'gray'),
    (manual_eq, "Manual Equalization", 'gray'),
    (matched, "Histogram Matched", 'gray'),
]

# CDF对比
for i, (img, title, cm) in enumerate(images):
    row, col = i // 4, i % 4
    if row >= 3:
        break
    axes[row, col].imshow(img, cmap=cm if cm != 'color' else None)
    if cm == 'color':
        axes[row, col].imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
    axes[row, col].set_title(title, fontsize=9)
    axes[row, col].axis('off')

# 直方图对比
axes[0, 3].plot(hist_gray.ravel(), label='Original', alpha=0.7)
axes[0, 3].plot(hist_equalized.ravel(), label='Equalized', alpha=0.7)
axes[0, 3].legend(fontsize=7)
axes[0, 3].set_title("Histograms: Orig vs Eq")
axes[0, 3].set_xlim([0, 255])

axes[1, 3].plot(hist_gray.ravel(), label='Original', alpha=0.7)
axes[1, 3].plot(hist_matched.ravel(), label='Matched', alpha=0.7)
axes[1, 3].plot(hist_ref.ravel(), label='Reference', alpha=0.7)
axes[1, 3].legend(fontsize=7)
axes[1, 3].set_title("Histograms: Match Result")
axes[1, 3].set_xlim([0, 255])

# CDF曲线
cdf_orig = hist_gray.cumsum() / hist_gray.sum()
cdf_eq = hist_equalized.cumsum() / hist_equalized.sum()
cdf_matched = hist_matched.cumsum() / hist_matched.sum()
axes[2, 2].plot(cdf_orig, label='Original')
axes[2, 2].plot(cdf_eq, label='Equalized')
axes[2, 2].legend(fontsize=7)
axes[2, 2].set_title("CDF Comparison")
axes[2, 2].grid(True, alpha=0.3)

axes[2, 3].plot(cdf_orig, label='Source')
axes[2, 3].plot(cdf_matched, label='Matched')
axes[2, 3].legend(fontsize=7)
axes[2, 3].set_title("CDF: Source vs Matched")
axes[2, 3].grid(True, alpha=0.3)

# 填充剩余空位
axes[2, 0].text(0.5, 0.5,
    f"Metrics Summary\n\n"
    f"Bhattacharyya (Src-Eq): {cv2.compareHist(hist_gray, hist_equalized, cv2.HISTCMP_BHATTACHARYYA):.4f}\n"
    f"Correlation (Src-Eq):  {cv2.compareHist(hist_gray, hist_equalized, cv2.HISTCMP_CORREL):.4f}\n"
    f"Chi-Square (Src-Eq):   {cv2.compareHist(hist_gray, hist_equalized, cv2.HISTCMP_CHISQR):.2f}",
    ha='center', va='center', fontsize=9, transform=axes[2, 0].transAxes)
axes[2, 0].axis('off')

axes[2, 1].text(0.5, 0.5,
    f"Histogram Statistics\n\n"
    f"Source Mean:     {img_gray_s.mean():.1f}\n"
    f"Source Std:       {img_gray_s.std():.1f}\n"
    f"Equalized Mean:  {equalized_gray.mean():.1f}\n"
    f"Equalized Std:    {equalized_gray.std():.1f}\n"
    f"Matched Mean:    {matched.mean():.1f}\n"
    f"Matched Std:      {matched.std():.1f}",
    ha='center', va='center', fontsize=9, transform=axes[2, 1].transAxes)
axes[2, 1].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp5_comprehensive.png", dpi=150, bbox_inches='tight')
plt.close()
print("综合对比图已保存")

print("\n=== 实验三全部完成 ===")
