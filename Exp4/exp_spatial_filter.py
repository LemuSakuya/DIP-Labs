"""
实验四 图像空间域滤波处理
包括：图像加噪（高斯/椒盐）、平滑滤波（均值/高斯/中值）、锐化滤波（Laplacian/Sobel）
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp4/HNNU.jpg"
LOWLIGHT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp4/LowLight.jpg"
MEDICAL_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp4/medical_image.JPG"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp4/results/"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

img_color = cv2.imread(IMG_PATH)
img_gray = cv2.imread(IMG_PATH, 0)
assert img_color is not None, "主图像加载失败！"

h, w = img_gray.shape
scale = 600 / max(h, w)
img_gray_s = cv2.resize(img_gray, (int(w * scale), int(h * scale)))

# ============================================================
# 4.1 图像加噪处理
# ============================================================
print("=== 4.1 图像加噪 ===")

def add_gaussian_noise(image, mean=0, sigma=25):
    noise = np.random.normal(mean, sigma, image.shape).astype(np.float32)
    noisy = image.astype(np.float32) + noise
    return np.clip(noisy, 0, 255).astype(np.uint8)

def add_salt_pepper_noise(image, salt_prob=0.02, pepper_prob=0.02):
    noisy = image.copy()
    salt_mask = np.random.random(image.shape) < salt_prob
    pepper_mask = np.random.random(image.shape) < pepper_prob
    noisy[salt_mask] = 255
    noisy[pepper_mask] = 0
    return noisy

def add_speckle_noise(image):
    noise = np.random.randn(*image.shape).astype(np.float32)
    noisy = image.astype(np.float32) + image.astype(np.float32) * noise * 0.1
    return np.clip(noisy, 0, 255).astype(np.uint8)

# 生成各种噪声图像
noisy_gaussian = add_gaussian_noise(img_gray_s, sigma=25)
noisy_gaussian_light = add_gaussian_noise(img_gray_s, sigma=10)
noisy_gaussian_heavy = add_gaussian_noise(img_gray_s, sigma=50)
noisy_sp = add_salt_pepper_noise(img_gray_s, 0.02, 0.02)
noisy_sp_heavy = add_salt_pepper_noise(img_gray_s, 0.05, 0.05)
noisy_speckle = add_speckle_noise(img_gray_s)

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

axes[0, 0].imshow(img_gray_s, cmap='gray')
axes[0, 0].set_title(f"Original\nPSNR: -")
axes[0, 0].axis('off')

axes[0, 1].imshow(noisy_gaussian_light, cmap='gray')
axes[0, 1].set_title(f"Gaussian σ=10\nPSNR: {cv2.PSNR(img_gray_s, noisy_gaussian_light):.2f}dB")
axes[0, 1].axis('off')

axes[0, 2].imshow(noisy_gaussian, cmap='gray')
axes[0, 2].set_title(f"Gaussian σ=25\nPSNR: {cv2.PSNR(img_gray_s, noisy_gaussian):.2f}dB")
axes[0, 2].axis('off')

axes[0, 3].imshow(noisy_gaussian_heavy, cmap='gray')
axes[0, 3].set_title(f"Gaussian σ=50\nPSNR: {cv2.PSNR(img_gray_s, noisy_gaussian_heavy):.2f}dB")
axes[0, 3].axis('off')

axes[1, 0].imshow(noisy_sp, cmap='gray')
axes[1, 0].set_title(f"Salt&Pepper p=0.02\nPSNR: {cv2.PSNR(img_gray_s, noisy_sp):.2f}dB")
axes[1, 0].axis('off')

axes[1, 1].imshow(noisy_sp_heavy, cmap='gray')
axes[1, 1].set_title(f"Salt&Pepper p=0.05\nPSNR: {cv2.PSNR(img_gray_s, noisy_sp_heavy):.2f}dB")
axes[1, 1].axis('off')

axes[1, 2].imshow(noisy_speckle, cmap='gray')
axes[1, 2].set_title(f"Speckle Noise\nPSNR: {cv2.PSNR(img_gray_s, noisy_speckle):.2f}dB")
axes[1, 2].axis('off')

# 噪声直方图对比
axes[1, 3].hist(img_gray_s.ravel(), 256, [0, 256], alpha=0.5, label='Original', color='blue')
axes[1, 3].hist(noisy_gaussian.ravel(), 256, [0, 256], alpha=0.5, label='Gaussian σ=25', color='red')
axes[1, 3].hist(noisy_sp.ravel(), 256, [0, 256], alpha=0.5, label='S&P p=0.02', color='green')
axes[1, 3].legend(fontsize=7)
axes[1, 3].set_title("Noise Histogram Comparison")
axes[1, 3].set_xlim([0, 255])

plt.tight_layout()
plt.savefig(OUT_DIR + "exp1_noise_generation.png", dpi=150, bbox_inches='tight')
plt.close()
print("噪声生成已保存")

# ============================================================
# 4.2 平滑滤波 - 均值/高斯/中值 滤波
# ============================================================
print("=== 4.2 平滑滤波 ===")

# 均值滤波
def mean_filter(img, ksize):
    return cv2.blur(img, (ksize, ksize))

# 高斯滤波
def gaussian_filter(img, ksize, sigma):
    return cv2.GaussianBlur(img, (ksize, ksize), sigma)

# 中值滤波
def median_filter(img, ksize):
    return cv2.medianBlur(img, ksize)

kernel_sizes = [3, 5, 7]

# 对高斯噪声图像的滤波
fig, axes = plt.subplots(3, 4, figsize=(18, 13))

for i, k in enumerate(kernel_sizes):
    axes[i, 0].imshow(mean_filter(noisy_gaussian, k), cmap='gray')
    axes[i, 0].set_title(f"Mean {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, mean_filter(noisy_gaussian, k)):.2f}dB")
    axes[i, 0].axis('off')

    axes[i, 1].imshow(gaussian_filter(noisy_gaussian, k, 1), cmap='gray')
    axes[i, 1].set_title(f"Gaussian {k}x{k} σ=1\nPSNR: {cv2.PSNR(img_gray_s, gaussian_filter(noisy_gaussian, k, 1)):.2f}dB")
    axes[i, 1].axis('off')

    axes[i, 2].imshow(median_filter(noisy_gaussian, k), cmap='gray')
    axes[i, 2].set_title(f"Median {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, median_filter(noisy_gaussian, k)):.2f}dB")
    axes[i, 2].axis('off')

    axes[i, 3].plot(mean_filter(noisy_gaussian, k).ravel()[:1000], alpha=0.5, label=f'Mean{k}')
    axes[i, 3].plot(gaussian_filter(noisy_gaussian, k, 1).ravel()[:1000], alpha=0.5, label=f'Gauss{k}')
    axes[i, 3].plot(median_filter(noisy_gaussian, k).ravel()[:1000], alpha=0.5, label=f'Med{k}')
    axes[i, 3].plot(img_gray_s.ravel()[:1000], 'k-', alpha=0.3, label='Orig')
    axes[i, 3].legend(fontsize=6)
    axes[i, 3].set_title(f"Pixel Profile (k={k})")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp2_smoothing_gaussian.png", dpi=150, bbox_inches='tight')
plt.close()
print("高斯噪声滤波已保存")

# 对椒盐噪声图像的滤波
fig, axes = plt.subplots(3, 4, figsize=(18, 13))

for i, k in enumerate(kernel_sizes):
    axes[i, 0].imshow(mean_filter(noisy_sp, k), cmap='gray')
    axes[i, 0].set_title(f"Mean {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, mean_filter(noisy_sp, k)):.2f}dB")
    axes[i, 0].axis('off')

    axes[i, 1].imshow(gaussian_filter(noisy_sp, k, 1), cmap='gray')
    axes[i, 1].set_title(f"Gaussian {k}x{k} σ=1\nPSNR: {cv2.PSNR(img_gray_s, gaussian_filter(noisy_sp, k, 1)):.2f}dB")
    axes[i, 1].axis('off')

    axes[i, 2].imshow(median_filter(noisy_sp, k), cmap='gray')
    axes[i, 2].set_title(f"Median {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, median_filter(noisy_sp, k)):.2f}dB")
    axes[i, 2].axis('off')

    axes[i, 3].plot(mean_filter(noisy_sp, k).ravel()[:1000], alpha=0.5, label=f'Mean{k}')
    axes[i, 3].plot(gaussian_filter(noisy_sp, k, 1).ravel()[:1000], alpha=0.5, label=f'Gauss{k}')
    axes[i, 3].plot(median_filter(noisy_sp, k).ravel()[:1000], alpha=0.5, label=f'Med{k}')
    axes[i, 3].plot(img_gray_s.ravel()[:1000], 'k-', alpha=0.3, label='Orig')
    axes[i, 3].legend(fontsize=6)
    axes[i, 3].set_title(f"Pixel Profile (k={k})")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_smoothing_sp.png", dpi=150, bbox_inches='tight')
plt.close()
print("椒盐噪声滤波已保存")

# ============================================================
# 4.3 不同滤波方法效果对比（同一尺度）
# ============================================================
print("=== 4.3 滤波方法对比 ===")

# 综合对比：原图+两种噪声+三种滤波（5x5）
k = 5
fig, axes = plt.subplots(2, 4, figsize=(18, 9))

# 第一行：高斯噪声
axes[0, 0].imshow(noisy_gaussian, cmap='gray')
axes[0, 0].set_title(f"Gaussian Noise σ=25\nPSNR: {cv2.PSNR(img_gray_s, noisy_gaussian):.2f}dB")
axes[0, 0].axis('off')

axes[0, 1].imshow(mean_filter(noisy_gaussian, k), cmap='gray')
axes[0, 1].set_title(f"Mean {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, mean_filter(noisy_gaussian, k)):.2f}dB")
axes[0, 1].axis('off')

axes[0, 2].imshow(gaussian_filter(noisy_gaussian, k, 1.5), cmap='gray')
axes[0, 2].set_title(f"Gaussian {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, gaussian_filter(noisy_gaussian, k, 1.5)):.2f}dB")
axes[0, 2].axis('off')

axes[0, 3].imshow(median_filter(noisy_gaussian, k), cmap='gray')
axes[0, 3].set_title(f"Median {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, median_filter(noisy_gaussian, k)):.2f}dB")
axes[0, 3].axis('off')

# 第二行：椒盐噪声
axes[1, 0].imshow(noisy_sp, cmap='gray')
axes[1, 0].set_title(f"S&P Noise p=0.02\nPSNR: {cv2.PSNR(img_gray_s, noisy_sp):.2f}dB")
axes[1, 0].axis('off')

axes[1, 1].imshow(mean_filter(noisy_sp, k), cmap='gray')
axes[1, 1].set_title(f"Mean {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, mean_filter(noisy_sp, k)):.2f}dB")
axes[1, 1].axis('off')

axes[1, 2].imshow(gaussian_filter(noisy_sp, k, 1.5), cmap='gray')
axes[1, 2].set_title(f"Gaussian {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, gaussian_filter(noisy_sp, k, 1.5)):.2f}dB")
axes[1, 2].axis('off')

axes[1, 3].imshow(median_filter(noisy_sp, k), cmap='gray')
axes[1, 3].set_title(f"Median {k}x{k}\nPSNR: {cv2.PSNR(img_gray_s, median_filter(noisy_sp, k)):.2f}dB")
axes[1, 3].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_filter_comparison.png", dpi=150, bbox_inches='tight')
plt.close()

# ============================================================
# 4.4 锐化滤波 - Laplacian, Sobel, 增强
# ============================================================
print("=== 4.4 锐化滤波 ===")

# Laplacian
laplacian = cv2.Laplacian(img_gray_s, cv2.CV_64F, ksize=3)
laplacian_abs = cv2.convertScaleAbs(laplacian)

# 不同Laplacian核
laplacian_kernels = {
    "4-Neighbor": np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float32),
    "8-Neighbor": np.array([[1, 1, 1], [1, -8, 1], [1, 1, 1]], dtype=np.float32),
    "Enhanced Center": np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32),
}

lap_results = {}
for name, kernel in laplacian_kernels.items():
    filtered = cv2.filter2D(img_gray_s, cv2.CV_64F, kernel)
    lap_results[name] = cv2.convertScaleAbs(filtered)

# Sobel
sobel_x = cv2.Sobel(img_gray_s, cv2.CV_64F, 1, 0, ksize=3)
sobel_y = cv2.Sobel(img_gray_s, cv2.CV_64F, 0, 1, ksize=3)
sobel_abs_x = cv2.convertScaleAbs(sobel_x)
sobel_abs_y = cv2.convertScaleAbs(sobel_y)
sobel_combined = cv2.addWeighted(sobel_abs_x, 0.5, sobel_abs_y, 0.5, 0)

# Scharr 算子（更精确的梯度）
scharr_x = cv2.Scharr(img_gray_s, cv2.CV_64F, 1, 0)
scharr_y = cv2.Scharr(img_gray_s, cv2.CV_64F, 0, 1)
scharr_combined = cv2.addWeighted(cv2.convertScaleAbs(scharr_x), 0.5,
                                   cv2.convertScaleAbs(scharr_y), 0.5, 0)

# Canny 边缘检测
canny_low = cv2.Canny(img_gray_s, 50, 150)
canny_high = cv2.Canny(img_gray_s, 100, 250)

fig, axes = plt.subplots(3, 4, figsize=(18, 14))

axes[0, 0].imshow(img_gray_s, cmap='gray')
axes[0, 0].set_title("Original Grayscale")
axes[0, 0].axis('off')

axes[0, 1].imshow(laplacian_abs, cmap='gray')
axes[0, 1].set_title("Laplacian (cv2.Laplacian)")
axes[0, 1].axis('off')

for i, (name, result) in enumerate(lap_results.items()):
    row, col = (i + 2) // 4, (i + 2) % 4
    if row < 3:
        axes[row, col].imshow(result, cmap='gray')
        axes[row, col].set_title(f"Laplacian {name}")
        axes[row, col].axis('off')

axes[1, 0].imshow(sobel_abs_x, cmap='gray')
axes[1, 0].set_title("Sobel X")
axes[1, 0].axis('off')

axes[1, 1].imshow(sobel_abs_y, cmap='gray')
axes[1, 1].set_title("Sobel Y")
axes[1, 1].axis('off')

axes[1, 2].imshow(sobel_combined, cmap='gray')
axes[1, 2].set_title("Sobel Combined")
axes[1, 2].axis('off')

axes[1, 3].imshow(scharr_combined, cmap='gray')
axes[1, 3].set_title("Scharr Combined")
axes[1, 3].axis('off')

axes[2, 0].imshow(canny_low, cmap='gray')
axes[2, 0].set_title("Canny (50, 150)")
axes[2, 0].axis('off')

axes[2, 1].imshow(canny_high, cmap='gray')
axes[2, 1].set_title("Canny (100, 250)")
axes[2, 1].axis('off')

# 图像锐化增强：原图 + Laplacian
sharpened = cv2.addWeighted(img_gray_s, 1.5, laplacian_abs, -0.5, 0)
axes[2, 2].imshow(sharpened, cmap='gray')
axes[2, 2].set_title("Sharpened (Orig + Laplacian)")
axes[2, 2].axis('off')

# 边缘检测方法对比
axes[2, 3].plot(img_gray_s[img_gray_s.shape[0]//2, :], 'k-', alpha=0.5, label='Original')
axes[2, 3].plot(sobel_combined[sobel_combined.shape[0]//2, :], 'r-', alpha=0.5, label='Sobel')
axes[2, 3].plot(laplacian_abs[laplacian_abs.shape[0]//2, :], 'b-', alpha=0.5, label='Laplacian')
axes[2, 3].legend(fontsize=7)
axes[2, 3].set_title("Edge Profile Comparison")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp5_sharpening.png", dpi=150, bbox_inches='tight')
plt.close()
print("锐化滤波已保存")

# ============================================================
# 4.5 附加：对医学图像进行滤波处理
# ============================================================
print("=== 4.5 医学图像处理 ===")

img_medical_color = cv2.imread(MEDICAL_PATH)
if img_medical_color is not None:
    img_med_gray = cv2.cvtColor(img_medical_color, cv2.COLOR_BGR2GRAY)
    h_m, w_m = img_med_gray.shape
    scale_m = 400 / max(h_m, w_m)
    img_med_s = cv2.resize(img_med_gray, (int(w_m * scale_m), int(h_m * scale_m)))

    # 加噪声
    med_noisy_g = add_gaussian_noise(img_med_s, sigma=15)
    med_noisy_sp = add_salt_pepper_noise(img_med_s, 0.01, 0.01)

    # 滤波
    med_filtered_g = median_filter(med_noisy_g, 5)
    med_filtered_sp = median_filter(med_noisy_sp, 5)
    med_gauss = gaussian_filter(med_noisy_g, 5, 1.2)

    fig, axes = plt.subplots(2, 3, figsize=(14, 9))
    axes[0, 0].imshow(img_med_s, cmap='gray')
    axes[0, 0].set_title("Medical Original")
    axes[0, 0].axis('off')

    axes[0, 1].imshow(med_noisy_g, cmap='gray')
    axes[0, 1].set_title(f"Gaussian Noise σ=15\nPSNR: {cv2.PSNR(img_med_s, med_noisy_g):.2f}dB")
    axes[0, 1].axis('off')

    axes[0, 2].imshow(med_noisy_sp, cmap='gray')
    axes[0, 2].set_title(f"S&P Noise p=0.01\nPSNR: {cv2.PSNR(img_med_s, med_noisy_sp):.2f}dB")
    axes[0, 2].axis('off')

    axes[1, 0].imshow(med_gauss, cmap='gray')
    axes[1, 0].set_title(f"Gaussian 5x5\nPSNR: {cv2.PSNR(img_med_s, med_gauss):.2f}dB")
    axes[1, 0].axis('off')

    axes[1, 1].imshow(med_filtered_g, cmap='gray')
    axes[1, 1].set_title(f"Median 5x5 (GaussNoise)\nPSNR: {cv2.PSNR(img_med_s, med_filtered_g):.2f}dB")
    axes[1, 1].axis('off')

    axes[1, 2].imshow(med_filtered_sp, cmap='gray')
    axes[1, 2].set_title(f"Median 5x5 (S&P)\nPSNR: {cv2.PSNR(img_med_s, med_filtered_sp):.2f}dB")
    axes[1, 2].axis('off')

    plt.tight_layout()
    plt.savefig(OUT_DIR + "exp6_medical_filter.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("医学图像滤波已保存")

# ============================================================
# 综合对比图
# ============================================================
fig, axes = plt.subplots(2, 5, figsize=(20, 8))

filters_g = [
    (noisy_gaussian, "Noisy Gaussian σ=25"),
    (mean_filter(noisy_gaussian, 5), "Mean 5x5"),
    (gaussian_filter(noisy_gaussian, 5, 1.5), "Gaussian 5x5"),
    (median_filter(noisy_gaussian, 5), "Median 5x5"),
    (img_gray_s, "Original (Reference)"),
]

filters_sp = [
    (noisy_sp, "Noisy S&P p=0.02"),
    (mean_filter(noisy_sp, 5), "Mean 5x5"),
    (gaussian_filter(noisy_sp, 5, 1.5), "Gaussian 5x5"),
    (median_filter(noisy_sp, 5), "Median 5x5"),
    (img_gray_s, "Original (Reference)"),
]

for i, (img, title) in enumerate(filters_g):
    axes[0, i].imshow(img, cmap='gray')
    axes[0, i].set_title(title, fontsize=9)
    axes[0, i].axis('off')

for i, (img, title) in enumerate(filters_sp):
    axes[1, i].imshow(img, cmap='gray')
    axes[1, i].set_title(title, fontsize=9)
    axes[1, i].axis('off')

plt.suptitle("Smoothing Filter Comparison (Top: Gaussian Noise, Bottom: Salt&Pepper)", fontsize=12)
plt.tight_layout()
plt.savefig(OUT_DIR + "exp7_comprehensive.png", dpi=150, bbox_inches='tight')
plt.close()
print("综合对比图已保存")

print("\n=== 实验四全部完成 ===")
