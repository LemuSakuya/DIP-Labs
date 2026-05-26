"""
生成实验报告 docx 文件
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp1/"

doc = Document()

# ── 页面设置 ──
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(11)

# ── 标题 ──
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("湖南师范大学信息科学与工程学院实验中心")
run.bold = True
run.font.size = Pt(14)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run("课 程 实 验 报 告")
run.bold = True
run.font.size = Pt(16)

doc.add_paragraph()

# ── 信息表 ──
info_data = [
    ["专  业", "", "年级", "", "班", "", "学号", ""],
    ["姓  名", "", "指导老师", "", "实验日期", "2026年  月  日"],
    ["实验项目", "实验一 OpenCV-Python 配置与图像/视频读写操作基础"],
]

for row in info_data:
    p = doc.add_paragraph()
    p.add_run(row[0]).bold = True
    for i, cell in enumerate(row[1:]):
        if i % 2 == 0:
            p.add_run(f"  {cell}  ")
        else:
            p.add_run(f"  {cell}  ")

doc.add_paragraph()

# ── 辅助函数 ──
def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = '黑体'
    return h

def add_code(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    run.font.name = 'Courier New'
    run.font.size = Pt(8)
    return p

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 一、实验目的和内容
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
add_heading("一、实验目的和内容、基本要求", level=1)

add_heading("1.1 实验目的", level=2)
doc.add_paragraph(
    "了解 OpenCV 库的基础知识，包括安装、主要模块和应用场景。"
    "理解图像处理的基础概念，如图像的表示、颜色模型、通道、图像文件类型、坐标系和通道顺序。"
    "掌握如何在 Python 中访问和操作 OpenCV 中的像素，以及在不同颜色空间中的处理方法。"
)

add_heading("1.2 实验内容", level=2)
contents = [
    "1. 熟悉 Python 语言编程环境，了解图像类别和格式，及图像操作的相关函数。",
    "2. 读取并显示一幅 .jpg 格式的图像，并将新图像存储成 .bmp, .png 格式并显示出来。",
    "3. 读取一幅 RGB 彩色图像，在同一窗口输出原图像及 R, G, B 三个分量图像。",
    "4. 读取一幅 RGB 彩色图像，将其转换为灰度图像保存为 .jpg 格式，并在同一窗口显示原图像与灰度图像。",
    "5. 将实验4中得到的灰度图像进行翻转操作（反转），同一窗口显示灰度图像及反转操作得到的图像。",
    "6. 读取两幅图像，进行加、减、乘、除运算，并显示原图像与运算结果。",
    "7. 读取并保存视频（.mp4 格式）。",
]
for c in contents:
    doc.add_paragraph(c, style='List Number')

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 二、实验环境
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
add_heading("二、实验环境", level=1)
p = doc.add_paragraph()
p.add_run("操作系统（macOS）  ").bold = True
p.add_run("开发环境（VS Code + Python 3.13 + OpenCV 4.13）")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 三、实验流程图
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
add_heading("三、实验框图（流程图）", level=1)
doc.add_paragraph(
    "数字图像处理基本流程：\n"
    "读取图像（cv2.imread）→ 图像处理（通道分离/灰度转换/反转/算术运算等）→ "
    "显示/保存结果（cv2.imshow / cv2.imwrite / plt.savefig）"
)

doc.add_paragraph(
    "视频处理基本流程：\n"
    "打开视频（cv2.VideoCapture）→ 逐帧读取 → 帧处理（灰度转换）→ "
    "写入新视频（cv2.VideoWriter）→ 释放资源"
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 四、实验基本原理及源程序
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
add_heading("四、实验基本原理（源程序）", level=1)

# -- 实验2 --
add_heading("实验2: 图像格式转换", level=2)
add_code("""import cv2
img = cv2.imread("HNNU.jpg")
print(f"图像尺寸: {img.shape}, 像素总数: {img.size}, 数据类型: {img.dtype}")
cv2.imwrite("HNNU_copy.bmp", img)
cv2.imwrite("HNNU_copy.png", img)""")

# -- 实验3 --
add_heading("实验3: RGB 通道分离", level=2)
doc.add_paragraph(
    "原理: 彩色图像在 OpenCV 中以 BGR 三通道存储，使用 cv2.split() 可将图像分为 "
    "B、G、R 三个单通道。为显示单通道效果，将其他两通道置零后合并即可得到纯色通道图像。"
)
add_code("""import cv2, numpy as np
img = cv2.imread("HNNU.jpg")
b, g, r = cv2.split(img)
zeros = np.zeros_like(b)
r_channel = cv2.merge([zeros, zeros, r])  # 红色通道
g_channel = cv2.merge([zeros, g, zeros])  # 绿色通道
b_channel = cv2.merge([b, zeros, zeros])  # 蓝色通道""")

