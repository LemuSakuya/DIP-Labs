import cv2
import numpy as np

# 1. 正向傅里叶变换
dft = cv2.dft(np.float32(img_s), flags=cv2.DFT_COMPLEX_OUTPUT)
dft_shift = np.fft.fftshift(dft)  # 将低频分量移到中心

# 2. 提取幅度谱和相位谱
magnitude = cv2.magnitude(dft_shift[:, :, 0], dft_shift[:, :, 1])
phase = np.arctan2(dft_shift[:, :, 1], dft_shift[:, :, 0])

# 3. 核心重建：逆傅里叶变换 (IDFT)
# fshift 是经过滤波或修改后的频域矩阵
img_back = cv2.idft(np.fft.ifftshift(fshift), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)
img_back = np.clip(img_back, 0, 255).astype(np.uint8)

def create_lpf(shape, d0, filter_type='ideal', n=2):
    rows, cols = shape
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    d = np.sqrt((y - crow) ** 2 + (x - ccol) ** 2)  # 计算各点到频谱中心的距离
    
    if filter_type == 'ideal':
        mask = (d <= d0).astype(np.float32)
    elif filter_type == 'butterworth':
        mask = 1.0 / (1.0 + (d / d0) ** (2 * n))
    elif filter_type == 'gaussian':
        mask = np.exp(-(d ** 2) / (2 * (d0 ** 2)))
        
    return np.dstack([mask, mask])  # 适配 OpenCV 的双通道(实部/虚部)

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

def homomorphic_filter(img_gray, gamma_h=2.0, gamma_l=0.5, c=1.0, d0=30):
    # 1. 空间域取对数，分离照射分量和反射分量
    img_log = np.log1p(img_gray.astype(np.float64))
    
    # 2. 正向傅里叶变换
    dft = cv2.dft(img_log.astype(np.float32), flags=cv2.DFT_COMPLEX_OUTPUT)
    dft_shift = np.fft.fftshift(dft)

    # 3. 构造同态滤波器掩膜（本质是提升高频、衰减低频的特殊高通）
    rows, cols = img_gray.shape
    crow, ccol = rows // 2, cols // 2
    y, x = np.ogrid[:rows, :cols]
    d = np.sqrt((y - crow) ** 2 + (x - ccol) ** 2)
    h = (gamma_h - gamma_l) * (1 - np.exp(-c * (d ** 2) / (d0 ** 2))) + gamma_l

    # 4. 频域滤波并反变换回来
    filtered = dft_shift * np.dstack([h.astype(np.float32), h.astype(np.float32)])
    result = cv2.idft(np.fft.ifftshift(filtered), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)
    
    # 5. 指数还原
    result = np.expm1(result)
    return np.clip(result, 0, 255).astype(np.uint8)

def apply_freq_filter(img_gray, filter_mask):
    # 1. 变换到频域并移到中心
    dft = cv2.dft(np.float32(img_gray), flags=cv2.DFT_COMPLEX_OUTPUT)
    dft_shift = np.fft.fftshift(dft)
    
    # 2. 核心步骤：频域相乘 (H(u,v) * F(u,v))
    filtered = dft_shift * filter_mask.astype(np.float32)
    
    # 3. 逆变换回空间域
    result = cv2.idft(np.fft.ifftshift(filtered), flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)
    return np.clip(result, 0, 255).astype(np.uint8)