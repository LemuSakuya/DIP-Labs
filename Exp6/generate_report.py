"""
生成实验六报告 Word 文档
实验六 彩色图像处理
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp6/results/"
REPORT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp6/202430227039查宇航数字图像处理实验六.docx"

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
    ['实验项目名称', '彩色图像处理', '', '', '', ''],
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
add_para('1. 理解和掌握彩色图像的基本概念和表示方法，熟悉不同颜色空间的特点。', indent=True)
add_para('2. 学习实现不同颜色空间（RGB、HSV、YCbCr、LAB）之间的转换，并理解各通道的物理意义。', indent=True)
add_para('3. 掌握彩色图像的增强方法，包括不同颜色空间中的直方图均衡化策略。', indent=True)
add_para('4. 学会彩色图像的分割技术，包括基于颜色的阈值分割和K-Means聚类分割。', indent=True)
add_para('5. 理解伪彩色处理的原理和应用，实现彩色图像滤波与去噪。', indent=True)

add_heading('（2）实验内容', level=2)
add_para('1. 颜色空间转换：RGB↔HSV↔YCbCr↔LAB，分离各通道并分析其含义。', indent=True)
add_para('2. 彩色直方图均衡化：对比RGB分通道均衡、HSV V通道均衡、YCbCr Y通道均衡和CLAHE方法。', indent=True)
add_para('3. 彩色图像分割：HSV颜色阈值分割（蓝色/绿色区域）+ K-Means聚类（K=3/5/8）。', indent=True)
add_para('4. 伪彩色处理：12种伪彩色映射（Jet/Hot/Cool/Rainbow等）对比。', indent=True)
add_para('5. 色彩调整：饱和度/色调/亮度/Gamma校正。', indent=True)
add_para('6. 彩色图像滤波：中值/高斯/双边滤波对含噪彩色图像的去噪效果对比。', indent=True)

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

add_heading('3.1 颜色空间', level=2)
add_para('RGB是加色模型，每个像素由R/G/B三个通道组成，各通道高度相关，不直观。HSV（色调/饱和度/明度）更符合人眼感知，色调H表示颜色类型，饱和度S表示颜色纯度，明度V表示亮度，适合颜色分割和色彩调整。YCbCr将亮度(Y)和色度(Cb/Cr)分离，广泛用于视频压缩传输。LAB是感知均匀的颜色空间，L表示亮度，a表示绿-红轴，b表示蓝-黄轴。', indent=True)

add_heading('3.2 彩色直方图均衡化策略', level=2)
add_para('直接对RGB三通道分别均衡化会改变各通道的比例关系，导致色彩失真。正确的做法是在亮度-色度分离的颜色空间（HSV/YCbCr）中仅对亮度通道进行均衡化，保持色度信息不变。这种方法既能增强对比度，又能保持原始色调。CLAHE通过分块自适应处理进一步改善了局部增强效果。', indent=True)

add_heading('3.3 彩色图像分割', level=2)
add_para('基于颜色的阈值分割利用HSV空间中的色调和饱和度信息，通过设定颜色范围阈值来提取特定颜色的区域。K-Means聚类将像素的颜色值作为特征向量，通过迭代聚类将图像分割为K个颜色区域，无需预设阈值。', indent=True)

add_heading('3.4 伪彩色处理', level=2)
add_para('伪彩色处理将灰度图像的每个灰度级映射为一种颜色，利用人眼对颜色差异的敏感度远高于灰度差异的特点，增强图像的可视性和细节辨识度。不同colormap适用于不同的应用场景。', indent=True)

# ================================================================
# 四、实验源程序
# ================================================================
add_heading('实验源程序', level=1)
add_heading('实验六源程序 (exp_color.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp6/exp_color.py', 'r') as f:
    code = f.read()
add_code_block(code[:3000] + "\n... (完整代码见 exp_color.py)")

# ================================================================
# 五、实验数据、分析与实验结果
# ================================================================
add_heading('实验数据、分析与实验结果', level=1)

add_heading('5.1 实验数据', level=2)
data_table = doc.add_table(rows=3, cols=4)
data_table.style = 'Table Grid'
data_table.alignment = WD_TABLE_ALIGNMENT.CENTER
data_headers = ['属性', 'HNNU.jpg', 'medical_image.JPG', '']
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

add_para('（1）颜色空间转换（图1）', bold=True)
add_para('成功展示了RGB、HSV和YCbCr三种颜色空间的完整图像及各通道分量。RGB三通道反映红绿蓝三原色分量；HSV中H通道呈现颜色类别（用HSV颜色映射显示），S通道表示颜色纯度，V通道表示亮度；YCbCr中Y通道为亮度信息（类似灰度图），Cb/Cr为色度信息。')
add_image('exp1_color_spaces.png', 5.5)

add_para('（2）彩色直方图均衡化方法对比（图2）', bold=True)
add_para('对比了四种均衡化方法：RGB分通道均衡产生了明显的色彩失真（偏色），因为破坏了通道间的比例关系；HSV-V通道均衡和YCbCr-Y通道均衡保持了原始色调，同时增强了对比度；CLAHE方法在局部对比度增强方面效果最好。PSNR对比清晰显示了RGB分通道方法的劣势（PSNR最低）和HSV/YCbCr方法的优势（PSNR较高）。')
add_image('exp2_color_equalization.png', 5.5)

add_para('（3）彩色图像分割（图3）', bold=True)
add_para('HSV颜色阈值分割成功提取了蓝色（天空/建筑）区域和绿色（植被）区域。K-Means聚类在K=3时提供了粗粒度分割（天空/建筑/植被），K=5时进一步细分，K=8时提供了高度精细的分割。HSV空间中S-V散点图展示了像素在颜色空间中的分布特征。')
add_image('exp3_color_segmentation.png', 5.5)

add_para('（4）伪彩色处理（图4）', bold=True)
add_para('展示了12种伪彩色映射方案的效果对比。Jet和Rainbow提供高对比度的彩虹映射，适合数据可视化；Hot适合热力图；Bone适合医学图像显示（X光片风格）；Ocean适合水下图像；Summer/Autumn/Winter/Spring提供自然的季节性色调。')
add_image('exp4_pseudo_color.png', 5.5)

add_para('（5）色彩调整与增强（图5）', bold=True)
add_para('展示了饱和度增强（×1.5，色彩更鲜艳）、色调偏移（+30°，色调变暖）、亮度增强（×1.3）和Gamma校正（γ=0.6，提亮暗部）四种调整的效果。在HSV空间中操作确保了色彩调整的自然性——改变单个属性不会影响其他属性。')
add_image('exp5_color_enhancement.png', 5.5)

add_para('（6）彩色图像去噪（图6）', bold=True)
add_para('对含椒盐噪声的彩色图像分别应用高斯滤波、中值滤波和双边滤波。中值滤波对椒盐噪声效果最好（PSNR最高），双边滤波在保持边缘方面最优（边缘清晰，无模糊）。PSNR柱状图直观对比了三种方法的去噪性能。')
add_image('exp6_color_filtering.png', 5.5)

add_para('（7）综合对比分析（图7）', bold=True)
add_para('将所有彩色图像处理结果在12格图中综合展示，包括颜色空间转换、均衡化、分割、伪彩色和色彩调整的全面对比。')
add_image('exp7_comprehensive.png', 5.5)

# ================================================================
# 六、实验分析与讨论
# ================================================================
add_heading('实验分析与讨论', level=1)

add_para('1. 颜色空间选择的重要性：', bold=True)
add_para('不同的颜色空间适用于不同的处理任务。RGB适合显示和存储，但各通道高度相关，不适合独立的色彩处理。HSV适合基于颜色的分割和直观的色彩调整（色调、饱和度、亮度三个属性独立且直观）。YCbCr将亮度与色度分离，适合需要保持色彩不变的亮度调整。LAB空间感知均匀，适合色差计算。选择合适的颜色空间是彩色图像处理的第一步，也是最关键的一步。', indent=True)

add_para('2. 直方图均衡化策略分析：', bold=True)
add_para('RGB分通道均衡化会导致色彩失真，因为各通道的映射关系不同，破坏了原有的颜色比例。在亮度-色度分离空间（HSV/YCbCr）中仅均衡亮度通道是正确的方法。CLAHE通过分块处理和对比度限幅在局部增强方面优于全局均衡化，是推荐的彩色图像增强方法。', indent=True)

add_para('3. K-Means聚类效果：', bold=True)
add_para('K-Means聚类能够在无监督的情况下自动发现图像中的主要颜色类别。K值的选择对分割粒度有决定性影响：K太小（如K=3）只能分割出大致的区域，K太大（如K=8）会产生过度分割。合适的K值取决于具体应用场景和图像内容的复杂程度。', indent=True)

add_para('4. 伪彩色映射适用场景：', bold=True)
add_para('不同的colormap方案适用于不同的数据可视化需求。Jet/Rainbow提供全色域高对比度映射，适用于一般数据可视化；Hot适用于强调高温/高强度区域；Bone适用于医学灰度图像到伪彩色的转换。选择colormap时应注意颜色感知均匀性和色盲友好性。', indent=True)

# ================================================================
# 七、总结与心得体会
# ================================================================
add_heading('总结与心得体会', level=1)

add_para('通过本次实验，我对彩色图像处理有了系统和深入的理解：')
add_para('')
add_para('1. 深入理解了多种颜色空间（RGB/HSV/YCbCr/LAB）的数学模型和适用场景。掌握了颜色空间转换的方法和各通道的物理意义，认识到在正确的颜色空间中进行处理的重要性。')
add_para('')
add_para('2. 掌握了彩色图像增强的正确方法。通过实验验证了在亮度-色度分离空间中仅均衡亮度通道（而非分别均衡RGB三通道）的方法可以避免色彩失真，这是彩色图像处理的重要原则。')
add_para('')
add_para('3. 学会了多种彩色图像分割技术。HSV颜色阈值分割简单高效，适合已知目标颜色的场景；K-Means聚类无需预设阈值，能自动发现主要颜色区域，适合更复杂的分割任务。')
add_para('')
add_para('4. 理解了伪彩色处理的原理和价值。伪彩色映射通过将灰度差异转换为颜色差异，充分利用了人眼对颜色的敏感度，在医学影像、遥感图像、热力图等领域有广泛应用。')
add_para('')
add_para('5. 认识到彩色图像处理的复杂性和灵活性。相比灰度图像，彩色图像多了颜色维度的信息，提供了更丰富的处理可能性，但也需要更谨慎地选择处理方法以避免色彩失真。')

doc.save(REPORT_PATH)
print(f"实验报告已保存至: {REPORT_PATH}")