# -- 实验4 --
add_heading("实验4: RGB 转灰度图像", level=2)
doc.add_paragraph(
    "原理: 灰度转换使用加权平均法，OpenCV 的 cv2.cvtColor() 使用公式：\n"
    "Gray = 0.299×R + 0.587×G + 0.114×B\n"
    "该公式考虑了人眼对不同颜色的敏感度差异。"
)
add_code("""gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
cv2.imwrite("HNNU_gray.jpg", gray)
print(f"灰度图像尺寸: {gray.shape}")""")

# -- 实验5 --
add_heading("实验5: 灰度图像反转", level=2)
doc.add_paragraph(
    "原理: 灰度反转即对每个像素值取反：output = 255 - input。"
    "8位灰度图像的像素值范围为 [0, 255]，反转后亮变暗、暗变亮，类似照片底片效果。"
)
add_code("""gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
inverted = 255 - gray""")

# -- 实验6 --
add_heading("实验6: 图像算术运算", level=2)
doc.add_paragraph(
    "原理: 图像算术运算是对两幅图像对应像素的逐点运算。"
    "加法可用于图像融合（cv2.add 使用饱和运算，超过255则截断为255）；"
    "减法用于检测图像差异；乘法用于增强对比度或掩膜操作；"
    "除法用于归一化或校正光照。使用 float32 防止计算溢出。"
)
add_code("""img1_f = img1.astype(np.float32)
img2_f = img2.astype(np.float32)
add_r = cv2.convertScaleAbs(cv2.add(img1_f, img2_f))
sub_r = cv2.convertScaleAbs(cv2.subtract(img1_f, img2_f))
mul_r = cv2.convertScaleAbs(cv2.multiply(img1_f, img2_f))
div_r = cv2.convertScaleAbs(cv2.divide(img1_f + 1.0, img2_f + 1.0))""")

# -- 实验7 --
add_heading("实验7: 视频读写", level=2)
doc.add_paragraph(
    "原理: 视频本质上是一系列连续图像的序列。"
    "使用 cv2.VideoCapture 读取视频文件，逐帧获取图像进行处理，"
    "再通过 cv2.VideoWriter 将处理后的帧重新编码为视频文件。"
    "FPS（每秒帧数）决定了视频的播放速度。"
)
add_code("""capture = cv2.VideoCapture("DIP_shipin.mp4")
fps = int(capture.get(cv2.CAP_PROP_FPS))
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter("output.mp4", fourcc, fps, (w, h), False)
while capture.isOpened():
    ret, frame = capture.read()
    if not ret: break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    out.write(gray)
capture.release(); out.release()""")

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 五、实验数据、分析与实验结果
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
add_heading("五、实验数据、分析与实验结果", level=1)

add_heading("5.1 原始图像/视频属性", level=2)
table = doc.add_table(rows=4, cols=3, style='Table Grid')
table.alignment = WD_TABLE_ALIGNMENT.CENTER
headers = ['属性', '图像 (HNNU.jpg)', '视频 (DIP_shipin.mp4)']
for i, h in enumerate(headers):
    cell = table.rows[0].cells[i]
    cell.text = h
    for p in cell.paragraphs:
        for run in p.runs:
            run.bold = True

data = [
    ['尺寸/分辨率', '6002 × 4001 像素', '1920 × 1080 像素'],
    ['通道/帧数', '3 通道 (BGR)', '1096 帧, 25 FPS'],
    ['文件大小', '约 6.5 MB (JPG压缩)', '约 54 MB (MP4压缩)'],
]
for r, row_data in enumerate(data):
    for c, val in enumerate(row_data):
        table.rows[r+1].cells[c].text = val

doc.add_paragraph()

add_heading("5.2 实验结果", level=2)

