"""
实验五 图像频率域滤波处理
包括：傅里叶变换（幅度谱/相位谱）、陷波滤波、低通/高通滤波（理想/巴特沃斯/高斯）
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp5/HNNU.jpg"
LOWLIGHT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp5/LowLight.jpg"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp5/results/"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

img = cv2.imread(IMG_PATH, 0)
assert img is not None, "图像加载失败！"

h, w = img.shape
scale = 600 / max(h, w)
img_s = cv2.resize(img, (int(w * scale), int(h * scale)))
rows, cols = img_s.shape

# ============================================================
# 5.1 傅里叶变换 - 幅度谱与相位谱
# ============================================================
print("=== 5.1 傅里叶变换 ===")

# DFT
dft = cv2.dft(np.float32(img_s), flags=cv2.DFT_COMPLEX_OUTPUT)
dft_shift = np.fft.fftshift(dft)

# 幅度谱和相位谱
magnitude = cv2.magnitude(dft_shift[:, :, 0], dft_shift[:, :, 1])
phase = np.arctan2(dft_shift[:, :, 1], dft_shift[:, :, 0])

# 对数变换增强可视化
magnitude_log = np.log(1 + magnitude)
magnitude_norm = cv2.normalize(magnitude_log, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
phase_norm = cv2.normalize(phase, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)

# 仅用幅度谱重建（相位为零）
magnitude_only = np.zeros_like(dft_shift)
magnitude_only[:, :, 0] = magnitude * np.cos(0)
magnitude_only[:, :, 1] = magnitude * np.sin(0)
recon_mag_only = cv2.idft(np.fft.ifftshift(magnitude_only), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)

# 仅用相位谱重建（幅度为1）
phase_only = np.zeros_like(dft_shift)
phase_only[:, :, 0] = np.cos(phase)
phase_only[:, :, 1] = np.sin(phase)
recon_phase_only = cv2.idft(np.fft.ifftshift(phase_only), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)

# 完整重建
recon_full = cv2.idft(np.fft.ifftshift(dft_shift), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

axes[0, 0].imshow(img_s, cmap='gray')
axes[0, 0].set_title("Original Image")
axes[0, 0].axis('off')

axes[0, 1].imshow(magnitude_norm, cmap='gray')
axes[0, 1].set_title("Magnitude Spectrum (log)")
axes[0, 1].axis('off')

axes[0, 2].imshow(phase_norm, cmap='gray')
axes[0, 2].set_title("Phase Spectrum")
axes[0, 2].axis('off')

axes[0, 3].imshow(np.clip(recon_full, 0, 255).astype(np.uint8), cmap='gray')
axes[0, 3].set_title("Full Reconstruction")
axes[0, 3].axis('off')

axes[1, 0].imshow(np.clip(recon_mag_only, 0, 255).astype(np.uint8), cmap='gray')
axes[1, 0].set_title("Magnitude Only\n(Phase=0)")
axes[1, 0].axis('off')

axes[1, 1].imshow(np.clip(recon_phase_only, 0, 255).astype(np.uint8), cmap='gray')
axes[1, 1].set_title("Phase Only\n(Magnitude=1)")
axes[1, 1].axis('off')

# 3D 幅度谱可视化
from matplotlib import cm
x = np.arange(cols)
y = np.arange(rows)
X, Y = np.meshgrid(x, y)
axes[1, 2].remove()
ax_3d = fig.add_subplot(2, 4, 7, projection='3d')
step = max(1, min(rows, cols) // 60)
ax_3d.plot_surface(X[::step, ::step], Y[::step, ::step],
                   magnitude_log[::step, ::step], cmap=cm.jet, linewidth=0, antialiased=True)
ax_3d.set_title("3D Magnitude Spectrum")

# 中心行幅度剖面
center_row = magnitude_log[rows // 2, :]
axes[1, 3].plot(center_row)
axes[1, 3].axvline(x=cols // 2, color='r', linestyle='--', alpha=0.5)
axes[1, 3].set_title("Magnitude Profile (Center Row)")
axes[1, 3].set_xlabel("Frequency u")
axes[1, 3].set_ylabel("Log Magnitude")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp1_fourier_transform.png", dpi=150, bbox_inches='tight')
plt.close()
print("傅里叶变换已保存")

# ============================================================
# 5.2 陷波滤波器（周期性噪声去除）
# ============================================================
print("=== 5.2 陷波滤波器 ===")

def add_periodic_noise(image, frequency=20, amplitude=50):
    rows, cols = image.shape
    x = np.arange(cols)
    noise = amplitude * np.sin(2 * np.pi * frequency * x / cols)
    noise = np.tile(noise, (rows, 1))
    noisy = image.astype(np.float32) + noise.astype(np.float32)
    return np.clip(noisy, 0, 255).astype(np.uint8)

def notch_filter(shape, centers, radius=10):
    rows, cols = shape
    crow, ccol = rows // 2, cols // 2
    mask = np.ones((rows, cols, 2), np.float32)
    for cy, cx in centers:
        y, x = np.ogrid[:rows, :cols]
        dist = np.sqrt((y - crow - cy) ** 2 + (x - ccol - cx) ** 2)
        mask[dist <= radius, :] = 0
        dist_mirror = np.sqrt((y - crow + cy) ** 2 + (x - ccol + cx) ** 2)
        mask[dist_mirror <= radius, :] = 0
    return mask

# 添加周期性噪声
img_periodic = add_periodic_noise(img_s, frequency=15, amplitude=60)
img_periodic2 = add_periodic_noise(img_s, frequency=30, amplitude=40)

# 频域分析
dft_p = cv2.dft(np.float32(img_periodic), flags=cv2.DFT_COMPLEX_OUTPUT)
dft_p_shift = np.fft.fftshift(dft_p)
mag_p = cv2.magnitude(dft_p_shift[:, :, 0], dft_p_shift[:, :, 1])
mag_p_log = np.log(1 + mag_p)

# 陷波滤波
notch_mask = notch_filter(img_s.shape, [(15, 0), (-15, 0)], radius=5)
notch_mask_vis = notch_mask[:, :, 0]
dft_filtered = dft_p_shift * notch_mask
img_restored = cv2.idft(np.fft.ifftshift(dft_filtered), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)

fig, axes = plt.subplots(2, 3, figsize=(15, 10))

axes[0, 0].imshow(img_s, cmap='gray')
axes[0, 0].set_title("Original")
axes[0, 0].axis('off')

axes[0, 1].imshow(img_periodic, cmap='gray')
axes[0, 1].set_title("With Periodic Noise\n(f=15, A=60)")
axes[0, 1].axis('off')

axes[0, 2].imshow(np.clip(img_restored, 0, 255).astype(np.uint8), cmap='gray')
axes[0, 2].set_title(f"After Notch Filter\nPSNR: {cv2.PSNR(img_s, np.clip(img_restored, 0, 255).astype(np.uint8)):.2f}dB")
axes[0, 2].axis('off')

axes[1, 0].imshow(cv2.normalize(mag_p_log, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8), cmap='gray')
axes[1, 0].set_title("Noisy Magnitude Spectrum")
axes[1, 0].axis('off')

axes[1, 1].imshow(notch_mask_vis, cmap='gray')
axes[1, 1].set_title("Notch Filter Mask")
axes[1, 1].axis('off')

# 频谱行剖面
crow, ccol = rows // 2, cols // 2
axes[1, 2].plot(mag_p_log[crow, :], label='Noisy Spectrum')
axes[1, 2].plot(magnitude_log[rows // 2, :], label='Original Spectrum', alpha=0.5)
axes[1, 2].legend(fontsize=8)
axes[1, 2].set_title("Spectrum Profile (Center Row)")
axes[1, 2].set_xlabel("Frequency")
axes[1, 2].set_ylabel("Log Magnitude")

plt.tight_layout()
plt.savefig(OUT_DIR + "exp2_notch_filter.png", dpi=150, bbox_inches='tight')
plt.close()
print("陷波滤波已保存")

# ============================================================
# 5.3 低通滤波器（理想/巴特沃斯/高斯）
# ============================================================
print("=== 5.3 低通滤波 ===")

def create_lpf(shape, d0, filter_type='ideal', n=2):
    rows, cols = shape
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    d = np.sqrt((y - crow) ** 2 + (x - ccol) ** 2)
    if filter_type == 'ideal':
        mask = (d <= d0).astype(np.float32)
    elif filter_type == 'butterworth':
        mask = 1.0 / (1.0 + (d / d0) ** (2 * n))
    elif filter_type == 'gaussian':
        mask = np.exp(-(d ** 2) / (2 * (d0 ** 2)))
    return np.dstack([mask, mask])

def apply_freq_filter(img_gray, filter_mask):
    dft = cv2.dft(np.float32(img_gray), flags=cv2.DFT_COMPLEX_OUTPUT)
    dft_shift = np.fft.fftshift(dft)
    filtered = dft_shift * filter_mask.astype(np.float32)
    result = cv2.idft(np.fft.ifftshift(filtered), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)
    return np.clip(result, 0, 255).astype(np.uint8)

cutoffs = [10, 30, 60]
filter_types = ['ideal', 'butterworth', 'gaussian']

fig, axes = plt.subplots(3, 4, figsize=(18, 14))

for i, d0 in enumerate(cutoffs):
    for j, ftype in enumerate(filter_types):
        mask = create_lpf(img_s.shape, d0, ftype, n=2)
        result = apply_freq_filter(img_s, mask)

        ax = axes[i, j]
        ax.imshow(result, cmap='gray')
        ax.set_title(f"{ftype.capitalize()} LPF D0={d0}")
        ax.axis('off')

    # 滤波器可视化
    mask_vis = create_lpf(img_s.shape, d0, 'gaussian', n=2)[:, :, 0]
    ax_mask = axes[i, 3]
    ax_mask.imshow(mask_vis, cmap='jet')
    ax_mask.set_title(f"Filter Mask D0={d0}\n(Gaussian shown)")
    ax_mask.axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_lowpass_filter.png", dpi=150, bbox_inches='tight')
plt.close()
print("低通滤波已保存")

# ============================================================
# 5.4 高通滤波器（理想/巴特沃斯/高斯）
# ============================================================
print("=== 5.4 高通滤波 ===")

def create_hpf(shape, d0, filter_type='ideal', n=2):
    rows, cols = shape
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    d = np.sqrt((y - crow) ** 2 + (x - ccol) ** 2)
    if filter_type == 'ideal':
        mask = (d > d0).astype(np.float32)
    elif filter_type == 'butterworth':
        mask = 1.0 / (1.0 + (d0 / (d + 1e-6)) ** (2 * n))
    elif filter_type == 'gaussian':
        mask = 1.0 - np.exp(-(d ** 2) / (2 * (d0 ** 2)))
    return np.dstack([mask, mask])

fig, axes = plt.subplots(3, 4, figsize=(18, 14))

for i, d0 in enumerate(cutoffs):
    for j, ftype in enumerate(filter_types):
        mask = create_hpf(img_s.shape, d0, ftype, n=2)
        result = apply_freq_filter(img_s, mask)

        ax = axes[i, j]
        ax.imshow(result, cmap='gray')
        ax.set_title(f"{ftype.capitalize()} HPF D0={d0}")
        ax.axis('off')

    mask_vis = create_hpf(img_s.shape, d0, 'gaussian', n=2)[:, :, 0]
    ax_mask = axes[i, 3]
    ax_mask.imshow(mask_vis, cmap='jet')
    ax_mask.set_title(f"Filter Mask D0={d0}\n(Gaussian shown)")
    ax_mask.axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_highpass_filter.png", dpi=150, bbox_inches='tight')
plt.close()
print("高通滤波已保存")

# ============================================================
# 5.5 滤波器响应曲线对比
# ============================================================
print("=== 5.5 滤波器响应曲线 ===")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

d = np.linspace(0, 200, 500)
d0 = 50

for ftype, color in [('ideal', 'r'), ('butterworth', 'g'), ('gaussian', 'b')]:
    if ftype == 'ideal':
        response = (d <= d0).astype(float)
    elif ftype == 'butterworth':
        response = 1.0 / (1.0 + (d / d0) ** 4)
    elif ftype == 'gaussian':
        response = np.exp(-(d ** 2) / (2 * (d0 ** 2)))

    axes[0].plot(d, response, color=color, label=ftype.capitalize())
    axes[1].plot(d, 1 - response, color=color, label=ftype.capitalize())

axes[0].axvline(x=d0, color='k', linestyle='--', alpha=0.3)
axes[0].set_title("Low-Pass Filter Response (D0=50)")
axes[0].set_xlabel("Distance D(u,v)")
axes[0].set_ylabel("H(u,v)")
axes[0].legend()
axes[0].grid(True, alpha=0.3)

axes[1].axvline(x=d0, color='k', linestyle='--', alpha=0.3)
axes[1].set_title("High-Pass Filter Response (D0=50)")
axes[1].set_xlabel("Distance D(u,v)")
axes[1].set_ylabel("H(u,v)")
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUT_DIR + "exp5_filter_responses.png", dpi=150, bbox_inches='tight')
plt.close()

# ============================================================
# 5.6 同态滤波 (Homomorphic Filtering)
# ============================================================
print("=== 5.6 同态滤波 ===")

def homomorphic_filter(img_gray, gamma_h=2.0, gamma_l=0.5, c=1.0, d0=30):
    img_log = np.log1p(img_gray.astype(np.float64))
    dft = cv2.dft(img_log.astype(np.float32), flags=cv2.DFT_COMPLEX_OUTPUT)
    dft_shift = np.fft.fftshift(dft)

    rows, cols = img_gray.shape
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    d = np.sqrt((y - crow) ** 2 + (x - ccol) ** 2)
    h = (gamma_h - gamma_l) * (1 - np.exp(-c * (d ** 2) / (d0 ** 2))) + gamma_l

    filtered = dft_shift * np.dstack([h.astype(np.float32), h.astype(np.float32)])
    result = cv2.idft(np.fft.ifftshift(filtered), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)
    result = np.expm1(result)
    return np.clip(result, 0, 255).astype(np.uint8)

# 对低照度图像应用同态滤波
img_lowlight = cv2.imread(LOWLIGHT_PATH, 0)
if img_lowlight is not None:
    h_l, w_l = img_lowlight.shape
    s_l = 400 / max(h_l, w_l)
    img_lowlight_s = cv2.resize(img_lowlight, (int(w_l * s_l), int(h_l * s_l)))

    homo_result = homomorphic_filter(img_lowlight_s, gamma_h=2.5, gamma_l=0.4, c=1.5, d0=30)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    axes[0].imshow(img_lowlight_s, cmap='gray')
    axes[0].set_title(f"Original LowLight\nMean: {img_lowlight_s.mean():.1f}")
    axes[0].axis('off')

    axes[1].imshow(homo_result, cmap='gray')
    axes[1].set_title(f"Homomorphic Filter\nMean: {homo_result.mean():.1f}")
    axes[1].axis('off')

    axes[2].hist(img_lowlight_s.ravel(), 256, [0, 256], alpha=0.5, label='Original')
    axes[2].hist(homo_result.ravel(), 256, [0, 256], alpha=0.5, label='Homomorphic')
    axes[2].legend(fontsize=8)
    axes[2].set_title("Histogram Comparison")
    axes[2].set_xlim([0, 255])

    plt.tight_layout()
    plt.savefig(OUT_DIR + "exp6_homomorphic.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("同态滤波已保存")

# ============================================================
# 综合对比图
# ============================================================
fig, axes = plt.subplots(3, 4, figsize=(18, 14))

# 原始图像及频谱
axes[0, 0].imshow(img_s, cmap='gray')
axes[0, 0].set_title("Original Image")
axes[0, 0].axis('off')

axes[0, 1].imshow(magnitude_norm, cmap='gray')
axes[0, 1].set_title("Magnitude Spectrum")
axes[0, 1].axis('off')

# 低通结果 (D0=15, 30, 50)
for i, d0 in enumerate([15, 30]):
    mask = create_lpf(img_s.shape, d0, 'butterworth', n=2)
    result = apply_freq_filter(img_s, mask)
    axes[0, 2 + i].imshow(result, cmap='gray')
    axes[0, 2 + i].set_title(f"Butterworth LPF D0={d0}")
    axes[0, 2 + i].axis('off')

# 高通结果
for i, d0 in enumerate([15, 30, 50]):
    mask = create_hpf(img_s.shape, d0, 'butterworth')
    result = apply_freq_filter(img_s, mask)
    axes[1, i].imshow(result, cmap='gray')
    axes[1, i].set_title(f"Butterworth HPF D0={d0}")
    axes[1, i].axis('off')

# 陷波滤波结果
axes[1, 3].imshow(np.clip(img_restored, 0, 255).astype(np.uint8), cmap='gray')
axes[1, 3].set_title("Notch Filter Result")
axes[1, 3].axis('off')

# 同态滤波
if img_lowlight is not None:
    axes[2, 0].imshow(img_lowlight_s, cmap='gray')
    axes[2, 0].set_title("LowLight Original")
    axes[2, 0].axis('off')

    axes[2, 1].imshow(homo_result, cmap='gray')
    axes[2, 1].set_title("Homomorphic Enhanced")
    axes[2, 1].axis('off')

# 低通D0=60 + 高通 D0=60
mask = create_lpf(img_s.shape, 50, 'butterworth')
axes[2, 2].imshow(apply_freq_filter(img_s, mask), cmap='gray')
axes[2, 2].set_title("Butterworth LPF D0=50")
axes[2, 2].axis('off')

# 滤波器响应曲线对比
d = np.linspace(0, 150, 300)
d0_v = 40
for ftype, color, ls in [('ideal', 'r', '-'), ('butterworth', 'g', '--'), ('gaussian', 'b', '-.')]:
    if ftype == 'ideal':
        resp = (d <= d0_v).astype(float)
    elif ftype == 'butterworth':
        resp = 1.0 / (1.0 + (d / d0_v) ** 4)
    else:
        resp = np.exp(-(d ** 2) / (2 * (d0_v ** 2)))
    axes[2, 3].plot(d, resp, color=color, linestyle=ls, label=f"{ftype.capitalize()}")
    axes[2, 3].plot(d, 1 - resp, color=color, linestyle=':', alpha=0.5)

axes[2, 3].legend(fontsize=7)
axes[2, 3].set_title("Filter Response (D0=40)")
axes[2, 3].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUT_DIR + "exp7_comprehensive.png", dpi=150, bbox_inches='tight')
plt.close()
print("综合对比图已保存")

print("\n=== 实验五全部完成 ===")
