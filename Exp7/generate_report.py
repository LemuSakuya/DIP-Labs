"""
生成实验七报告 Word 文档
实验七 形态学图像处理
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp7/results/"
REPORT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp7/202430227039查宇航数字图像处理实验七.docx"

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
    ['实验项目名称', '形态学图像处理', '', '', '', ''],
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
add_para('1. 理解数学形态学的基本概念和运算原理，掌握基于集合论的形态学操作框架。', indent=True)
add_para('2. 掌握二值形态学基本操作（腐蚀、膨胀、开运算、闭运算）的实现方法和几何意义。', indent=True)
add_para('3. 学习形态学高级应用（边界提取、区域填充、骨架提取）的算法原理。', indent=True)
add_para('4. 探究结构元素（形状、尺寸）对形态学操作效果的影响规律。', indent=True)
add_para('5. 培养利用形态学方法解决实际图像处理问题的能力（去噪、特征提取等）。', indent=True)

add_heading('（2）实验内容', level=2)
add_para('1. 基础腐蚀与膨胀：使用不同结构元素（矩形/十字形/椭圆形，3×3/5×5）进行腐蚀和膨胀操作。', indent=True)
add_para('2. 迭代操作：观察多次迭代腐蚀/膨胀（iter=0~3）对二值图像的影响。', indent=True)
add_para('3. 开运算与闭运算：对含噪二值图像应用开运算（去噪点）和闭运算（填孔洞）。', indent=True)
add_para('4. 边界提取与形态学梯度：提取内边界、外边界和形态学梯度边缘。', indent=True)
add_para('5. 区域填充与骨架提取：实现种子填充算法和形态学骨架化。', indent=True)
add_para('6. 顶帽/底帽变换与对比度增强。', indent=True)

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

add_heading('3.1 数学形态学基础', level=2)
add_para('数学形态学基于集合论和几何形状分析，通过结构元素（Structuring Element）与目标图像的相互作用提取有用特征。核心思想是利用预定义的形状模板在图像上滑动，观察模板与局部图像区域的匹配程度。', indent=True)
add_para('结构元素的选择直接影响处理效果：大尺寸处理效果显著但可能丢失细节；小尺寸保留细节但处理能力有限。形状方面：矩形适合正交结构，圆形具有各向同性，线形适合提取特定方向特征。', indent=True)

add_heading('3.2 基本运算', level=2)
add_para('腐蚀（Erosion）：A⊖B={z|(B)z⊆A}，结构元素完全包含在目标区域内时保留锚点。效果：缩小亮区域、消除细小物体、平滑边界。A⊖B⊆A。', indent=True)
add_para('膨胀（Dilation）：A⊕B={z|(B̂)z∩A≠∅}，结构元素与目标区域有交集时保留锚点。效果：扩大亮区域、连接断裂区域、填充孔洞。A⊆A⊕B。', indent=True)
add_para('开运算：A∘B=(A⊖B)⊕B，先腐蚀后膨胀，去除小噪点、平滑边界。闭运算：A•B=(A⊕B)⊖B，先膨胀后腐蚀，填充小孔洞、弥合断裂。两者均为等幂运算。', indent=True)

add_heading('3.3 高级算法', level=2)
add_para('边界提取：β(A)=A-(A⊖B)，原图减腐蚀结果得到边界。形态学梯度：G=A⊕B-A⊖B，膨胀减腐蚀得到更宽的边缘。骨架提取：迭代进行腐蚀和开运算，累积差集得到中轴骨架。顶帽变换：T=f-f∘b，提取亮特征。底帽变换：B=f•b-f，提取暗特征。', indent=True)

# ================================================================
# 四、实验源程序
# ================================================================
add_heading('实验源程序', level=1)
add_heading('实验七源程序 (exp_morphology.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp7/exp_morphology.py', 'r') as f:
    code = f.read()
add_code_block(code[:3000] + "\n... (完整代码见 exp_morphology.py)")

# ================================================================
# 五、实验数据、分析与实验结果
# ================================================================
add_heading('实验数据、分析与实验结果', level=1)

add_heading('5.1 实验数据', level=2)
data_table = doc.add_table(rows=3, cols=4)
data_table.style = 'Table Grid'
data_table.alignment = WD_TABLE_ALIGNMENT.CENTER
data_headers = ['属性', 'HNNU.jpg', 'jiaotong.jpg', '']
data_content = [
    ['尺寸/分辨率', '6002 × 4001 像素', '根据实际图像', ''],
    ['通道', '灰度 (Otsu二值化)', '灰度 (Otsu二值化)', ''],
]
for j, h in enumerate(data_headers):
    data_table.rows[0].cells[j].text = h
for i, row_data in enumerate(data_content):
    for j, cell_text in enumerate(row_data):
        data_table.rows[i + 1].cells[j].text = cell_text

doc.add_paragraph()

add_heading('5.2 实验结果', level=2)

add_para('（1）腐蚀与膨胀 - 不同结构元素对比（图1）', bold=True)
add_para('使用矩形、十字形、椭圆形三种结构元素（3×3和5×5）对Otsu二值化图像进行腐蚀和膨胀。椭圆形结构元素产生最平滑的边界，矩形产生明显的角部效果，十字形在处理对角结构时表现不同。结构元素越大，腐蚀/膨胀效果越强。')
add_image('exp1_erosion_dilation.png', 5.5)

add_para('（2）迭代腐蚀/膨胀（图2）', bold=True)
add_para('展示了0~3次迭代腐蚀和膨胀的效果。随着迭代次数增加，腐蚀逐步消除细小区域和连接（iter=3时大部分小区域消失），膨胀逐步扩大区域并填充间隙。迭代次数是控制形态学操作强度的关键参数。')
add_image('exp2_iterative_erode_dilate.png', 5.5)

add_para('（3）开运算与闭运算（图3）', bold=True)
add_para('对含噪声的二值图像应用开运算、闭运算和开+闭组合。开运算成功去除了随机噪点（小白色区域），闭运算填充了黑色孔洞，开+闭组合实现了形态学平滑。在真实二值图像上的开/闭运算也展示了良好的平滑效果。')
add_image('exp3_opening_closing.png', 5.5)

add_para('（4）边界提取（图4）', bold=True)
add_para('使用不同核大小和迭代次数提取了多种厚度的边界。外边界（膨胀-原图）、内边界（原图-腐蚀）和形态学梯度（膨胀-腐蚀）三种方法提供了不同的边界特征：外边界突出物体外部轮廓，内边界突出内部结构，梯度提供最宽的边界。')
add_image('exp4_boundary_extraction.png', 5.5)

add_para('（5）区域填充（图5）', bold=True)
add_para('演示了区域填充算法：从种子点开始迭代膨胀，与补集图像取交，直到区域不再增长。对带孔洞的圆环成功填充了内部孔洞。闭运算也展示了在小孔填充方面的效果。')
add_image('exp5_region_filling.png', 5.5)

add_para('（6）骨架提取（图6）', bold=True)
add_para('实现了形态学骨架化算法，成功将目标物体细化为单像素宽的中轴骨架。骨架叠加显示（红色骨架+原图）清晰展示了骨架与物体形状的对应关系。骨架将原始物体简化为一维结构，保留了拓扑信息。顶帽和底帽变换也在此图中展示。')
add_image('exp6_skeleton.png', 5.5)

add_para('（7）形态学高级操作（图7）', bold=True)
add_para('展示了顶帽变换（提取比结构元素小的亮特征）、底帽变换（提取暗特征）、形态学梯度（边缘检测）和形态学对比度增强（原图+顶帽-底帽）的效果。不同结构元素的顶帽/底帽效果有所差异。')
add_image('exp7_advanced_morphology.png', 5.5)

add_para('（8）形态学去噪应用（图8）', bold=True)
add_para('对交通图像二值化后应用开运算+闭运算进行形态学去噪。去噪前后差分图展示了被去除的噪声像素。像素统计显示了形态学操作改变的区域大小')
add_image('exp8_morph_denoising.png', 5.0)

add_para('（9）综合对比分析（图9）', bold=True)
add_para('将12种形态学操作的结果在同一张图中综合展示，便于全面对比各种操作的特点和效果。')
add_image('exp9_comprehensive.png', 5.5)

# ================================================================
# 六、实验分析与讨论
# ================================================================
add_heading('实验分析与讨论', level=1)

add_para('1. 结构元素选择策略：', bold=True)
add_para('结构元素是形态学操作的核心参数。矩形结构元素适合处理具有正交方向性的结构；椭圆形结构元素适合需要各向同性处理的场景；十字形结构元素在四个方向上对称，适合处理线状结构。在实际应用中，结构元素的形状应尽可能匹配目标特征的形状。', indent=True)

add_para('2. 开闭运算的应用价值：', bold=True)
add_para('开运算（先腐蚀后膨胀）和闭运算（先膨胀后腐蚀）是形态学中最重要的组合操作。开运算在去除小噪点的同时能保持目标区域大致不变；闭运算在填充孔洞的同时也能保持区域大小。两者结合使用（开+闭或闭+开）可以实现形态学平滑，是在保持物体形状的前提下进行去噪的有效手段。', indent=True)

add_para('3. 骨架化的意义与局限：', bold=True)
add_para('骨架化将二维形状简化为一维中轴表示，保留拓扑结构的同时大幅减少数据量。在字符识别、路径规划、形状分析等领域有重要应用。但骨架化对边界噪声敏感，边界的小扰动可能导致骨架产生显著的分支变化。', indent=True)

add_para('4. 形态学梯度 vs 传统边缘检测：', bold=True)
add_para('形态学梯度（膨胀-腐蚀）提供的边缘检测与Sobel/Canny等传统方法相比，边缘更宽但抗噪声能力更强。形态学梯度不需要计算导数，对离散化噪声不敏感，适合在二值图像中快速提取边界。', indent=True)

# ================================================================
# 七、总结与心得体会
# ================================================================
add_heading('总结与心得体会', level=1)

add_para('通过本次实验，我对数学形态学图像处理有了系统和深入的理解：')
add_para('')
add_para('1. 深入理解了形态学基于集合论的数学基础。腐蚀和膨胀作为最基本的形态学操作，其几何意义清晰直观——腐蚀收缩、膨胀扩展。理解了它们的对偶关系和在图像处理中的互补作用。')
add_para('')
add_para('2. 掌握了结构元素选择的重要性和策略。通过对比不同形状和尺寸的结构元素的效果，深刻理解了"结构元素应匹配目标特征"这一原则。没有通用的最佳结构元素，只有最适合特定任务的结构元素。')
add_para('')
add_para('3. 学会了开运算和闭运算的工程应用价值。它们提供了一种在保持物体大致形状不变的前提下进行去噪和平滑的方法，这在二值图像预处理中非常实用。')
add_para('')
add_para('4. 掌握了骨架提取、区域填充、边界提取等高级形态学算法。这些算法在模式识别、医学图像分析、文档图像处理等领域有广泛的实际应用。')
add_para('')
add_para('5. 理解了形态学从二值图像到灰度图像的扩展（顶帽/底帽变换、形态学梯度）。灰度形态学操作在特征增强、背景校正等方面提供了强大的工具。')

doc.save(REPORT_PATH)
print(f"实验报告已保存至: {REPORT_PATH}")