results = [
    ("实验2: 图像格式转换",
     "成功将 JPG 图像转换为 BMP (69MB, 无压缩) 和 PNG (40MB, 无损压缩) 格式。"
     "BMP 文件最大，PNG 次之，JPG 最小，体现了不同压缩方式的差异。"),
    ("实验3: RGB 通道分离",
     "成功分离并显示了 R、G、B 三个通道图像。各通道图像以对应的颜色分量显示，"
     "亮度反映了该通道在原始图像中的强度分布。"),
    ("实验4: RGB 转灰度",
     "成功将彩色图像转换为灰度图像。灰度图像每个像素仅存一个强度值，"
     "尺寸由 (4001, 6002, 3) 变为 (4001, 6002)，数据量减少为 1/3。"),
    ("实验5: 灰度反转",
     "成功完成灰度反转操作。原图中较暗的区域在反转图中变亮，"
     "较亮的区域变暗，呈现出底片效果。"),
    ("实验6: 图像算术运算",
     "成功完成加、减、乘、除四种运算。加法使图像变亮（接近白色），"
     "减法突出两幅图像的差异，乘法增强了边缘对比，除法结果整体偏暗。"),
    ("实验7: 视频读写",
     "成功读取 1096 帧视频（1920×1080, 25FPS），转换为灰度并保存为新视频（25MB）。"
     "灰度视频文件更小，因为每个像素只需一个通道的数据。"),
]

for title, desc in results:
    p = doc.add_paragraph()
    run = p.add_run(title)
    run.bold = True
    doc.add_paragraph(desc)

# 插入结果图片
add_heading("5.3 实验结果截图", level=2)

image_files = [
    ("exp2_result_preview.png", "图1 实验2: 图像格式转换 - 原图预览"),
    ("exp3_result.png", "图2 实验3: RGB通道分离结果"),
    ("exp4_result.png", "图3 实验4: 原图与灰度图像对比"),
    ("exp5_result.png", "图4 实验5: 灰度图像与反转图像对比"),
    ("exp6_result.png", "图5 实验6: 图像算术运算结果"),
]

for filename, caption in image_files:
    filepath = os.path.join(OUT_DIR, filename)
    if os.path.exists(filepath):
        doc.add_paragraph(caption)
        doc.add_picture(filepath, width=Inches(5.5))
        last_paragraph = doc.paragraphs[-1]
        last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# 六、总结与心得体会
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
add_heading("六、总结、心得体会", level=1)

doc.add_paragraph(
    "通过本次实验，我对 OpenCV 库有了全面的了解，掌握了以下知识和技能："
)
summaries = [
    "理解了数字图像的基本概念，包括图像的矩阵表示、颜色模型（BGR/RGB）、"
    "通道顺序、坐标系等基础知识，认识到 OpenCV 使用 BGR 格式与 Matplotlib 的 RGB 格式的区别。",

    "掌握了 OpenCV 的基本图像操作：读取（cv2.imread）、显示（cv2.imshow/plt.imshow）、"
    "保存（cv2.imwrite）、通道分离与合并（cv2.split/cv2.merge）、颜色空间转换（cv2.cvtColor）。",

    "理解了不同图像文件格式的区别：BMP 无压缩（文件最大），PNG 无损压缩（中等大小），"
    "JPG 有损压缩（文件最小），在实际应用中需要根据需求选择合适的格式。",

    "灰度图像每个像素仅需一个字节存储强度值，数据量是彩色图像的 1/3。"
    "彩色图像包含更丰富的视觉信息，但在很多图像处理任务中（如边缘检测、特征提取），"
    "灰度图像已足够使用且处理效率更高。",

    "掌握了视频的本质——图像序列，学会了使用 cv2.VideoCapture 和 cv2.VideoWriter "
    "进行视频读写操作，理解了 FPS 对视频流畅度的影响。",

    "图像算术运算在图像融合、差异检测、图像增强等领域有广泛应用，"
    "运算时需要注意数据类型转换以防止溢出。",
]
for s in summaries:
    doc.add_paragraph(s)

doc.add_paragraph(
    "实验中遇到的问题及解决：\n"
    "1. 实验图像分辨率高（6002×4001），直接显示时会超出屏幕范围，通过等比例缩放解决。\n"
    "2. Matplotlib 默认以 RGB 顺序显示图像，而 OpenCV 读取的是 BGR 顺序，"
    "需要注意颜色通道顺序的转换（img[:, :, ::-1]），否则图像颜色会显示错误。\n"
    "3. 图像算术运算时使用 uint8 容易溢出，应先将图像转为 float32 类型。"
)

# ── 保存 ──
output_path = os.path.join(OUT_DIR, "实验一_实验报告.docx")
doc.save(output_path)
print(f"实验报告已生成: {output_path}")
