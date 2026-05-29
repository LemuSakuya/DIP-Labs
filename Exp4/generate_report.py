"""
生成实验四报告 Word 文档
实验四 图像空间域滤波处理
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp4/results/"
REPORT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp4/202430227039查宇航数字图像处理实验四.docx"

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
    ['实验项目名称', '图像空间域滤波处理', '', '', '', ''],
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
add_para('1. 理解图像空间域滤波的基本原理，掌握邻域操作和卷积运算的数学基础。', indent=True)
add_para('2. 掌握常见图像噪声类型（高斯噪声、椒盐噪声、散斑噪声）及其生成方法。', indent=True)
add_para('3. 学会实现各种空间域平滑滤波方法（均值滤波、高斯滤波、中值滤波），并比较其去噪效果。', indent=True)
add_para('4. 掌握锐化滤波方法（Laplacian、Sobel、Canny），实现边缘检测和图像增强。', indent=True)
add_para('5. 分析比较不同滤波方法在不同噪声类型下的效果及适用场景。', indent=True)

add_heading('（2）实验内容', level=2)
add_para('1. 图像加噪处理：生成高斯噪声（σ=10/25/50）、椒盐噪声（p=0.02/0.05）、散斑噪声。', indent=True)
add_para('2. 平滑滤波：使用均值滤波、高斯滤波、中值滤波对含噪图像进行去噪，对比不同核大小（3×3/5×5/7×7）的效果。', indent=True)
add_para('3. 锐化滤波：应用Laplacian、Sobel、Scharr、Canny算子进行边缘检测，以及图像锐化增强。', indent=True)
add_para('4. 医学图像滤波：对医学图像进行实际去噪应用演示。', indent=True)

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

add_heading('3.1 图像噪声模型', level=2)
add_para('高斯噪声服从正态分布N(μ,σ²)，广泛存在于电子成像系统中，噪声大小受标准差σ控制。椒盐噪声表现为随机出现的纯白（盐，255）和纯黑（椒，0）像素点，由传感器故障或传输错误导致，噪声密度由概率p控制。散斑噪声为乘性噪声，常见于相干成像系统（如超声、雷达图像）。', indent=True)

add_heading('3.2 空间域滤波原理', level=2)
add_para('空间域滤波的核心是在图像平面上直接对像素邻域进行数学运算。数学表达式为g(x,y)=∑∑f(x+k,y+l)·h(k,l)，其中h(k,l)为滤波核。线性滤波输出为邻域像素的线性组合（均值、高斯）；非线性滤波不满足线性关系（中值、双边）。', indent=True)

add_heading('3.3 滤波方法对比', level=2)
add_para('均值滤波对高斯噪声有效但会模糊边缘；高斯滤波通过距离加权更好地保持边缘；中值滤波对椒盐噪声效果最优且边缘保持良好。锐化滤波通过增强高频分量（如Laplacian二阶微分、Sobel一阶梯度）来突出边缘和细节。', indent=True)

# ================================================================
# 四、实验源程序
# ================================================================
add_heading('实验源程序', level=1)
add_heading('实验四源程序 (exp_spatial_filter.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp4/exp_spatial_filter.py', 'r') as f:
    code = f.read()
add_code_block(code[:3000] + "\n... (完整代码见 exp_spatial_filter.py)")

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

add_para('（1）图像加噪处理（图1）', bold=True)
add_para('成功生成了高斯噪声（σ=10/25/50）、椒盐噪声（p=0.02/0.05）和散斑噪声图像。通过PSNR评估和直方图对比展示了不同噪声类型和强度对图像质量的影响。标准差越大，高斯噪声越严重；概率越大，椒盐噪声的密度越高。')
add_image('exp1_noise_generation.png', 5.5)

add_para('（2）高斯噪声平滑滤波（图2）', bold=True)
add_para('对高斯噪声(σ=25)图像分别应用均值滤波、高斯滤波和中值滤波，核大小分别为3×3、5×5、7×7。实验表明，对于高斯噪声，高斯滤波的效果最优（PSNR最高），均值滤波次之。核越大，去噪效果越好但图像越模糊。')
add_image('exp2_smoothing_gaussian.png', 5.5)

add_para('（3）椒盐噪声平滑滤波（图3）', bold=True)
add_para('对椒盐噪声(p=0.02)图像应用三种滤波方法。中值滤波对椒盐噪声的去除效果显著优于均值和高斯滤波（PSNR最高），这得益于中值滤波的非线性特性——椒盐噪声的极值在中值操作中被有效剔除。')
add_image('exp3_smoothing_sp.png', 5.5)

add_para('（4）滤波方法综合对比（图4）', bold=True)
add_para('在同一尺度(5×5)下对比了三种滤波方法对高斯噪声和椒盐噪声的处理效果。清晰展示了不同噪声类型下最优滤波方法的选择策略：高斯噪声→高斯滤波，椒盐噪声→中值滤波。')
add_image('exp4_filter_comparison.png', 5.5)

add_para('（5）锐化滤波与边缘检测（图5）', bold=True)
add_para('应用了Laplacian（三种核）、Sobel（X/Y/组合）、Scharr和Canny边缘检测算子。Laplacian二阶微分对噪声敏感，Sobel一阶梯度的边缘检测效果较好，Canny双阈值算法提供了最精细的边缘检测结果。图像锐化增强（原图+Laplacian）有效提升了视觉效果。')
add_image('exp5_sharpening.png', 5.5)

add_para('（6）医学图像滤波（图6）', bold=True)
add_para('对医学图像添加噪声后应用中值滤波和高斯滤波，展示了空间域滤波在医学图像处理中的实际应用效果。')
add_image('exp6_medical_filter.png', 5.0)

add_para('（7）综合对比分析（图7）', bold=True)
add_para('将所有滤波方法的结果在同一张图中进行综合对比，直观展示了不同滤波方法的优劣势和适用场景。')
add_image('exp7_comprehensive.png', 5.5)

# ================================================================
# 六、实验分析与讨论
# ================================================================
add_heading('实验分析与讨论', level=1)

add_para('1. 噪声类型与滤波选择：', bold=True)
add_para('不同噪声类型需要不同的滤波策略。高斯噪声适合用高斯滤波（或均值滤波）处理，因为高斯滤波的加权平均能有效平滑服从正态分布的随机波动。椒盐噪声则必须使用中值滤波，因为均值类滤波无法消除极值像素的影响——椒盐噪声的0或255值会严重影响邻域均值。', indent=True)

add_para('2. 核大小的影响：', bold=True)
add_para('核大小是滤波效果的关键参数。小核（3×3）保留细节但去噪能力有限；大核（7×7）去噪能力强但会导致明显的图像模糊。在实际应用中需要根据噪声强度和细节保留需求选择合适的核大小，通常5×5是一个较好的折中选择。', indent=True)

add_para('3. 锐化滤波的特点：', bold=True)
add_para('Laplacian二阶微分对噪声非常敏感，在应用锐化之前通常需要先进行平滑处理。Sobel一阶梯度具有一定的抗噪能力。Canny算法的多级处理（高斯平滑+梯度计算+非极大值抑制+双阈值滞后阈值）提供了最优的边缘检测效果。', indent=True)

add_para('4. 边界处理：', bold=True)
add_para('滤波操作在图像边界处需要特殊处理，因为边界像素的邻域不完整。OpenCV默认使用反射填充（BORDER_REFLECT_101），这通常比零填充产生更自然的边界效果。', indent=True)

# ================================================================
# 七、总结与心得体会
# ================================================================
add_heading('总结与心得体会', level=1)

add_para('通过本次实验，我对图像空间域滤波有了系统和深入的理解：')
add_para('')
add_para('1. 掌握了常见图像噪声的数学模型和生成方法。理解了噪声的统计特性及其对图像质量的影响，学会了使用PSNR等指标定量评估噪声程度。')
add_para('')
add_para('2. 深入理解了空间域滤波的卷积运算原理。掌握了线性滤波（均值、高斯）和非线性滤波（中值、双边）的区别和适用场景，学会了根据噪声类型选择合适的滤波方法。')
add_para('')
add_para('3. 掌握了多种边缘检测和图像锐化方法。理解了梯度算子（Sobel、Scharr）和二阶微分算子（Laplacian）的数学原理，以及Canny多级边缘检测算法的优势。')
add_para('')
add_para('4. 通过大量对比实验（不同噪声类型×不同滤波方法×不同核大小），深刻体会到了"没有最好的滤波方法，只有最适合的——取决于噪声类型和应用需求"这一重要原则。')
add_para('')
add_para('5. 实验中通过PSNR定量评估统一了滤波效果的比较标准，避免了纯主观视觉判断的偏差。同时注意到高PSNR不一定完全对应最佳视觉效果，主观评价同样重要。')

doc.save(REPORT_PATH)
print(f"实验报告已保存至: {REPORT_PATH}")
