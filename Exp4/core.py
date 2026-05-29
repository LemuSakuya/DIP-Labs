# 高斯噪声：模拟光照不足或电路干扰
def add_gaussian_noise(image, sigma=25):
    noise = np.random.normal(0, sigma, image.shape).astype(np.float32)
    return np.clip(image.astype(np.float32) + noise, 0, 255).astype(np.uint8)

# 椒盐噪声：模拟传输中的比特丢失
def add_salt_pepper_noise(image, prob=0.02):
    noisy = image.copy()
    # 盐噪声 (白色)
    noisy[np.random.random(image.shape) < prob] = 255
    # 椒噪声 (黑色)
    noisy[np.random.random(image.shape) < prob] = 0
    return noisy

# 均值滤波：对高斯噪声有抑制，但图像会变模糊
mean_img = cv2.blur(noisy_img, (5, 5))

# 高斯滤波：更符合权重分布，保留细节比均值好
gauss_img = cv2.GaussianBlur(noisy_img, (5, 5), sigmaX=1.5)

# 中值滤波：【重点】去除椒盐噪声最有效的方法
median_img = cv2.medianBlur(noisy_img, 5)

# Sobel 算子：计算一阶导数，提取 X/Y 方向边缘
sobel_x = cv2.Sobel(img, cv2.CV_64F, 1, 0, ksize=3)
sobel_y = cv2.Sobel(img, cv2.CV_64F, 0, 1, ksize=3)
sobel_res = cv2.convertScaleAbs(cv2.addWeighted(sobel_x, 0.5, sobel_y, 0.5, 0))

# Laplacian 算子：计算二阶导数，对噪声敏感，但提取轮廓完整
laplacian = cv2.Laplacian(img, cv2.CV_64F)
laplacian_res = cv2.convertScaleAbs(laplacian)

# Canny 边缘检测：目前最流行的综合边缘检测算法
canny_edges = cv2.Canny(img, 100, 200)

# 计算两幅图像之间的峰值信噪比
psnr_val = cv2.PSNR(original_img, filtered_img)
print(f"PSNR: {psnr_val:.2f} dB")