"""
实验七 形态学图像处理
包括：腐蚀/膨胀、开/闭运算、边界提取、区域填充、骨架提取、顶帽/底帽、形态学梯度
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp7/HNNU.jpg"
MEDICAL_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp7/medical_image.JPG"
JIAOTONG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp7/jiaotong.jpg"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp7/results/"
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

# 读取图像
img_color = cv2.imread(IMG_PATH)
img_gray = cv2.imread(IMG_PATH, 0)
assert img_color is not None, "主图像加载失败！"

h, w = img_gray.shape
scale = 600 / max(h, w)
img_gray_s = cv2.resize(img_gray, (int(w * scale), int(h * scale)))

# 二值化（使用Otsu阈值）
_, binary = cv2.threshold(img_gray_s, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# 读取交通图像用于形态学去噪演示
img_jiaotong = cv2.imread(JIAOTONG_PATH, 0)
if img_jiaotong is not None:
    h_j, w_j = img_jiaotong.shape
    s_j = 600 / max(h_j, w_j)
    img_jiaotong_s = cv2.resize(img_jiaotong, (int(w_j * s_j), int(h_j * s_j)))
    _, binary_jt = cv2.threshold(img_jiaotong_s, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# 读取医学图像
img_medical = cv2.imread(MEDICAL_PATH, 0)
if img_medical is not None:
    h_m, w_m = img_medical.shape
    s_m = 400 / max(h_m, w_m)
    img_medical_s = cv2.resize(img_medical, (int(w_m * s_m), int(h_m * s_m)))
    _, binary_med = cv2.threshold(img_medical_s, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

# 定义结构元素
kernel_rect_3 = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
kernel_rect_5 = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
kernel_rect_7 = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
kernel_cross_5 = cv2.getStructuringElement(cv2.MORPH_CROSS, (5, 5))
kernel_ellipse_5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
kernel_ellipse_7 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
kernel_line_h = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 1))
kernel_line_v = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 15))

kernels = {
    "Rect 3×3": kernel_rect_3,
    "Rect 5×5": kernel_rect_5,
    "Cross 5×5": kernel_cross_5,
    "Ellipse 5×5": kernel_ellipse_5,
}

# ============================================================
# 7.1 基础腐蚀与膨胀
# ============================================================
print("=== 7.1 腐蚀与膨胀 ===")

fig, axes = plt.subplots(3, 5, figsize=(20, 13))

# 显示不同结构元素对腐蚀/膨胀的影响
for i, (name, kernel) in enumerate(kernels.items()):
    eroded = cv2.erode(binary, kernel, iterations=1)
    dilated = cv2.dilate(binary, kernel, iterations=1)

    axes[0, i + 1].imshow(kernel * 255, cmap='gray')
    axes[0, i + 1].set_title(f"{name}")
    axes[0, i + 1].axis('off')

    axes[1, i + 1].imshow(eroded, cmap='gray')
    axes[1, i + 1].set_title(f"Erosion ({name})")
    axes[1, i + 1].axis('off')

    axes[2, i + 1].imshow(dilated, cmap='gray')
    axes[2, i + 1].set_title(f"Dilation ({name})")
    axes[2, i + 1].axis('off')

axes[0, 0].imshow(binary, cmap='gray')
axes[0, 0].set_title("Original Binary\n(Otsu Threshold)")
axes[0, 0].axis('off')

axes[1, 0].imshow(binary, cmap='gray')
axes[1, 0].set_title("Original\n(for reference)")
axes[1, 0].axis('off')

axes[2, 0].imshow(binary, cmap='gray')
axes[2, 0].set_title("Original\n(for reference)")
axes[2, 0].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp1_erosion_dilation.png", dpi=150, bbox_inches='tight')
plt.close()
print("腐蚀与膨胀已保存")

# ============================================================
# 7.2 多次迭代腐蚀/膨胀效果
# ============================================================
print("=== 7.2 迭代腐蚀/膨胀 ===")

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

for i in range(4):
    iterations = i
    if iterations == 0:
        eroded_i = binary.copy()
        dilated_i = binary.copy()
    else:
        eroded_i = cv2.erode(binary, kernel_ellipse_5, iterations=iterations)
        dilated_i = cv2.dilate(binary, kernel_ellipse_5, iterations=iterations)

    axes[0, i].imshow(eroded_i, cmap='gray')
    axes[0, i].set_title(f"Erosion ×{iterations}")
    axes[0, i].axis('off')

    axes[1, i].imshow(dilated_i, cmap='gray')
    axes[1, i].set_title(f"Dilation ×{iterations}")
    axes[1, i].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp2_iterative_erode_dilate.png", dpi=150, bbox_inches='tight')
plt.close()
print("迭代腐蚀/膨胀已保存")

# ============================================================
# 7.3 开运算与闭运算
# ============================================================
print("=== 7.3 开运算与闭运算 ===")

# 创建带噪声的二值图像用于演示
noisy_binary = binary.copy()
# 添加白噪声点
salt_coords = np.random.randint(0, noisy_binary.shape[0], 100)
pepper_coords = np.random.randint(0, noisy_binary.shape[1], 100)
for i in range(100):
    ny, nx = np.random.randint(0, noisy_binary.shape[0]), np.random.randint(0, noisy_binary.shape[1])
    noisy_binary[max(0, ny-2):min(noisy_binary.shape[0], ny+2),
                max(0, nx-2):min(noisy_binary.shape[1], nx+2)] = 255 if i % 2 == 0 else 0

opening = cv2.morphologyEx(noisy_binary, cv2.MORPH_OPEN, kernel_ellipse_5)
closing = cv2.morphologyEx(noisy_binary, cv2.MORPH_CLOSE, kernel_ellipse_5)
open_then_close = cv2.morphologyEx(opening, cv2.MORPH_CLOSE, kernel_ellipse_5)

# 开运算和闭运算在真实图像上
opening_real = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel_ellipse_5)
closing_real = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel_ellipse_5)

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

axes[0, 0].imshow(binary, cmap='gray')
axes[0, 0].set_title("Original Binary")
axes[0, 0].axis('off')

axes[0, 1].imshow(noisy_binary, cmap='gray')
axes[0, 1].set_title("Noisy Binary")
axes[0, 1].axis('off')

axes[0, 2].imshow(opening, cmap='gray')
axes[0, 2].set_title("Opening\n(remove noise spots)")
axes[0, 2].axis('off')

axes[0, 3].imshow(closing, cmap='gray')
axes[0, 3].set_title("Closing\n(fill small holes)")
axes[0, 3].axis('off')

axes[1, 0].imshow(open_then_close, cmap='gray')
axes[1, 0].set_title("Open → Close\n(morphological smoothing)")
axes[1, 0].axis('off')

axes[1, 1].imshow(opening_real, cmap='gray')
axes[1, 1].set_title("Opening on Real Image")
axes[1, 1].axis('off')

axes[1, 2].imshow(closing_real, cmap='gray')
axes[1, 2].set_title("Closing on Real Image")
axes[1, 2].axis('off')

# 解释
axes[1, 3].text(0.5, 0.5,
    "Opening: Erosion → Dilation\n"
    "  • Removes small bright spots\n"
    "  • Smooths object boundaries\n\n"
    "Closing: Dilation → Erosion\n"
    "  • Fills small dark holes\n"
    "  • Connects nearby regions\n\n"
    "Both preserve overall object\n"
    "shapes and sizes approximately.",
    ha='center', va='center', transform=axes[1, 3].transAxes, fontsize=9)
axes[1, 3].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_opening_closing.png", dpi=150, bbox_inches='tight')
plt.close()
print("开运算与闭运算已保存")

# ============================================================
# 7.4 边界提取
# ============================================================
print("=== 7.4 边界提取 ===")

def extract_boundary(img, kernel, thickness=1):
    eroded = cv2.erode(img, kernel, iterations=thickness)
    return cv2.subtract(img, eroded)

boundary_1 = extract_boundary(binary, kernel_rect_3, 1)
boundary_2 = extract_boundary(binary, kernel_rect_5, 2)
boundary_3 = extract_boundary(binary, kernel_ellipse_7, 3)

# 外边界、内边界、形态学梯度
dilated_ext = cv2.dilate(binary, kernel_rect_3)
eroded_ext = cv2.erode(binary, kernel_rect_3)
outer_boundary = cv2.subtract(dilated_ext, binary)
inner_boundary = cv2.subtract(binary, eroded_ext)
morph_gradient = cv2.subtract(dilated_ext, eroded_ext)

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

axes[0, 0].imshow(binary, cmap='gray')
axes[0, 0].set_title("Original Binary")
axes[0, 0].axis('off')

axes[0, 1].imshow(boundary_1, cmap='gray')
axes[0, 1].set_title("Boundary (3×3, iter=1)")
axes[0, 1].axis('off')

axes[0, 2].imshow(boundary_2, cmap='gray')
axes[0, 2].set_title("Boundary (5×5, iter=2)")
axes[0, 2].axis('off')

axes[0, 3].imshow(boundary_3, cmap='gray')
axes[0, 3].set_title("Boundary (Ellipse7×7, iter=3)")
axes[0, 3].axis('off')

axes[1, 0].imshow(outer_boundary, cmap='gray')
axes[1, 0].set_title("Outer Boundary\n(dilation - original)")
axes[1, 0].axis('off')

axes[1, 1].imshow(inner_boundary, cmap='gray')
axes[1, 1].set_title("Inner Boundary\n(original - erosion)")
axes[1, 1].axis('off')

axes[1, 2].imshow(morph_gradient, cmap='gray')
axes[1, 2].set_title("Morphological Gradient\n(dilation - erosion)")
axes[1, 2].axis('off')

# 边界厚度对比
ax = axes[1, 3]
row = binary.shape[0] // 2
ax.plot(outer_boundary[row, :].astype(float), 'b-', alpha=0.7, label='Outer')
ax.plot(inner_boundary[row, :].astype(float), 'r-', alpha=0.7, label='Inner')
ax.plot(morph_gradient[row, :].astype(float), 'g-', alpha=0.7, label='Gradient')
ax.legend(fontsize=7)
ax.set_title("Boundary Profile (Row Center)")
ax.set_ylim([-10, 265])

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_boundary_extraction.png", dpi=150, bbox_inches='tight')
plt.close()
print("边界提取已保存")

# ============================================================
# 7.5 区域填充
# ============================================================
print("=== 7.5 区域填充 ===")

# 手动实现区域填充
def region_fill(img, seed_point, kernel):
    """从种子点开始迭代填充区域"""
    h, w = img.shape
    complement = cv2.bitwise_not(img)
    X = np.zeros((h, w), dtype=np.uint8)
    X[seed_point[1], seed_point[0]] = 255
    prev = np.zeros((h, w), dtype=np.uint8)
    while not np.array_equal(X, prev):
        prev = X.copy()
        X = cv2.dilate(X, kernel)
        X = cv2.bitwise_and(X, complement)
    return cv2.bitwise_or(X, img)

# 创建带孔洞的演示图像
demo_holes = np.zeros((200, 200), dtype=np.uint8)
cv2.circle(demo_holes, (100, 100), 80, 255, 3)
cv2.circle(demo_holes, (100, 100), 40, 0, -1)  # 内部孔洞

filled = region_fill(demo_holes, (100, 100), kernel_rect_3)

# 形态学重建填充
seed = np.zeros_like(demo_holes)
seed[100-30:100+30, 100-30:100+30] = 255
mask = demo_holes

fig, axes = plt.subplots(2, 3, figsize=(14, 9))

axes[0, 0].imshow(demo_holes, cmap='gray')
axes[0, 0].set_title("Image with Holes")
axes[0, 0].axis('off')

axes[0, 1].imshow(filled, cmap='gray')
axes[0, 1].set_title("After Region Filling")
axes[0, 1].axis('off')

# 在真实二值图像上演示
# 使用闭运算填充小孔
filled_real = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel_ellipse_7)

axes[1, 0].imshow(binary, cmap='gray')
axes[1, 0].set_title("Original Binary\n(with small holes)")
axes[1, 0].axis('off')

axes[1, 1].imshow(filled_real, cmap='gray')
axes[1, 1].set_title("After Closing\n(holes filled)")
axes[1, 1].axis('off')

# 差分图
diff_fill = cv2.absdiff(filled_real, binary)
axes[1, 2].imshow(diff_fill, cmap='gray')
axes[1, 2].set_title("Filled Regions\n(difference map)")
axes[1, 2].axis('off')

# 填充过程演示
fill_steps = []
X_step = np.zeros_like(demo_holes)
X_step[100, 100] = 255
comp = cv2.bitwise_not(demo_holes)
for step in range(4):
    X_step = cv2.dilate(X_step, kernel_rect_3)
    X_step = cv2.bitwise_and(X_step, comp)
    fill_steps.append(X_step.copy())

for i, step_img in enumerate(fill_steps):
    axes[0, 2 + (i % 1)].imshow(step_img, cmap='gray')
    axes[0, 2 + (i % 1)].set_title(f"Fill Step {i+1}")
    axes[0, 2 + (i % 1)].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp5_region_filling.png", dpi=150, bbox_inches='tight')
plt.close()
print("区域填充已保存")

# ============================================================
# 7.6 骨架提取
# ============================================================
print("=== 7.6 骨架提取 ===")

def skeletonize(img):
    """Zhang-Suen 细化算法变体"""
    skeleton = np.zeros(img.shape, np.uint8)
    element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    while True:
        eroded = cv2.erode(img, element)
        temp = cv2.dilate(eroded, element)
        temp = cv2.subtract(img, temp)
        skeleton = cv2.bitwise_or(skeleton, temp)
        img = eroded.copy()
        if cv2.countNonZero(img) == 0:
            break
    return skeleton

# OpenCV 骨架提取
def skeletonize_opencv(img):
    size = img.shape
    skel = np.zeros(size, np.uint8)
    element = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    while True:
        eroded = cv2.erode(img, element)
        dilated = cv2.dilate(eroded, element)
        temp = cv2.subtract(img, dilated)
        skel = cv2.bitwise_or(skel, temp)
        img = eroded.copy()
        if cv2.countNonZero(img) == 0:
            break
    return skel

# 创建简单的演示形状
demo_shapes = np.zeros((200, 200), dtype=np.uint8)
cv2.rectangle(demo_shapes, (40, 60), (160, 140), 255, -1)
cv2.circle(demo_shapes, (100, 100), 30, 0, -1)

skeleton_shapes = skeletonize_opencv(demo_shapes)

# 对真实二值图像提取骨架
skeleton_real = skeletonize_opencv(binary)

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

axes[0, 0].imshow(demo_shapes, cmap='gray')
axes[0, 0].set_title("Demo Shape")
axes[0, 0].axis('off')

axes[0, 1].imshow(skeleton_shapes, cmap='gray')
axes[0, 1].set_title("Skeleton")
axes[0, 1].axis('off')

axes[0, 2].imshow(binary, cmap='gray')
axes[0, 2].set_title("Binary Image")
axes[0, 2].axis('off')

axes[0, 3].imshow(skeleton_real, cmap='gray')
axes[0, 3].set_title("Skeleton (Morphological)")
axes[0, 3].axis('off')

# 细化
thinned = cv2.ximgproc.thinning(binary) if hasattr(cv2, 'ximgproc') else skeleton_real

axes[1, 0].imshow(skeleton_real, cmap='gray')
axes[1, 0].set_title("Morphological Skeleton")
axes[1, 0].axis('off')

# 叠加显示
overlay = cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR)
overlay[:,:,2] = cv2.add(overlay[:,:,2], skeleton_real)
axes[1, 1].imshow(cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB))
axes[1, 1].set_title("Skeleton Overlay\n(Red = Skeleton)")
axes[1, 1].axis('off')

# 骨架长度统计
skel_pixels = cv2.countNonZero(skeleton_real)
total_pixels = cv2.countNonZero(binary)
axes[1, 2].text(0.5, 0.5,
    f"Skeleton Statistics\n\n"
    f"Skeleton Pixels: {skel_pixels}\n"
    f"Object Pixels:   {total_pixels}\n"
    f"Ratio:           {skel_pixels/total_pixels:.4f}\n\n"
    f"The skeleton represents\n"
    f"the medial axis of the\n"
    f"object, reducing it to\n"
    f"a 1-pixel wide line.",
    ha='center', va='center', transform=axes[1, 2].transAxes, fontsize=9)
axes[1, 2].axis('off')

# Top-hat 和 Black-hat
tophat = cv2.morphologyEx(img_gray_s, cv2.MORPH_TOPHAT, kernel_ellipse_7)
blackhat = cv2.morphologyEx(img_gray_s, cv2.MORPH_BLACKHAT, kernel_ellipse_7)

axes[1, 3].imshow(tophat, cmap='gray')
axes[1, 3].set_title("Top-Hat Transform\n(bright features)")
axes[1, 3].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp6_skeleton.png", dpi=150, bbox_inches='tight')
plt.close()
print("骨架提取已保存")

# ============================================================
# 7.7 形态学高级操作综合
# ============================================================
print("=== 7.7 形态学高级操作 ===")

# 顶帽/底帽变换
tophat = cv2.morphologyEx(img_gray_s, cv2.MORPH_TOPHAT, kernel_ellipse_7)
blackhat = cv2.morphologyEx(img_gray_s, cv2.MORPH_BLACKHAT, kernel_ellipse_7)
tophat_rect = cv2.morphologyEx(img_gray_s, cv2.MORPH_TOPHAT, kernel_rect_5)
blackhat_rect = cv2.morphologyEx(img_gray_s, cv2.MORPH_BLACKHAT, kernel_rect_5)

# 形态学梯度
gradient_basic = cv2.morphologyEx(img_gray_s, cv2.MORPH_GRADIENT, kernel_rect_3)
gradient_ellipse = cv2.morphologyEx(img_gray_s, cv2.MORPH_GRADIENT, kernel_ellipse_5)

fig, axes = plt.subplots(2, 4, figsize=(18, 9))

axes[0, 0].imshow(img_gray_s, cmap='gray')
axes[0, 0].set_title("Original Grayscale")
axes[0, 0].axis('off')

axes[0, 1].imshow(tophat, cmap='gray')
axes[0, 1].set_title("Top-Hat (Ellipse 7×7)")
axes[0, 1].axis('off')

axes[0, 2].imshow(blackhat, cmap='gray')
axes[0, 2].set_title("Black-Hat (Ellipse 7×7)")
axes[0, 2].axis('off')

axes[0, 3].imshow(tophat_rect, cmap='gray')
axes[0, 3].set_title("Top-Hat (Rect 5×5)")
axes[0, 3].axis('off')

axes[1, 0].imshow(blackhat_rect, cmap='gray')
axes[1, 0].set_title("Black-Hat (Rect 5×5)")
axes[1, 0].axis('off')

axes[1, 1].imshow(gradient_basic, cmap='gray')
axes[1, 1].set_title("Gradient (Rect 3×3)")
axes[1, 1].axis('off')

axes[1, 2].imshow(gradient_ellipse, cmap='gray')
axes[1, 2].set_title("Gradient (Ellipse 5×5)")
axes[1, 2].axis('off')

# 形态学对比度增强
enhanced = cv2.add(img_gray_s, cv2.subtract(img_gray_s, cv2.morphologyEx(img_gray_s, cv2.MORPH_OPEN, kernel_rect_3)))
axes[1, 3].imshow(enhanced, cmap='gray')
axes[1, 3].set_title("Contrast Enhancement\n(Top-Hat + Original)")
axes[1, 3].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp7_advanced_morphology.png", dpi=150, bbox_inches='tight')
plt.close()
print("高级形态学操作已保存")

# ============================================================
# 7.8 交通图像去噪演示
# ============================================================
if img_jiaotong is not None:
    print("=== 7.8 形态学去噪 ===")

    opened = cv2.morphologyEx(binary_jt, cv2.MORPH_OPEN, kernel_rect_3)
    closed = cv2.morphologyEx(binary_jt, cv2.MORPH_CLOSE, kernel_rect_3)
    cleaned = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel_rect_3)

    fig, axes = plt.subplots(2, 3, figsize=(15, 10))
    axes[0, 0].imshow(binary_jt, cmap='gray')
    axes[0, 0].set_title(f"Jiaotong Binary\nPixels: {cv2.countNonZero(binary_jt)}")
    axes[0, 0].axis('off')

    axes[0, 1].imshow(opened, cmap='gray')
    axes[0, 1].set_title(f"After Opening\nPixels: {cv2.countNonZero(opened)}")
    axes[0, 1].axis('off')

    axes[0, 2].imshow(closed, cmap='gray')
    axes[0, 2].set_title(f"After Closing\nPixels: {cv2.countNonZero(closed)}")
    axes[0, 2].axis('off')

    axes[1, 0].imshow(cleaned, cmap='gray')
    axes[1, 0].set_title(f"Opening + Closing\nPixels: {cv2.countNonZero(cleaned)}")
    axes[1, 0].axis('off')

    # 去噪前后的差分
    diff_morph = cv2.absdiff(binary_jt, cleaned)
    axes[1, 1].imshow(diff_morph, cmap='gray')
    axes[1, 1].set_title(f"Difference Map\nChanged: {cv2.countNonZero(diff_morph)} pixels")
    axes[1, 1].axis('off')

    axes[1, 2].hist(binary_jt.ravel(), 50, [0, 255], alpha=0.5, label='Original')
    axes[1, 2].hist(cleaned.ravel(), 50, [0, 255], alpha=0.5, label='Cleaned')
    axes[1, 2].legend(fontsize=8)
    axes[1, 2].set_title("Pixel Distribution")
    axes[1, 2].set_xlim([0, 255])

    plt.tight_layout()
    plt.savefig(OUT_DIR + "exp8_morph_denoising.png", dpi=150, bbox_inches='tight')
    plt.close()
    print("形态学去噪已保存")

# ============================================================
# 综合对比图
# ============================================================
fig, axes = plt.subplots(3, 4, figsize=(18, 14))

results_comprehensive = [
    ("Original Binary", binary),
    ("Erosion (Ellipse 5×5)", cv2.erode(binary, kernel_ellipse_5)),
    ("Dilation (Ellipse 5×5)", cv2.dilate(binary, kernel_ellipse_5)),
    ("Opening", cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel_ellipse_5)),
    ("Closing", cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel_ellipse_5)),
    ("Boundary (iter=1)", boundary_1),
    ("Morph Gradient", morph_gradient),
    ("Skeleton", skeleton_real),
    ("Top-Hat", tophat),
    ("Black-Hat", blackhat),
    ("Open+Close (Denoised)", cv2.morphologyEx(cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel_ellipse_5), cv2.MORPH_CLOSE, kernel_ellipse_5)),
    ("Contrast Enhanced", enhanced),
]

for i, (name, img) in enumerate(results_comprehensive):
    row, col = i // 4, i % 4
    if row < 3:
        axes[row, col].imshow(img, cmap='gray')
        axes[row, col].set_title(name, fontsize=9)
        axes[row, col].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp9_comprehensive.png", dpi=150, bbox_inches='tight')
plt.close()
print("综合对比图已保存")

print("\n=== 实验七全部完成 ===")
