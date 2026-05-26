# 1. 缩放 (Scaling)
# interpolation 可选: cv2.INTER_NEAREST, cv2.INTER_LINEAR, cv2.INTER_CUBIC
res = cv2.resize(img, (int(w * scale_x), int(h * scale_y)), interpolation=cv2.INTER_LINEAR)

# 2. 平移 (Translation)
M_trans = np.float32([[1, 0, tx], [0, 1, ty]])
translated = cv2.warpAffine(img, M_trans, (w, h), borderMode=cv2.BORDER_REFLECT_101)

# 3. 旋转 (Rotation)
# getRotationMatrix2D(中心, 角度, 缩放)
M_rot = cv2.getRotationMatrix2D((w//2, h//2), angle, scale=1.0)
rotated = cv2.warpAffine(img, M_rot, (w, h))

# 4. 仿射变换 (Affine - 3点对应)
M_affine = cv2.getAffineTransform(src_pts, dst_pts)
warped_affine = cv2.warpAffine(img, M_affine, (w, h))

# 5. 透视变换 (Perspective - 4点对应)
M_persp = cv2.getPerspectiveTransform(src_pts_4, dst_pts_4)
warped_persp = cv2.warpPerspective(img, M_persp, (w, h))

# 1. 线性变换: s = a*r + b (对比度与亮度调节)
linear = np.clip(a * img.astype(np.float32) + b, 0, 255).astype(np.uint8)

# 2. 对数变换: s = c*log(1+r) (扩展暗部细节)
log_img = np.uint8(np.clip(c * np.log1p(img / 255.0) * 255, 0, 255))

# 3. 幂律变换 (Gamma校正): s = c * r^γ
gamma_img = np.uint8(np.power(img / 255.0, gamma) * 255)

# 4. 分段线性变换 (Contrast Stretching)
# 利用 LUT (查找表) 提高运行效率
def piecewise_lut(points):
    lut = np.zeros(256, dtype=np.uint8)
    for i in range(len(points) - 1):
        x1, y1 = points[i]; x2, y2 = points[i+1]
        k = (y2 - y1) / (x2 - x1)
        for x in range(x1, x2 + 1):
            lut[x] = np.clip(y1 + k * (x - x1), 0, 255)
    return lut
res = cv2.LUT(img, piecewise_lut(points))

# 1. 局部自适应伽马校正 (根据分块均值动态调整 γ)
# 核心思想: 均值越低(暗), γ 越小(增强程度越大)
gamma = gamma_min + (gamma_max - gamma_min) * (1 - local_mean)
corrected = np.power(block / 255.0, gamma) * 255

# 2. YUV 空间色彩保持增强 (避免 RGB 直接增强导致的色彩失真)
yuv = cv2.cvtColor(color_img, cv2.COLOR_BGR2YUV)
yuv[:,:,0] = ... # 仅对亮度通道 Y 进行灰度变换
result = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)