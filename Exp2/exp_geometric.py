"""
实验二 图像几何变换处理
包括：缩放、平移、旋转、仿射变换、透视变换
"""
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os

# 配置路径
IMG_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp2/HNNU.jpg"
OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp2/results/"
os.makedirs(OUT_DIR, exist_ok=True)

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'Heiti SC', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

# 读取图像
img = cv2.imread(IMG_PATH)
assert img is not None, "图像加载失败！"
h, w = img.shape[:2]

# 为显示方便，创建一个较小的副本
scale_display = 800 / max(h, w)
img_disp = cv2.resize(img, (int(w * scale_display), int(h * scale_display)))
img_rgb_disp = img_disp[:, :, ::-1]

print(f"图像尺寸: {w} x {h}, 显示尺寸: {img_disp.shape[1]} x {img_disp.shape[0]}")

# ============================================================
# 4.1.1 图像缩放 - 不同插值方法对比
# ============================================================
print("\n=== 4.1.1 图像缩放 ===")

def scale_image(img, scale_x, scale_y, interpolation):
    h, w = img.shape[:2]
    scaled = cv2.resize(img, (int(w * scale_x), int(h * scale_y)),
                        interpolation=interpolation)
    resized_back = cv2.resize(scaled, (w, h), interpolation=cv2.INTER_LINEAR)
    psnr = cv2.PSNR(img, resized_back)
    return scaled, psnr

scales = [(0.5, 0.5), (1.5, 1.5)]
methods = {
    "NEAREST": cv2.INTER_NEAREST,
    "BILINEAR": cv2.INTER_LINEAR,
    "BICUBIC": cv2.INTER_CUBIC
}

fig, axes = plt.subplots(2, 3, figsize=(15, 10))
for i, (scale_x, scale_y) in enumerate(scales):
    for j, (name, method) in enumerate(methods.items()):
        scaled_img, psnr = scale_image(img_disp, scale_x, scale_y, method)
        ax = axes[i, j]
        ax.imshow(cv2.cvtColor(scaled_img, cv2.COLOR_BGR2RGB))
        ax.set_title(f"{name}\nScale=({scale_x},{scale_y}) PSNR={psnr:.2f}dB")
        ax.axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp1_scaling.png", dpi=150, bbox_inches='tight')
plt.close()
print("缩放结果已保存")

# ============================================================
# 4.1.2 图像平移 - 不同边界模式对比
# ============================================================
print("\n=== 4.1.2 图像平移 ===")

def translate_image(img, tx, ty, border_mode=cv2.BORDER_CONSTANT):
    h, w = img.shape[:2]
    M = np.float32([[1, 0, tx], [0, 1, ty]])
    translated = cv2.warpAffine(img, M, (w, h),
                                flags=cv2.INTER_LINEAR,
                                borderMode=border_mode,
                                borderValue=(0, 0, 0))
    return translated

translations = [(300, 250), (-250, 380)]
border_modes = {
    "CONSTANT": cv2.BORDER_CONSTANT,
    "REFLECT": cv2.BORDER_REFLECT_101,
    "REPLICATE": cv2.BORDER_REPLICATE
}

fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for i, (tx, ty) in enumerate(translations):
    for j, (name, mode) in enumerate(border_modes.items()):
        translated_img = translate_image(img_rgb_disp, tx, ty, mode)
        ax = axes[i, j]
        ax.imshow(translated_img)
        ax.set_title(f"Translation({tx},{ty})\nBorder: {name}")
        ax.axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp2_translation.png", dpi=150, bbox_inches='tight')
plt.close()
print("平移结果已保存")

# ============================================================
# 4.1.3 图像旋转 - 不同角度和插值方法
# ============================================================
print("\n=== 4.1.3 图像旋转 ===")

def rotate_image(img, angle, center=None, scale=1.0, interpolation=cv2.INTER_LINEAR):
    h, w = img.shape[:2]
    if center is None:
        center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, scale)
    cos = np.abs(M[0, 0])
    sin = np.abs(M[0, 1])
    new_w = int((h * sin) + (w * cos))
    new_h = int((h * cos) + (w * sin))
    M[0, 2] += (new_w - w) // 2
    M[1, 2] += (new_h - h) // 2
    rotated = cv2.warpAffine(img, M, (new_w, new_h),
                             flags=interpolation,
                             borderMode=cv2.BORDER_REFLECT_101)
    return rotated, M

# (a) 不同角度和插值方法
angles = [30, 45]
interpolations = {
    "NEAREST": cv2.INTER_NEAREST,
    "BILINEAR": cv2.INTER_LINEAR,
    "BICUBIC": cv2.INTER_CUBIC
}

fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for i, angle in enumerate(angles):
    for j, (name, interp) in enumerate(interpolations.items()):
        rotated_img, _ = rotate_image(img_disp, angle, interpolation=interp)
        ax = axes[i, j]
        ax.imshow(cv2.cvtColor(rotated_img, cv2.COLOR_BGR2RGB))
        ax.set_title(f"Rotation {angle}°\nInterpolation: {name}")
        ax.axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_rotation.png", dpi=150, bbox_inches='tight')
plt.close()
print("旋转结果已保存")

# (b) 特殊旋转：以不同中心旋转 + 旋转+缩放组合
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

# 以图像中心旋转
rotated_center, _ = rotate_image(img_rgb_disp, 30, scale=1.0)
axes[0].imshow(cv2.cvtColor(rotated_center, cv2.COLOR_BGR2RGB))
axes[0].set_title("Center Rotation 30°")
axes[0].axis('off')

# 以左上角(0,0)为旋转中心
rotated_corner, _ = rotate_image(img_rgb_disp, 30, center=(0, 0))
axes[1].imshow(cv2.cvtColor(rotated_corner, cv2.COLOR_BGR2RGB))
axes[1].set_title("Corner(0,0) Rotation 30°")
axes[1].axis('off')

# 旋转45°并缩小50%
rotated_scaled, _ = rotate_image(img_rgb_disp, 45, scale=0.5)
axes[2].imshow(cv2.cvtColor(rotated_scaled, cv2.COLOR_BGR2RGB))
axes[2].set_title("Rotation 45° + Scale 0.5")
axes[2].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp3_rotation_special.png", dpi=150, bbox_inches='tight')
plt.close()
print("特殊旋转结果已保存")

# 验证旋转坐标映射
theta = np.radians(30)
x_orig, y_orig = 100, 50
c_x, c_y = 30, 20
x_new = np.cos(theta)*(x_orig - c_x) - np.sin(theta)*(y_orig - c_y) + c_x
y_new = np.sin(theta)*(x_orig - c_x) + np.cos(theta)*(y_orig - c_y) + c_y
print(f"坐标映射验证: 原坐标({x_orig},{y_orig}) → 新坐标({x_new:.1f},{y_new:.1f})")

# ============================================================
# 4.1.4 仿射变换
# ============================================================
print("\n=== 4.1.4 仿射变换 ===")

src_pts = np.float32([[50, 50], [200, 50], [50, 200]])
dst_pts = np.float32([[70, 100], [220, 80], [150, 250]])
M_affine = cv2.getAffineTransform(src_pts, dst_pts)
print("仿射变换矩阵:\n", M_affine)

interp_methods = [
    ("NEAREST", cv2.INTER_NEAREST),
    ("BILINEAR", cv2.INTER_LINEAR),
    ("BICUBIC", cv2.INTER_CUBIC)
]

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
for i, (name, method) in enumerate(interp_methods):
    warped = cv2.warpAffine(img_rgb_disp, M_affine, (img_disp.shape[1], img_disp.shape[0]),
                            flags=method, borderMode=cv2.BORDER_REFLECT_101)
    axes[i].imshow(warped)
    axes[i].plot(dst_pts[:, 0], dst_pts[:, 1], 'ro')
    axes[i].set_title(f"Affine - {name}")
    axes[i].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp4_affine.png", dpi=150, bbox_inches='tight')
plt.close()
print("仿射变换结果已保存")

# ============================================================
# 4.1.5 透视变换
# ============================================================
print("\n=== 4.1.5 透视变换 ===")

# 定义源点（模拟拍摄倾斜的矩形）和目标点
src_pts_persp = np.float32([[100, 80], [700, 120], [80, 450], [720, 420]])
dst_pts_persp = np.float32([[0, 0], [img_disp.shape[1] - 1, 0],
                             [0, img_disp.shape[0] - 1],
                             [img_disp.shape[1] - 1, img_disp.shape[0] - 1]])

M_persp = cv2.getPerspectiveTransform(src_pts_persp, dst_pts_persp)
print("透视变换矩阵:\n", M_persp)

warped_persp = cv2.warpPerspective(img_rgb_disp, M_persp,
                                    (img_disp.shape[1], img_disp.shape[0]))

fig, axes = plt.subplots(1, 2, figsize=(12, 6))
axes[0].imshow(img_rgb_disp)
axes[0].scatter(src_pts_persp[:, 0], src_pts_persp[:, 1], c='red', s=30)
axes[0].set_title("Original with Source Points")
axes[0].axis('off')

axes[1].imshow(warped_persp)
axes[1].set_title("Perspective Corrected")
axes[1].axis('off')

plt.tight_layout()
plt.savefig(OUT_DIR + "exp5_perspective.png", dpi=150, bbox_inches='tight')
plt.close()
print("透视变换结果已保存")

print("\n=== 几何变换实验全部完成 ===")
