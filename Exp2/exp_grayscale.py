"""
实验二 图像灰度值变换处理
包括：线性变换、非线性变换（对数/S型/自适应伽马）、分段线性变换、
      局部自适应伽马校正、YUV空间色彩保持增强
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

# 配置路径
IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp2/HNNU.jpg"
LOWLIGHT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp2/LowLight.jpg"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp2/results/"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

# 读取图像
img_color = cv2.imread(IMG_PATH)
img_gray = cv2.imread(IMG_PATH, 0)
img_lowlight = cv2.imread(LOWLIGHT_PATH)
img_lowlight_gray = cv2.imread(LOWLIGHT_PATH, 0)

assert img_color is not None, "主图像加载失败！"
assert img_lowlight is not None, "低照度图像加载失败！"

# 为显示缩小图像
h, w = img_gray.shape
scale = 600 / max(h, w)
img_gray_small = cv2.resize(img_gray, (int(w * scale), int(h * scale)))
img_color_small = cv2.resize(img_color, (int(w * scale), int(h * scale)))

# 4.2.1 线性灰度变换  s = a*r + b
def linear_transform(img, a, b):
    transformed = np.clip(a * img.astype(np.float32) + b, 0, 255)
    return transformed.astype(np.uint8)

# 测试多组参数
param_sets = [
    (1.0, 0, "Original (a=1,b=0)"),
    (1.5, 0, "High Contrast (a=1.5,b=0)"),
    (0.5, 0, "Low Contrast (a=0.5,b=0)"),
    (1.0, 50, "High Brightness (a=1,b=+50)"),
    (1.0, -50, "Low Brightness (a=1,b=-50)"),
    (2.0, -100, "a=2.0, b=-100"),
]

fig, axes = plt.subplots(2, 3, figsize=(14, 9))
for i, (a, b, title) in enumerate(param_sets):
    transformed = linear_transform(img_gray_small, a, b)
    ax = axes[i // 3, i % 3]
    ax.imshow(transformed, cmap='gray', vmin=0, vmax=255)
    ax.set_title(title)
    ax.axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp6_linear_transform.png", dpi=150, bbox_inches='tight')
plt.close()

# 变换曲线图
fig, ax = plt.subplots(figsize=(8, 6))
x = np.arange(256)
for a, b, label in [(1.0, 0, "Identity"), (1.5, 0, "a=1.5"), (0.5, 0, "a=0.5"),
                      (1.0, 50, "b=+50"), (1.0, -50, "b=-50")]:
    y = np.clip(a * x.astype(np.float32) + b, 0, 255)
    ax.plot(x, y, label=label)
ax.plot(x, x, 'k--', alpha=0.3, label='y=x')
ax.set_xlabel('Input Intensity r')
ax.set_ylabel('Output Intensity s')
ax.set_title('Linear Transformation: s = a*r + b')
ax.legend()
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(OUT_DIR + "exp6_linear_curves.png", dpi=150, bbox_inches='tight')
plt.close()

# 4.2.2 非线性灰度变换
def log_transform(img, c=1):
    img_normalized = img / 255.0
    return np.uint8(np.clip(c * np.log1p(img_normalized) * 255, 0, 255))

def sigmoid_transform(img, alpha=1, beta=0.5):
    r = img.astype(np.float32)
    return np.uint8(255 / (1 + np.exp(-alpha * (r / 255.0 - beta))))

def adaptive_gamma(img, gamma_min=0.3, gamma_max=2.0):
    img_normalized = img / 255.0
    gamma_map = gamma_min + (gamma_max - gamma_min) * (1 - img_normalized)
    return np.uint8(np.power(img_normalized, gamma_map) * 255)

# 对低照度图像应用非线性变换
img_log = log_transform(img_lowlight_gray, c=30)
img_sigmoid = sigmoid_transform(img_lowlight_gray, alpha=10, beta=0.4)
img_adaptive_gamma = adaptive_gamma(img_lowlight_gray)

fig, axes = plt.subplots(2, 3, figsize=(15, 8))

axes[0, 0].imshow(img_lowlight_gray, cmap='gray')
axes[0, 0].set_title(f"Original LowLight\nMean: {img_lowlight_gray.mean():.1f}")
axes[0, 0].axis('off')

axes[0, 1].imshow(img_log, cmap='gray')
axes[0, 1].set_title(f"Log Transform (c=30)\nMean: {img_log.mean():.1f}")
axes[0, 1].axis('off')

axes[0, 2].imshow(img_sigmoid, cmap='gray')
axes[0, 2].set_title(f"Sigmoid (α=10,β=0.4)\nMean: {img_sigmoid.mean():.1f}")
axes[0, 2].axis('off')

axes[1, 0].imshow(img_adaptive_gamma, cmap='gray')
axes[1, 0].set_title(f"Adaptive Gamma (γ=0.3~2.0)\nMean: {img_adaptive_gamma.mean():.1f}")
axes[1, 0].axis('off')

# 变换曲线
x = np.linspace(0, 255, 256)
axes[1, 1].plot(x, log_transform(x.astype(np.uint8), c=30), 'b', label='Log')
axes[1, 1].plot(x, sigmoid_transform(x.astype(np.uint8), alpha=10, beta=0.4), 'r', label='Sigmoid')
axes[1, 1].plot(x, adaptive_gamma(x.astype(np.uint8)), 'g', label='Adaptive Gamma')
axes[1, 1].plot(x, x, 'k--', alpha=0.3)
axes[1, 1].legend()
axes[1, 1].set_title('Transformation Curves')
axes[1, 1].set_xlabel('Input Intensity')
axes[1, 1].set_ylabel('Output Intensity')
axes[1, 1].grid(True, alpha=0.3)

# 直方图对比
axes[1, 2].hist(img_lowlight_gray.ravel(), 256, [0, 256], alpha=0.5, label='Original')
axes[1, 2].hist(img_adaptive_gamma.ravel(), 256, [0, 256], alpha=0.5, label='Adaptive Gamma')
axes[1, 2].legend()
axes[1, 2].set_title('Histogram Comparison')
axes[1, 2].set_xlabel('Intensity')
axes[1, 2].set_ylabel('Frequency')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp7_nonlinear_transform.png", dpi=150, bbox_inches='tight')
plt.close()

# 对正常图像也应用非线性变换进行对比
img_log_normal = log_transform(img_gray_small, c=1.5)
img_gamma_bright = np.uint8(np.power(img_gray_small / 255.0, 0.4) * 255)  # gamma<1 增强暗部
img_gamma_dark = np.uint8(np.power(img_gray_small / 255.0, 2.5) * 255)    # gamma>1 增强亮部

fig, axes = plt.subplots(2, 2, figsize=(10, 8))
axes[0, 0].imshow(img_gray_small, cmap='gray')
axes[0, 0].set_title("Original Grayscale")
axes[0, 0].axis('off')

axes[0, 1].imshow(img_log_normal, cmap='gray')
axes[0, 1].set_title("Log Transform (c=1.5)")
axes[0, 1].axis('off')

axes[1, 0].imshow(img_gamma_bright, cmap='gray')
axes[1, 0].set_title("Gamma Correction (γ=0.4)")
axes[1, 0].axis('off')

axes[1, 1].imshow(img_gamma_dark, cmap='gray')
axes[1, 1].set_title("Gamma Correction (γ=2.5)")
axes[1, 1].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp7_nonlinear_normal.png", dpi=150, bbox_inches='tight')
plt.close()

# 4.2.3 分段线性变换（对比度拉伸）
def piecewise_linear_transform(image, points):
    lut = np.zeros(256, dtype=np.uint8)
    for i in range(len(points) - 1):
        x1, y1 = points[i]
        x2, y2 = points[i + 1]
        k = (y2 - y1) / (x2 - x1) if x1 != x2 else 0
        for x in range(x1, x2 + 1):
            y = y1 + k * (x - x1)
            lut[x] = np.clip(y, 0, 255)
    return cv2.LUT(image, lut)

# 测试多组分段点
point_sets = [
    ([(0, 0), (85, 60), (170, 200), (255, 255)], "Standard Stretch"),
    ([(0, 0), (128, 0), (128, 255), (255, 255)], "Binary-like"),
    ([(0, 50), (100, 100), (200, 150), (255, 200)], "Low Contrast"),
]

fig, axes = plt.subplots(2, 3, figsize=(15, 10))
for i, (points, name) in enumerate(point_sets):
    transformed = piecewise_linear_transform(img_gray_small, points)
    axes[0, i].imshow(transformed, cmap='gray')
    axes[0, i].set_title(f"Piecewise Linear - {name}")
    axes[0, i].axis('off')

    # 变换函数曲线
    x_pts = [p[0] for p in points]
    y_pts = [p[1] for p in points]
    lut = np.zeros(256, dtype=np.uint8)
    for j in range(len(points) - 1):
        x1, y1 = points[j]
        x2, y2 = points[j + 1]
        k = (y2 - y1) / (x2 - x1) if x1 != x2 else 0
        for x in range(x1, x2 + 1):
            y = y1 + k * (x - x1)
            lut[x] = np.clip(y, 0, 255)
    axes[1, i].plot(lut, 'b-')
    axes[1, i].plot(x_pts, y_pts, 'ro')
    axes[1, i].set_title(f"Transform Function - {name}")
    axes[1, i].set_xlabel('Input')
    axes[1, i].set_ylabel('Output')
    axes[1, i].grid(True, alpha=0.3)

# 隐藏多余的子图
for i in range(3, 6):
    axes[1, 2].set_visible(False)  # 不隐藏，实际上第6个在第二行第三列
    axes[1, 2].set_visible(True) if i == 5 else None

plt.tight_layout()
plt.savefig(OUT_DIR + "exp8_piecewise_linear.png", dpi=150, bbox_inches='tight')
plt.close()

# 直方图对比
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
axes[0].hist(img_gray_small.ravel(), bins=256, range=(0, 255), color='b', alpha=0.7)
axes[0].set_title("Original Histogram")
axes[0].set_xlabel('Intensity')
axes[0].set_ylabel('Frequency')

points_std = [(0, 0), (85, 60), (170, 200), (255, 255)]
transformed_std = piecewise_linear_transform(img_gray_small, points_std)
axes[1].hist(transformed_std.ravel(), bins=256, range=(0, 255), color='r', alpha=0.7)
axes[1].set_title("After Piecewise Linear Stretch")
axes[1].set_xlabel('Intensity')
axes[1].set_ylabel('Frequency')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp8_piecewise_histogram.png", dpi=150, bbox_inches='tight')
plt.close()

# 4.2.4 局部自适应伽马校正
def adaptive_gamma_correction(img, block_size=32, gamma_min=0.3, gamma_max=2.0):
    h, w = img.shape
    result = np.zeros_like(img, dtype=np.float32)
    for i in range(0, h, block_size):
        for j in range(0, w, block_size):
            block = img[i:i + block_size, j:j + block_size]
            local_mean = np.mean(block) / 255.0
            gamma = gamma_min + (gamma_max - gamma_min) * (1 - local_mean)
            corrected = np.power(block / 255.0, gamma) * 255
            result[i:i + block_size, j:j + block_size] = corrected
    return np.clip(result, 0, 255).astype(np.uint8)

# 对低照度图像应用
enhanced_local = adaptive_gamma_correction(img_lowlight_gray, block_size=32)
global_gamma = np.uint8(np.power(img_lowlight_gray / 255.0, 0.5) * 255)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
axes[0].imshow(img_lowlight_gray, cmap='gray')
axes[0].set_title(f"Original\nMean: {img_lowlight_gray.mean():.1f}")
axes[0].axis('off')

axes[1].imshow(global_gamma, cmap='gray')
axes[1].set_title(f"Global Gamma (γ=0.5)\nMean: {global_gamma.mean():.1f}")
axes[1].axis('off')

axes[2].imshow(enhanced_local, cmap='gray')
axes[2].set_title(f"Local Adaptive Gamma\nMean: {enhanced_local.mean():.1f}")
axes[2].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp9_adaptive_gamma.png", dpi=150, bbox_inches='tight')
plt.close()

# 4.2.5 色彩保持的灰度变换（YUV空间处理）
def color_preserving_enhance(color_img, gamma=0.4):
    yuv = cv2.cvtColor(color_img, cv2.COLOR_BGR2YUV).astype(np.float32)
    y = yuv[:, :, 0]
    y_enhanced = np.power(y / 255.0, gamma) * 255
    yuv[:, :, 0] = np.clip(y_enhanced, 0, 255)
    return cv2.cvtColor(yuv.astype(np.uint8), cv2.COLOR_YUV2BGR)

# 对正常图像和低照度图像分别处理
enhanced_normal = color_preserving_enhance(img_color_small, 0.6)
enhanced_lowlight = color_preserving_enhance(img_lowlight, 0.4)

fig, axes = plt.subplots(2, 2, figsize=(12, 10))
axes[0, 0].imshow(cv2.cvtColor(img_color_small, cv2.COLOR_BGR2RGB))
axes[0, 0].set_title("Original Color Image")
axes[0, 0].axis('off')

axes[0, 1].imshow(cv2.cvtColor(enhanced_normal, cv2.COLOR_BGR2RGB))
axes[0, 1].set_title("YUV Enhanced (γ=0.6)")
axes[0, 1].axis('off')

axes[1, 0].imshow(cv2.cvtColor(img_lowlight, cv2.COLOR_BGR2RGB))
axes[1, 0].set_title("Original LowLight")
axes[1, 0].axis('off')

axes[1, 1].imshow(cv2.cvtColor(enhanced_lowlight, cv2.COLOR_BGR2RGB))
axes[1, 1].set_title("YUV Enhanced LowLight (γ=0.4)")
axes[1, 1].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp10_yuv_enhance.png", dpi=150, bbox_inches='tight')
plt.close()

# 综合对比：所有灰度变换方法在同一张图上
fig, axes = plt.subplots(3, 4, figsize=(18, 14))

# 原图
axes[0, 0].imshow(img_lowlight_gray, cmap='gray')
axes[0, 0].set_title("Original LowLight")
axes[0, 0].axis('off')

# 线性变换
lt = linear_transform(img_lowlight_gray, 2.0, 10)
axes[0, 1].imshow(lt, cmap='gray')
axes[0, 1].set_title("Linear (a=2.0,b=10)")
axes[0, 1].axis('off')

# 对数变换
axes[0, 2].imshow(img_log, cmap='gray')
axes[0, 2].set_title("Log (c=30)")
axes[0, 2].axis('off')

# S型变换
axes[0, 3].imshow(img_sigmoid, cmap='gray')
axes[0, 3].set_title("Sigmoid (α=10,β=0.4)")
axes[0, 3].axis('off')

# 自适应伽马
axes[1, 0].imshow(img_adaptive_gamma, cmap='gray')
axes[1, 0].set_title("Adaptive Gamma")
axes[1, 0].axis('off')

# 分段线性
axes[1, 1].imshow(transformed_std, cmap='gray')
axes[1, 1].set_title("Piecewise Linear")
axes[1, 1].axis('off')

# 全局伽马
axes[1, 2].imshow(global_gamma, cmap='gray')
axes[1, 2].set_title("Global Gamma (γ=0.5)")
axes[1, 2].axis('off')

# 局部自适应伽马
axes[1, 3].imshow(enhanced_local, cmap='gray')
axes[1, 3].set_title("Local Adaptive Gamma")
axes[1, 3].axis('off')

# YUV色彩保持
axes[2, 0].imshow(cv2.cvtColor(img_lowlight, cv2.COLOR_BGR2RGB))
axes[2, 0].set_title("Original LowLight Color")
axes[2, 0].axis('off')

axes[2, 1].imshow(cv2.cvtColor(enhanced_lowlight, cv2.COLOR_BGR2RGB))
axes[2, 1].set_title("YUV Preserving Enhanced")
axes[2, 1].axis('off')

# 直方图对比
axes[2, 2].hist(img_lowlight_gray.ravel(), 256, [0, 256], alpha=0.5, label='Original', color='b')
axes[2, 2].hist(img_log.ravel(), 256, [0, 256], alpha=0.5, label='Log', color='g')
axes[2, 2].hist(enhanced_local.ravel(), 256, [0, 256], alpha=0.5, label='LocalGamma', color='r')
axes[2, 2].legend(fontsize=7)
axes[2, 2].set_title("Histogram Comparison")

# 变换曲线对比
x = np.linspace(0, 255, 256)
axes[2, 3].plot(x, x, 'k--', alpha=0.3, label='y=x')
axes[2, 3].plot(x, log_transform(x.astype(np.uint8), c=30), label='Log')
axes[2, 3].plot(x, sigmoid_transform(x.astype(np.uint8), alpha=10, beta=0.4), label='Sigmoid')
axes[2, 3].plot(x, adaptive_gamma(x.astype(np.uint8)), label='Adaptive Gamma')
lut = np.zeros(256, dtype=np.uint8)
for j in range(len(points_std) - 1):
    x1, y1 = points_std[j]
    x2, y2 = points_std[j + 1]
    k = (y2 - y1) / (x2 - x1)
    for xi in range(x1, x2 + 1):
        lut[xi] = np.clip(y1 + k * (xi - x1), 0, 255)
axes[2, 3].plot(lut, label='Piecewise')
axes[2, 3].legend(fontsize=7)
axes[2, 3].set_title("Transformation Curves")
axes[2, 3].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(OUT_DIR + "exp11_comprehensive.png", dpi=150, bbox_inches='tight')
plt.close()
