"""
生成实验三报告 Word 文档
实验三 图像直方图处理
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp3/results/"
REPORT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp3/202430227039查宇航数字图像处理实验三.docx"

doc = Document()

section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)

style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(12)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run('湖南师范大学信息科学与工程学院实验中心')
run.font.size = Pt(16)
run.font.bold = True
run.font.name = '黑体'
run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run('数 字 图 像 处 理   课 程 实 验 报 告')
run.font.size = Pt(18)
run.font.bold = True
run.font.name = '黑体'
run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')

doc.add_paragraph()

info_table = doc.add_table(rows=5, cols=6)
info_table.style = 'Table Grid'
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER

info_data = [
    ['记分', '', '人工智能', '专业', '2024', '年级 1 班'],
    ['学号', '202430227039', '姓名', '查宇航', '', ''],
    ['指导老师', '王润民', '实验日期', '2026 年 5 月  日', '', ''],
    ['实验项目名称', '图像直方图处理', '', '', '', ''],
    ['', '', '', '', '', ''],
]
for i, row_data in enumerate(info_data):
    for j, cell_text in enumerate(row_data):
        info_table.rows[i].cells[j].text = cell_text

doc.add_paragraph()

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    return h

def add_para(text, bold=False, indent=False):
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    run = p.add_run(text)
    run.font.size = Pt(12)
    run.font.name = '宋体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    if bold:
        run.font.bold = True
    return p

def add_code_block(code_text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    run = p.add_run(code_text)
    run.font.size = Pt(9)
    run.font.name = 'Courier New'
    return p

def add_image(img_name, width_inches=5.5):
    img_path = os.path.join(OUT_DIR, img_name)
    if os.path.exists(img_path):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(img_path, width=Inches(width_inches))
    else:
        add_para(f"[图片缺失: {img_name}]")

# ================================================================
# 一、实验目的和内容
# ================================================================
add_heading('实验目的和内容、基本要求', level=1)

add_heading('（1）实验目的', level=2)
add_para('1. 理解图像直方图的概念及其在图像分析中的作用，掌握直方图的统计意义。', indent=True)
add_para('2. 掌握直方图均衡化（Histogram Equalization）的原理和实现方法，包括全局均衡化和CLAHE自适应均衡化。', indent=True)
add_para('3. 学习直方图匹配（Histogram Matching）的基本方法，实现将图像直方图调整为指定目标分布。', indent=True)
add_para('4. 掌握直方图相似性度量方法（巴氏距离、卡方检验、相关系数、直方图交集），定量评估直方图差异。', indent=True)

add_heading('（2）实验内容', level=2)
add_para('1. 计算并绘制图像的RGB三通道直方图和灰度直方图。', indent=True)
add_para('2. 实现直方图均衡化（OpenCV内置函数 + 手动实现验证原理），并应用CLAHE自适应均衡化。', indent=True)
add_para('3. 实现直方图匹配，将源图像的直方图映射为参考图像的分布。', indent=True)
add_para('4. 使用多种相似性度量方法比较不同直方图之间的差异。', indent=True)

# ================================================================
# 二、实验环境
# ================================================================
add_heading('实验环境', level=1)
add_para('操作系统：macOS')
add_para('开发环境：VS Code + Python 3.13 + OpenCV 4.13')
add_para('主要依赖库：numpy, matplotlib, opencv-python')

# ================================================================
# 三、实验原理
# ================================================================
add_heading('实验基本原理', level=1)

add_heading('3.1 图像直方图', level=2)
add_para('图像直方图是图像像素灰度值的统计分布图，横轴表示灰度级（0~255），纵轴表示该灰度级出现的频率（或像素数量）。直方图反映了图像的亮度分布和对比度特征：集中分布在低灰度区表示图像偏暗，分布在高灰度区表示图像偏亮，广泛分布表示对比度较高。', indent=True)

add_heading('3.2 直方图均衡化', level=2)
add_para('直方图均衡化是一种增强图像对比度的方法，通过调整像素灰度分布，使得直方图在整个灰度范围内尽可能均匀分布。数学上，变换函数为离散CDF的归一化形式：s_k = sum(n_j/N) × (L-1)，其中n_j是灰度级的像素数，N是总像素数，L是灰度级总数。', indent=True)
add_para('CLAHE（Contrast Limited Adaptive Histogram Equalization）将图像分为多个小块，在每个块内独立做直方图均衡化，并通过裁剪限制对比度过度增强，最后使用双线性插值消除块边界伪影。', indent=True)

add_heading('3.3 直方图匹配', level=2)
add_para('直方图匹配（规定化）是将图像的直方图调整为指定的目标直方图分布。步骤为：(1)计算源图和参考图的CDF；(2)建立从源图CDF到参考图CDF的灰度映射；(3)应用映射函数得到匹配结果。', indent=True)

add_heading('3.4 直方图相似性度量', level=2)
add_para('巴氏距离范围[0,1]，越小越相似；卡方检验范围[0,∞)，越小越相似；相关系数范围[-1,1]，越大越相关；直方图交集范围[0,1]，越大越相似。', indent=True)

# ================================================================
# 四、实验源程序
# ================================================================
add_heading('实验源程序', level=1)
add_heading('实验三源程序 (exp_histogram.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp3/exp_histogram.py', 'r') as f:
    code = f.read()
add_code_block(code[:3000] + "\n... (完整代码见 exp_histogram.py)")

# ================================================================
# 五、实验数据、分析与实验结果
# ================================================================
add_heading('实验数据、分析与实验结果', level=1)

add_heading('5.1 实验数据', level=2)
data_table = doc.add_table(rows=3, cols=4)
data_table.style = 'Table Grid'
data_table.alignment = WD_TABLE_ALIGNMENT.CENTER
data_headers = ['属性', 'HNNU.jpg', 'reference_image.jpeg', '']
data_content = [
    ['尺寸/分辨率', '6002 × 4001 像素', '根据实际图像', ''],
    ['通道', '3 通道 (BGR)', '3 通道 (BGR)', ''],
]
for j, h in enumerate(data_headers):
    data_table.rows[0].cells[j].text = h
for i, row_data in enumerate(data_content):
    for j, cell_text in enumerate(row_data):
        data_table.rows[i + 1].cells[j].text = cell_text

doc.add_paragraph()

add_heading('5.2 实验结果', level=2)

add_para('（1）RGB通道直方图（图1）', bold=True)
add_para('本实验计算并绘制了原始图像、R/G/B分量图像及对应的直方图。从RGB三通道直方图对比可以看出，各通道的灰度分布有所差异，反映了图像在不同颜色成分上的亮度分布特征。灰度直方图整体反映了图像的明暗分布。')
add_image('exp1_histogram_channels.png', 5.5)

add_para('（2）直方图均衡化（图2）', bold=True)
add_para('对比了OpenCV内置equalizeHist()、手动实现均衡化、CLAHE自适应均衡化三种方法。OpenCV与手动实现结果一致，验证了均衡化原理（CDF映射）。CLAHE在增强局部对比度的同时避免了过度增强，效果更加自然。从变换前后的直方图和CDF曲线可以清晰看出，均衡化后的CDF接近线性（均匀分布特征）。')
add_image('exp2_histogram_equalization.png', 5.5)

add_para('（3）直方图匹配（图3）', bold=True)
add_para('将源图像（HNNU.jpg）的直方图匹配到参考图像（reference_image.jpeg）的分布。匹配后的图像在亮度和对比度上更接近参考图像的特征。从直方图对比可以看出，匹配后的直方图形状与目标直方图基本一致。')
add_image('exp3_histogram_matching.png', 5.5)

add_para('（4）直方图相似性度量（图4）', bold=True)
add_para('使用巴氏距离、卡方检验、相关系数和直方图交集四种方法，对原图vs均衡化后、原图vs匹配后等组合进行了定量比较。为直方图相似性提供了客观的数值评估。')
add_image('exp4_similarity_metrics.png', 5.5)

add_para('（5）综合对比分析（图5）', bold=True)
add_para('将所有处理方法的结果、直方图和CDF曲线在同一张图中进行综合对比，便于直观比较各种方法的差异和特点。')
add_image('exp5_comprehensive.png', 5.5)

# ================================================================
# 六、实验分析与讨论
# ================================================================
add_heading('实验分析与讨论', level=1)

add_para('1. 直方图均衡化分析：', bold=True)
add_para('直方图均衡化通过累积分布函数（CDF）作为灰度映射函数，能够有效拉伸图像的对比度。从实验可以看出，均衡化后的直方图近似均匀分布（但并非完全均匀，因为是离散变换）。对于原本偏暗或偏亮的图像，均衡化效果尤为显著。然而，全局均衡化可能会过度增强某些区域，引入噪声，CLAHE通过分块处理和对比度限制有效解决了这一问题。', indent=True)

add_para('2. 直方图匹配分析：', bold=True)
add_para('直方图匹配本质上是在两个图像的均衡化映射之间建立对应关系。匹配效果取决于源图和目标图的内容差异——如果两者内容差异很大，即使直方图分布相似，视觉效果也可能不自然。直方图匹配适用于多图像拼接前的亮度统一等场景。', indent=True)

add_para('3. 相似性度量对比：', bold=True)
add_para('不同度量方法适用于不同场景。巴氏距离对直方图形状差异敏感，适合判断两个直方图分布是否来自同一图像。卡方检验对大bin差异惩罚更重。相关系数对线性关系敏感，但不受尺度影响。在实际应用中可根据具体需求选择合适的度量方法。', indent=True)

add_para('4. CLAHE优势：', bold=True)
add_para('相比全局均衡化，CLAHE通过分块处理（本实验中8×8块）和对比度限幅（clipLimit=2.0），在增强局部对比度的同时避免了噪声放大和过度增强的问题，是实际应用中最推荐的直方图增强方法。', indent=True)

# ================================================================
# 七、总结与心得体会
# ================================================================
add_heading('总结与心得体会', level=1)

add_para('通过本次实验，我对图像直方图处理有了全面深入的理解：')
add_para('')
add_para('1. 掌握了直方图的基本概念和计算方法。直方图作为图像灰度分布的可视化表示，是图像分析中的基础工具。通过RGB三通道直方图和灰度直方图的对比，可以直观了解图像的色调倾向和亮度分布。')
add_para('')
add_para('2. 深入理解了直方图均衡化的数学原理。通过手动实现均衡化并与OpenCV结果对比，验证了CDF映射的正确性。理解到均衡化本质上是一种非线性灰度变换，其变换函数就是归一化累积分布函数。')
add_para('')
add_para('3. 学会了直方图匹配的完整流程。掌握了从两幅图像的CDF出发建立灰度映射关系的方法，理解了直方图匹配在图像标准化和风格迁移中的应用价值。')
add_para('')
add_para('4. 掌握了多种直方图相似性度量方法的原理和适用场景。这些度量方法为图像检索、图像匹配等应用提供了定量评估工具。')
add_para('')
add_para('5. 认识到CLAHE在实际应用中的优势。自适应直方图均衡化通过局部处理和对比度限幅，在增强细节的同时避免了传统方法的问题，是更实用的直方图增强方法。')

doc.save(REPORT_PATH)
print(f"实验报告已保存至: {REPORT_PATH}")
