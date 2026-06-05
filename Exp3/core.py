# 计算单通道直方图
# [img]: 图像列表, [0]: 通道索引, None: 无掩码, [256]: 灰度级, [0, 256]: 值范围
hist = cv2.calcHist([img], [0], None, [256], [0, 256])

# 归一化直方图（用于相似性度量）
hist_norm = hist / hist.sum()

# 方法 A：OpenCV 快速实现
equalized = cv2.equalizeHist(img_gray)

# 方法 B：手动原理实现 (CDF 映射)
hist, bins = np.histogram(img.ravel(), 256, [0, 256])
cdf = hist.cumsum() # 计算累积直方图
# 归一化并映射到 [0, 255]
cdf_m = (cdf - cdf.min()) * 255 / (cdf.max() - cdf.min())
img_new = cdf_m[img].astype(np.uint8)

# 方法 C：自适应均衡化 (CLAHE) - 解决局部细节丢失
clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
clahe_img = clahe.apply(img_gray)

def histogram_matching(source, reference):
    # 1. 计算源图和参考图的 CDF
    src_hist, _ = np.histogram(source.ravel(), 256, [0, 256])
    ref_hist, _ = np.histogram(reference.ravel(), 256, [0, 256])
    src_cdf = src_hist.cumsum() / src_hist.sum()
    ref_cdf = ref_hist.cumsum() / ref_hist.sum()
    
    # 2. 构建映射表 (Lookup Table)
    mapping = np.zeros(256, dtype=np.uint8)
    j = 0
    for i in range(256):
        while j < 255 and ref_cdf[j] < src_cdf[i]:
            j += 1
        mapping[i] = j
    return mapping[source]

# 核心指标：
# Correlation: 相关性，越接近 1 越相似
# Chi-Square: 卡方检验，越小越相似
# Bhattacharyya: 巴氏距离，越小越相似（常用于评估匹配效果）

methods = {
    "相关性": cv2.HISTCMP_CORREL,
    "卡方": cv2.HISTCMP_CHISQR,
    "巴氏距离": cv2.HISTCMP_BHATTACHARYYA
}

score = cv2.compareHist(hist1, hist2, cv2.HISTCMP_BHATTACHARYYA)