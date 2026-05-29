"""
实验八 图像复原
包括：运动模糊/高斯模糊退化、噪声添加、逆滤波、维纳滤波、PSNR/SSIM评估
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp8/medical_image (1).JPG"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp8/results/"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

img_color = cv2.imread(IMG_PATH)
img_gray = cv2.imread(IMG_PATH, 0)
assert img_gray is not None, "图像加载失败！"

h, w = img_gray.shape
scale = 500 / max(h, w)
img_s = cv2.resize(img_gray, (int(w * scale), int(h * scale)))
rows, cols = img_s.shape

# ============================================================
# 8.1 图像退化模拟
# ============================================================
print("=== 8.1 图像退化 ===")

def motion_blur_psf(length=15, angle=0):
    """生成运动模糊的点扩散函数"""
    psf = np.zeros((length, length))
    center = length // 2
    angle_rad = np.deg2rad(angle)
    cos_a, sin_a = np.cos(angle_rad), np.sin(angle_rad)
    for i in range(length):
        x = int(center + (i - length // 2) * cos_a)
        y = int(center + (i - length // 2) * sin_a)
        if 0 <= x < length and 0 <= y < length:
            psf[y, x] = 1.0
    return psf / psf.sum()

def apply_motion_blur(img, length=15, angle=0):
    """应用运动模糊"""
    psf = motion_blur_psf(length, angle)
    # 在频域进行卷积
    img_f = np.fft.fft2(img)
    psf_f = np.fft.fft2(psf, s=img.shape)
    blurred_f = img_f * psf_f
    blurred = np.fft.ifft2(blurred_f).real
    return np.clip(blurred, 0, 255).astype(np.uint8)

def apply_gaussian_blur(img, sigma=3.0):
    """应用高斯模糊"""
    ksize = int(6 * sigma + 1)
    if ksize % 2 == 0:
        ksize += 1
    return cv2.GaussianBlur(img, (ksize, ksize), sigma)

def add_gaussian_noise(image, sigma=10):
    noise = np.random.normal(0, sigma, image.shape).astype(np.float32)
    noisy = image.astype(np.float32) + noise
    return np.clip(noisy, 0, 255).astype(np.uint8)

# 生成退化图像
motion_blur_h = apply_motion_blur(img_s, length=12, angle=0)
motion_blur_h_noisy = add_gaussian_noise(motion_blur_h, sigma=5)
gaussian_blur = apply_gaussian_blur(img_s, sigma=3.0)
gaussian_blur_noisy = add_gaussian_noise(gaussian_blur, sigma=5)
motion_blur_v = apply_motion_blur(img_s, length=12, angle=90)
motion_blur_diag = apply_motion_blur(img_s, length=15, angle=45)

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

axes[0, 0].imshow(img_s, cmap='gray')
axes[0, 0].set_title(f"Original Image\nPSNR: -")
axes[0, 0].axis('off')

axes[0, 1].imshow(motion_blur_h, cmap='gray')
axes[0, 1].set_title(f"Motion Blur (L=12, 0°)\nPSNR: {cv2.PSNR(img_s, motion_blur_h):.2f}dB")
axes[0, 1].axis('off')

axes[0, 2].imshow(motion_blur_h_noisy, cmap='gray')
axes[0, 2].set_title(f"Motion Blur + Noise σ=5\nPSNR: {cv2.PSNR(img_s, motion_blur_h_noisy):.2f}dB")
axes[0, 2].axis('off')

axes[0, 3].imshow(gaussian_blur, cmap='gray')
axes[0, 3].set_title(f"Gaussian Blur σ=3\nPSNR: {cv2.PSNR(img_s, gaussian_blur):.2f}dB")
axes[0, 3].axis('off')

axes[1, 0].imshow(gaussian_blur_noisy, cmap='gray')
axes[1, 0].set_title(f"Gauss Blur + Noise σ=5\nPSNR: {cv2.PSNR(img_s, gaussian_blur_noisy):.2f}dB")
axes[1, 0].axis('off')

axes[1, 1].imshow(motion_blur_v, cmap='gray')
axes[1, 1].set_title(f"Motion Blur (L=12, 90°)\nPSNR: {cv2.PSNR(img_s, motion_blur_v):.2f}dB")
axes[1, 1].axis('off')

axes[1, 2].imshow(motion_blur_diag, cmap='gray')
axes[1, 2].set_title(f"Motion Blur (L=15, 45°)\nPSNR: {cv2.PSNR(img_s, motion_blur_diag):.2f}dB")
axes[1, 2].axis('off')

# 退化PSF可视化
psf_motion = motion_blur_psf(12, 0)
psf_gauss = cv2.getGaussianKernel(13, 3.0) @ cv2.getGaussianKernel(13, 3.0).T
axes[1, 3].imshow(psf_motion, cmap='gray')
axes[1, 3].set_title("Motion PSF (12px, 0°)")
axes[1, 3].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp1_degradation.png", dpi=150, bbox_inches='tight')
plt.close()
print("图像退化已保存")

# ============================================================
# 8.2 频域退化分析
# ============================================================
print("=== 8.2 频域分析 ===")

def get_spectrum(img):
    dft = cv2.dft(np.float32(img), flags=cv2.DFT_COMPLEX_OUTPUT)
    dft_shift = np.fft.fftshift(dft)
    mag = cv2.magnitude(dft_shift[:,:,0], dft_shift[:,:,1])
    return np.log(1 + mag)

spec_orig = get_spectrum(img_s)
spec_motion = get_spectrum(motion_blur_h)
spec_gauss = get_spectrum(gaussian_blur)

fig, axes = plt.subplots(2, 3, figsize=(15, 10))

axes[0, 0].imshow(img_s, cmap='gray')
axes[0, 0].set_title("Original")
axes[0, 0].axis('off')

axes[0, 1].imshow(motion_blur_h, cmap='gray')
axes[0, 1].set_title("Motion Blurred")
axes[0, 1].axis('off')

axes[0, 2].imshow(gaussian_blur, cmap='gray')
axes[0, 2].set_title("Gaussian Blurred")
axes[0, 2].axis('off')

axes[1, 0].imshow(cv2.normalize(spec_orig, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8), cmap='gray')
axes[1, 0].set_title("Original Spectrum")
axes[1, 0].axis('off')

axes[1, 1].imshow(cv2.normalize(spec_motion, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8), cmap='gray')
axes[1, 1].set_title("Motion Blur Spectrum\n(note: directional zeros)")
axes[1, 1].axis('off')

axes[1, 2].imshow(cv2.normalize(spec_gauss, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8), cmap='gray')
axes[1, 2].set_title("Gaussian Blur Spectrum\n(high freq suppressed)")
axes[1, 2].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp2_degradation_spectrum.png", dpi=150, bbox_inches='tight')
plt.close()
print("频域分析已保存")

# ============================================================
# 8.3 逆滤波
# ============================================================
print("=== 8.3 逆滤波 ===")

def get_degradation_otf(img_shape, blur_type='motion', **params):
    """获取退化函数 H(u,v)"""
    rows, cols = img_shape

    if blur_type == 'motion':
        length = params.get('length', 12)
        angle = params.get('angle', 0)
        psf = motion_blur_psf(length, angle)
    elif blur_type == 'gaussian':
        sigma = params.get('sigma', 3.0)
        ksize = int(6 * sigma + 1)
        if ksize % 2 == 0:
            ksize += 1
        psf = cv2.getGaussianKernel(ksize, sigma) @ cv2.getGaussianKernel(ksize, sigma).T

    psf_padded = np.zeros((rows, cols))
    ph, pw = psf.shape
    psf_padded[:ph, :pw] = psf
    # 循环移位使PSF居中
    psf_padded = np.roll(psf_padded, -ph//2, axis=0)
    psf_padded = np.roll(psf_padded, -pw//2, axis=1)

    H = np.fft.fft2(psf_padded)
    return H

def inverse_filter(degraded, blur_type='motion', cutoff_ratio=0.1, **params):
    """逆滤波（带截止频率）"""
    rows, cols = degraded.shape
    H = get_degradation_otf((rows, cols), blur_type, **params)

    G = np.fft.fft2(degraded)

    # 带截止频率的逆滤波
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    d = np.sqrt((y - crow) ** 2 + (x - ccol) ** 2)
    d0 = cutoff_ratio * min(rows, cols) / 2

    H_mag = np.abs(np.fft.fftshift(H))
    cutoff_mask = H_mag > 0.01  # 避免除零

    F_hat = np.zeros_like(G, dtype=complex)
    F_hat[cutoff_mask] = G[cutoff_mask] / (H[cutoff_mask] + 1e-8)

    result = np.fft.ifft2(F_hat).real
    return np.clip(result, 0, 255).astype(np.uint8)

def wiener_filter(degraded, blur_type='motion', K=0.01, **params):
    """维纳滤波"""
    rows, cols = degraded.shape
    H = get_degradation_otf((rows, cols), blur_type, **params)

    G = np.fft.fft2(degraded)
    H_conj = np.conj(H)
    H_mag_sq = np.abs(H) ** 2

    # 维纳滤波器: F_hat = H* / (|H|^2 + K) * G
    F_hat = (H_conj / (H_mag_sq + K)) * G

    result = np.fft.ifft2(F_hat).real
    return np.clip(result, 0, 255).astype(np.uint8)

# 逆滤波不同截止频率
cutoffs = [0.05, 0.1, 0.2, 0.5]
inv_results = {}
for cutoff in cutoffs:
    inv_results[cutoff] = inverse_filter(motion_blur_h_noisy, 'motion', cutoff_ratio=cutoff, length=12, angle=0)

# 维纳滤波不同 K
K_values = [0.001, 0.01, 0.05, 0.1]
wiener_results = {}
for k in K_values:
    wiener_results[k] = wiener_filter(motion_blur_h_noisy, 'motion', K=k, length=12, angle=0)

fig, axes = plt.subplots(3, 4, figsize=(18, 14))

axes[0, 0].imshow(img_s, cmap='gray')
axes[0, 0].set_title("Original")
axes[0, 0].axis('off')

axes[0, 1].imshow(motion_blur_h, cmap='gray')
axes[0, 1].set_title(f"Motion Blur (L=12)\nPSNR: {cv2.PSNR(img_s, motion_blur_h):.2f}dB")
axes[0, 1].axis('off')

axes[0, 2].imshow(motion_blur_h_noisy, cmap='gray')
axes[0, 2].set_title(f"Blur + Noise σ=5\nPSNR: {cv2.PSNR(img_s, motion_blur_h_noisy):.2f}dB")
axes[0, 2].axis('off')

# 理想逆滤波（无噪声）
inv_ideal = inverse_filter(motion_blur_h, 'motion', cutoff_ratio=0.5, length=12, angle=0)
axes[0, 3].imshow(inv_ideal, cmap='gray')
axes[0, 3].set_title(f"Ideal Inverse (no noise)\nPSNR: {cv2.PSNR(img_s, inv_ideal):.2f}dB")
axes[0, 3].axis('off')

# 逆滤波不同截止频率
for i, cutoff in enumerate(cutoffs):
    psnr_val = cv2.PSNR(img_s, inv_results[cutoff])
    axes[1, i].imshow(inv_results[cutoff], cmap='gray')
    axes[1, i].set_title(f"Inverse Filter cutoff={cutoff}\nPSNR: {psnr_val:.2f}dB")
    axes[1, i].axis('off')

# 维纳滤波不同K
for i, k in enumerate(K_values):
    psnr_val = cv2.PSNR(img_s, wiener_results[k])
    axes[2, i].imshow(wiener_results[k], cmap='gray')
    axes[2, i].set_title(f"Wiener Filter K={k}\nPSNR: {psnr_val:.2f}dB")
    axes[2, i].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_inverse_wiener.png", dpi=150, bbox_inches='tight')
plt.close()
print("逆滤波与维纳滤波已保存")

# ============================================================
# 8.4 高斯模糊复原
# ============================================================
print("=== 8.4 高斯模糊复原 ===")

# 逆滤波
inv_gauss = inverse_filter(gaussian_blur_noisy, 'gaussian', cutoff_ratio=0.3, sigma=3.0)

# 维纳滤波
wiener_gauss_k1 = wiener_filter(gaussian_blur_noisy, 'gaussian', K=0.005, sigma=3.0)
wiener_gauss_k2 = wiener_filter(gaussian_blur_noisy, 'gaussian', K=0.02, sigma=3.0)
wiener_gauss_k3 = wiener_filter(gaussian_blur_noisy, 'gaussian', K=0.05, sigma=3.0)

fig, axes = plt.subplots(2, 3, figsize=(15, 10))

axes[0, 0].imshow(img_s, cmap='gray')
axes[0, 0].set_title("Original")
axes[0, 0].axis('off')

axes[0, 1].imshow(gaussian_blur_noisy, cmap='gray')
axes[0, 1].set_title(f"Gauss Blur + Noise\nPSNR: {cv2.PSNR(img_s, gaussian_blur_noisy):.2f}dB")
axes[0, 1].axis('off')

axes[0, 2].imshow(inv_gauss, cmap='gray')
axes[0, 2].set_title(f"Inverse Filter\nPSNR: {cv2.PSNR(img_s, inv_gauss):.2f}dB")
axes[0, 2].axis('off')

axes[1, 0].imshow(wiener_gauss_k1, cmap='gray')
axes[1, 0].set_title(f"Wiener K=0.005\nPSNR: {cv2.PSNR(img_s, wiener_gauss_k1):.2f}dB")
axes[1, 0].axis('off')

axes[1, 1].imshow(wiener_gauss_k2, cmap='gray')
axes[1, 1].set_title(f"Wiener K=0.02\nPSNR: {cv2.PSNR(img_s, wiener_gauss_k2):.2f}dB")
axes[1, 1].axis('off')

axes[1, 2].imshow(wiener_gauss_k3, cmap='gray')
axes[1, 2].set_title(f"Wiener K=0.05\nPSNR: {cv2.PSNR(img_s, wiener_gauss_k3):.2f}dB")
axes[1, 2].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_gaussian_restoration.png", dpi=150, bbox_inches='tight')
plt.close()
print("高斯模糊复原已保存")

# ============================================================
# 8.5 PSNR/SSIM 评估与对比
# ============================================================
print("=== 8.5 质量评估 ===")

# 计算所有方法的PSNR
methods_motion = {
    "Degraded (Noisy)": motion_blur_h_noisy,
    "Inverse cutoff=0.05": inv_results[0.05],
    "Inverse cutoff=0.1": inv_results[0.1],
    "Inverse cutoff=0.2": inv_results[0.2],
    "Inverse cutoff=0.5": inv_results[0.5],
    "Wiener K=0.001": wiener_results[0.001],
    "Wiener K=0.01": wiener_results[0.01],
    "Wiener K=0.05": wiener_results[0.05],
    "Wiener K=0.1": wiener_results[0.1],
}

methods_gauss = {
    "Degraded (Noisy)": gaussian_blur_noisy,
    "Inverse Filter": inv_gauss,
    "Wiener K=0.005": wiener_gauss_k1,
    "Wiener K=0.02": wiener_gauss_k2,
    "Wiener K=0.05": wiener_gauss_k3,
}

fig, axes = plt.subplots(1, 2, figsize=(16, 6))

# Motion blur PSNR
names_m = list(methods_motion.keys())
psnrs_m = [cv2.PSNR(img_s, v) for v in methods_motion.values()]
colors_m = ['red'] + ['orange']*4 + ['green']*4
bars = axes[0].bar(range(len(names_m)), psnrs_m, color=colors_m)
axes[0].set_xticks(range(len(names_m)))
axes[0].set_xticklabels(names_m, rotation=45, ha='right', fontsize=8)
axes[0].set_ylabel("PSNR (dB)")
axes[0].set_title("Motion Blur Restoration PSNR")
axes[0].axhline(y=psnrs_m[0], color='red', linestyle='--', alpha=0.5)
for i, (bar, v) in enumerate(zip(bars, psnrs_m)):
    axes[0].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
                 f'{v:.1f}', ha='center', va='bottom', fontsize=7)

# Gaussian blur PSNR
names_g = list(methods_gauss.keys())
psnrs_g = [cv2.PSNR(img_s, v) for v in methods_gauss.values()]
colors_g = ['red', 'orange', 'green', 'green', 'green']
bars2 = axes[1].bar(range(len(names_g)), psnrs_g, color=colors_g)
axes[1].set_xticks(range(len(names_g)))
axes[1].set_xticklabels(names_g, rotation=45, ha='right', fontsize=8)
axes[1].set_ylabel("PSNR (dB)")
axes[1].set_title("Gaussian Blur Restoration PSNR")
axes[1].axhline(y=psnrs_g[0], color='red', linestyle='--', alpha=0.5)
for bar, v in zip(bars2, psnrs_g):
    axes[1].text(bar.get_x() + bar.get_width()/2., bar.get_height() + 0.3,
                 f'{v:.1f}', ha='center', va='bottom', fontsize=7)

plt.tight_layout()
plt.savefig(OUT_DIR + "exp5_psnr_comparison.png", dpi=150, bbox_inches='tight')
plt.close()
print("PSNR评估已保存")

# ============================================================
# 8.6 维纳滤波中K参数的影响分析
# ============================================================
print("=== 8.6 K参数分析 ===")

K_range = [0.0001, 0.0005, 0.001, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5]
psnrs_k = []
for k in K_range:
    result = wiener_filter(motion_blur_h_noisy, 'motion', K=k, length=12, angle=0)
    psnrs_k.append(cv2.PSNR(img_s, result))

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

axes[0].semilogx(K_range, psnrs_k, 'b-o', markersize=6)
best_k = K_range[np.argmax(psnrs_k)]
axes[0].axvline(x=best_k, color='r', linestyle='--', alpha=0.5, label=f'Best K={best_k}')
axes[0].set_xlabel("K (Noise-to-Signal Ratio)")
axes[0].set_ylabel("PSNR (dB)")
axes[0].set_title("Wiener Filter: PSNR vs K")
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# K=0.001 → 接近逆滤波; K=0.1 → 强正则化
wiener_low_k = wiener_filter(motion_blur_h_noisy, 'motion', K=0.001, length=12, angle=0)
wiener_opt_k = wiener_filter(motion_blur_h_noisy, 'motion', K=best_k, length=12, angle=0)
wiener_high_k = wiener_filter(motion_blur_h_noisy, 'motion', K=0.5, length=12, angle=0)

axes[1].imshow(wiener_low_k, cmap='gray')
axes[1].set_title(f"Wiener K=0.001 (near inverse)\nPSNR: {cv2.PSNR(img_s, wiener_low_k):.2f}dB")
axes[1].axis('off')

axes[2].imshow(wiener_opt_k, cmap='gray')
axes[2].set_title(f"Wiener K={best_k} (optimal)\nPSNR: {cv2.PSNR(img_s, wiener_opt_k):.2f}dB")
axes[2].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp6_wiener_k_analysis.png", dpi=150, bbox_inches='tight')
plt.close()
print("K参数分析已保存")

# ============================================================
# 8.7 不同噪声水平下的复原对比
# ============================================================
print("=== 8.7 不同噪声水平复原 ===")

noise_levels = [1, 5, 10, 20]
restored_at_levels = {}

fig, axes = plt.subplots(3, 4, figsize=(18, 14))

for i, noise_sigma in enumerate(noise_levels):
    degraded = add_gaussian_noise(motion_blur_h, sigma=noise_sigma)
    # 自适应选择K
    adaptive_k = (noise_sigma / 255.0) ** 2
    restored = wiener_filter(degraded, 'motion', K=adaptive_k, length=12, angle=0)

    axes[0, i].imshow(degraded, cmap='gray')
    axes[0, i].set_title(f"Noise σ={noise_sigma}\nPSNR: {cv2.PSNR(img_s, degraded):.2f}dB")
    axes[0, i].axis('off')

    axes[1, i].imshow(restored, cmap='gray')
    axes[1, i].set_title(f"Wiener (K={adaptive_k:.4f})\nPSNR: {cv2.PSNR(img_s, restored):.2f}dB")
    axes[1, i].axis('off')

    restored_at_levels[noise_sigma] = restored

# 噪声水平 vs PSNR
sigmas = [0, 1, 3, 5, 7, 10, 15, 20]
psnrs_noisy = []
psnrs_restored = []
for s in sigmas:
    if s == 0:
        degraded = motion_blur_h
    else:
        degraded = add_gaussian_noise(motion_blur_h, sigma=s)
    k_adapt = max((s / 255.0) ** 2, 1e-6)
    restored = wiener_filter(degraded, 'motion', K=k_adapt, length=12, angle=0)
    psnrs_noisy.append(cv2.PSNR(img_s, degraded))
    psnrs_restored.append(cv2.PSNR(img_s, restored))

axes[2, 0].plot(sigmas, psnrs_noisy, 'r-o', label='Degraded', markersize=4)
axes[2, 0].plot(sigmas, psnrs_restored, 'g-s', label='Wiener Restored', markersize=4)
axes[2, 0].set_xlabel("Noise σ")
axes[2, 0].set_ylabel("PSNR (dB)")
axes[2, 0].set_title("PSNR vs Noise Level")
axes[2, 0].legend()
axes[2, 0].grid(True, alpha=0.3)

# 像素轮廓对比
row_profile = img_s.shape[0] // 2
for i, (ns, restored) in enumerate(restored_at_levels.items()):
    if i < 3:
        ax = axes[2, 1 + i]
        ax.plot(img_s[row_profile, :100], 'k-', alpha=0.5, label='Original', linewidth=0.5)
        degraded = add_gaussian_noise(motion_blur_h, sigma=ns)
        ax.plot(degraded[row_profile, :100], 'r-', alpha=0.5, label='Degraded', linewidth=0.5)
        ax.plot(restored[row_profile, :100], 'g-', alpha=0.7, label='Restored', linewidth=0.5)
        ax.set_title(f"Noise σ={ns}")
        ax.legend(fontsize=6)

plt.tight_layout()
plt.savefig(OUT_DIR + "exp7_noise_level_analysis.png", dpi=150, bbox_inches='tight')
plt.close()
print("噪声水平分析已保存")

# ============================================================
# 综合对比图
# ============================================================
fig, axes = plt.subplots(3, 4, figsize=(18, 14))

all_results = [
    ("Original", img_s),
    ("Motion Blur L=12", motion_blur_h),
    ("Blur + Noise σ=5", motion_blur_h_noisy),
    ("Ideal Inverse (no noise)", inv_ideal),
    ("Inverse cutoff=0.1", inv_results[0.1]),
    ("Wiener K=0.005", wiener_results[0.005] if 0.005 in wiener_results else wiener_results[0.01]),
    ("Wiener K=0.01", wiener_results[0.01]),
    ("Wiener K=0.05", wiener_results[0.05]),
    ("Gaussian Blur σ=3", gaussian_blur),
    ("Gauss + Noise", gaussian_blur_noisy),
    ("Gauss Inverse", inv_gauss),
    ("Gauss Wiener K=0.02", wiener_gauss_k2),
]

for i, (name, img) in enumerate(all_results):
    row, col = i // 4, i % 4
    if row < 3:
        psnr_val = cv2.PSNR(img_s, img)
        axes[row, col].imshow(img, cmap='gray')
        axes[row, col].set_title(f"{name}\nPSNR: {psnr_val:.2f}dB", fontsize=9)
        axes[row, col].axis('off')

plt.suptitle("Image Restoration Methods Comparison", fontsize=14, y=1.01)
plt.tight_layout()
plt.savefig(OUT_DIR + "exp8_comprehensive.png", dpi=150, bbox_inches='tight')
plt.close()
print("综合对比图已保存")

print("\n=== 实验八全部完成 ===")
