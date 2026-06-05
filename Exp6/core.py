import cv2
import numpy as np

# 1. BGR 转换至各主流颜色空间
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
hsv     = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)    # H(色调)∈[0,179], S,V∈[0,255]
ycbcr   = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)  # Y(亮度), Cb/Cr(色度)

# 2. 通道分离与合并
h_ch, s_ch, v_ch = cv2.split(hsv)
hsv_merged = cv2.merge([h_ch, s_ch, v_ch])

# 方法一：HSV 空间对 V(亮度) 通道均衡化
h, s, v = cv2.split(hsv)
v_eq = cv2.equalizeHist(v)
hsv_eq_bgr = cv2.cvtColor(cv2.merge([h, s, v_eq]), cv2.COLOR_HSV2BGR)

# 方法二：YCbCr 空间对 Y(亮度) 通道均衡化
y, cb, cr = cv2.split(ycbcr)
y_eq = cv2.equalizeHist(y)
ycbcr_eq_bgr = cv2.cvtColor(cv2.merge([y_eq, cb, cr]), cv2.COLOR_YCrCb2BGR)

# 方法三：使用 CLAHE 提升暗部细节（同样在 V 通道）
clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
v_clahe = clahe.apply(v)
hsv_clahe_bgr = cv2.cvtColor(cv2.merge([h, s, v_clahe]), cv2.COLOR_HSV2BGR)

# 提取蓝色区域
lower_blue = np.array([90, 20, 20])
upper_blue = np.array([140, 255, 255])
mask_blue = cv2.inRange(hsv, lower_blue, upper_blue) # 生成二值掩膜

# 提取绿色区域
lower_green = np.array([30, 20, 20])
upper_green = np.array([85, 255, 255])
mask_green = cv2.inRange(hsv, lower_green, upper_green)

# 利用掩膜提取原图色彩区域
segmented_blue = cv2.bitwise_and(img_bgr, img_bgr, mask=mask_blue)

def kmeans_segmentation(img_bgr, k=3):
    # 将图像展平为 (像素点数, 3) 的二维矩阵
    pixels = img_bgr.reshape(-1, 3).astype(np.float32)
    
    # 定义迭代停止条件 (最大迭代100次或精度达到0.2)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
    
    # 执行 K-Means 聚类
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
    
    # 用各聚类中心颜色替换原像素
    centers = np.uint8(centers)
    segmented_pixels = centers[labels.flatten()]
    
    return segmented_pixels.reshape(img_bgr.shape)

img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

# 内置伪彩色映射（常用：JET, HOT, COOL, RAINBOW）
pseudo_jet = cv2.applyColorMap(img_gray, cv2.COLORMAP_JET)
pseudo_hot = cv2.applyColorMap(img_gray, cv2.COLORMAP_HOT)

# 1. 饱和度(S)增强 1.5 倍
hsv_sat = hsv.copy()
hsv_sat[:, :, 1] = np.clip(hsv[:, :, 1].astype(np.float32) * 1.5, 0, 255).astype(np.uint8)
img_sat_enhanced = cv2.cvtColor(hsv_sat, cv2.COLOR_HSV2BGR)

# 2. 色调(H)整体偏移 30 度（由于 H 范围是 0-179，需对 180 取模防止溢出）
hsv_hue = hsv.copy()
hsv_hue[:, :, 0] = (hsv[:, :, 0].astype(np.int32) + 30) % 180
img_hue_shifted = cv2.cvtColor(hsv_hue.astype(np.uint8), cv2.COLOR_HSV2BGR)

# 3. 亮度(V)的 Gamma 校正（非线性调光，γ < 1 提亮暗部，γ > 1 压暗亮部）
gamma = 0.6
hsv_gamma = hsv.copy()
v_float = hsv[:, :, 2].astype(np.float32) / 255.0
v_gamma = np.power(v_float, gamma) * 255
hsv_gamma[:, :, 2] = np.clip(v_gamma, 0, 255).astype(np.uint8)
img_gamma_corrected = cv2.cvtColor(hsv_gamma, cv2.COLOR_HSV2BGR)

# 1. 椒盐噪声去除：每个通道分别执行中值滤波，然后合并（或直接对多通道应用）
median_blur = cv2.medianBlur(img_bgr, 5)

# 2. 高斯滤波（平滑降噪）
gaussian_blur = cv2.GaussianBlur(img_bgr, (5, 5), 1.5)

# 3. 双边滤波（能在平滑降噪的同时，极好地保护图像的边缘不被模糊）
bilateral_filtered = cv2.bilateralFilter(img_bgr, d=9, sigmaColor=75, sigmaSpace=75)