"""
生成实验五报告 Word 文档
实验五 图像频率域滤波处理
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp5/results/"
REPORT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp5/202430227039查宇航数字图像处理实验五.docx"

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
    ['实验项目名称', '图像频率域滤波处理', '', '', '', ''],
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
add_para('1. 理解图像频率域滤波的基本原理，掌握傅里叶变换在图像处理中的应用。', indent=True)
add_para('2. 理解幅度谱和相位谱的意义，通过独立重建实验验证两者在图像表征中的作用。', indent=True)
add_para('3. 学习设计并实现低通、高通、陷波等频率域滤波器，掌握理想/巴特沃斯/高斯三种滤波器类型。', indent=True)
add_para('4. 掌握同态滤波的原理，实现对低照度图像的增强处理。', indent=True)
add_para('5. 比较空间域与频率域滤波的特点和效果差异。', indent=True)

add_heading('（2）实验内容', level=2)
add_para('1. 傅里叶变换：计算并可视化幅度谱和相位谱，进行仅幅度/仅相位/完整重建对比。', indent=True)
add_para('2. 陷波滤波器：对含周期性噪声的图像进行频域陷波去噪。', indent=True)
add_para('3. 低通滤波：实现理想/巴特沃斯/高斯LPF，比较不同截止频率D0的效果。', indent=True)
add_para('4. 高通滤波：实现理想/巴特沃斯/高斯HPF，分析高通滤波对边缘提取的效果。', indent=True)
add_para('5. 同态滤波：对低照度图像应用同态滤波进行增强。', indent=True)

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

add_heading('3.1 傅里叶变换基础', level=2)
add_para('对于数字图像，使用二维离散傅里叶变换（DFT）将图像从空间域转换到频率域。FFT算法将DFT的计算复杂度从O(N⁴)降至O(N²logN)。变换结果包含实部和虚部，幅度谱反映各频率分量的强度，相位谱反映各频率分量的位置信息。', indent=True)

add_heading('3.2 频率域滤波原理', level=2)
add_para('频率域滤波的基本流程为：DFT→频谱中心化→设计滤波器H(u,v)→频域相乘G=F·H→反中心化→IDFT。根据卷积定理，空间域卷积等价于频率域乘积，这使得频率域滤波可以高效地实现复杂的滤波操作。', indent=True)

add_heading('3.3 滤波器类型', level=2)
add_para('理想滤波器在截止频率处陡峭跳变，但会产生振铃效应（Gibbs现象）。巴特沃斯滤波器具有平滑的过渡带，阶数n控制陡度。高斯滤波器过渡最平滑，无振铃效应，是最常用的频率域滤波器。陷波滤波器专门用于去除周期性噪声——在频谱中表现为对称的亮点对。同态滤波器基于光照-反射模型，通过对数变换将乘性分量转为加性，在频域分离低频（光照）和高频（反射）分量。', indent=True)

# ================================================================
# 四、实验源程序
# ================================================================
add_heading('实验源程序', level=1)
add_heading('实验五源程序 (exp_freq_filter.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp5/exp_freq_filter.py', 'r') as f:
    code = f.read()
add_code_block(code[:3000] + "\n... (完整代码见 exp_freq_filter.py)")

# ================================================================
# 五、实验数据、分析与实验结果
# ================================================================
add_heading('实验数据、分析与实验结果', level=1)

add_heading('5.1 实验数据', level=2)
data_table = doc.add_table(rows=3, cols=4)
data_table.style = 'Table Grid'
data_table.alignment = WD_TABLE_ALIGNMENT.CENTER
data_headers = ['属性', 'HNNU.jpg', 'LowLight.jpg', '']
data_content = [
    ['尺寸/分辨率', '6002 × 4001 像素', '1920 × 1080 像素', ''],
    ['通道', '灰度', '灰度', ''],
]
for j, h in enumerate(data_headers):
    data_table.rows[0].cells[j].text = h
for i, row_data in enumerate(data_content):
    for j, cell_text in enumerate(row_data):
        data_table.rows[i + 1].cells[j].text = cell_text

doc.add_paragraph()

add_heading('5.2 实验结果', level=2)

add_para('（1）傅里叶变换与频谱分析（图1）', bold=True)
add_para('成功计算并可视化了图像的幅度谱（对数增强显示）和相位谱。通过幅度/相位独立重建实验验证了：仅幅度重建（相位=0）无法恢复图像结构，仅相位重建（幅度=1）可以恢复图像的边缘和结构信息——这证明了相位谱在图像表征中承载了更关键的几何结构信息。3D幅度谱直观展示了频率域的能量分布。')
add_image('exp1_fourier_transform.png', 5.5)

add_para('（2）陷波滤波器与周期性噪声去除（图2）', bold=True)
add_para('对添加了周期性正弦噪声（f=15, A=60）的图像，在频谱中观察到偏离中心的亮点对（噪声频率位置），设计了对应的陷波掩膜去除这些频率分量，成功恢复了图像。PSNR评估显示复原效果显著。频谱行剖面对比清晰展示了陷波滤波前后噪声频率的消除效果。')
add_image('exp2_notch_filter.png', 5.5)

add_para('（3）低通滤波器效果（图3）', bold=True)
add_para('实现了理想、巴特沃斯(n=2)和高斯三种类型的低通滤波器，分别使用D0=10/30/60的截止频率。D0越小，图像越模糊（抑制更多高频细节）；D0越大，保留的细节越多。三种滤波器中，理想LPF产生明显的振铃效应，巴特沃斯LPF振铃较小，高斯LPF完全无振铃。')
add_image('exp3_lowpass_filter.png', 5.5)

add_para('（4）高通滤波器效果（图4）', bold=True)
add_para('实现了三种类型的高通滤波器。高通滤波保留了图像的高频分量（边缘、细节），去除低频分量（平滑区域）。D0越小，保留的高频越多，边缘越清晰；D0越大，结果更接近原图。高通滤波的结果可以用于图像锐化和边缘增强。')
add_image('exp4_highpass_filter.png', 5.5)

add_para('（5）滤波器频率响应曲线（图5）', bold=True)
add_para('绘制了三种滤波器的LPF和HPF响应曲线对比。可以清晰看到理想滤波器的陡峭截止、巴特沃斯的平滑过渡和高斯的渐近衰减特性。')
add_image('exp5_filter_responses.png', 4.5)

add_para('（6）同态滤波增强（图6）', bold=True)
add_para('对低照度图像应用同态滤波（γH=2.5, γL=0.4, D0=30）。同态滤波同时压缩了动态范围（低频衰减）和增强了局部对比度（高频增强），使暗部细节更加清晰可见。直方图对比显示增强后图像的灰度分布更加均匀。')
add_image('exp6_homomorphic.png', 5.5)

add_para('（7）综合对比分析（图7）', bold=True)
add_para('将所有滤波方法的结果在同一张图中综合对比，包括LPF/HPF不同D0、陷波滤波、同态滤波和滤波器响应曲线的全面展示。')
add_image('exp7_comprehensive.png', 5.5)

# ================================================================
# 六、实验分析与讨论
# ================================================================
add_heading('实验分析与讨论', level=1)

add_para('1. 幅度谱 vs 相位谱：', bold=True)
add_para('实验通过仅幅度重建和仅相位重建验证了一个重要结论：相位谱包含了图像的主要结构信息，幅度谱主要反映各频率分量的强度。这解释了为什么仅用相位谱（设置幅度为常数1）重建的图像仍能辨认出原始结构，而仅用幅度谱（设置相位为0）重建的图像则完全无法辨认。', indent=True)

add_para('2. 振铃效应：', bold=True)
add_para('理想滤波器的陡峭截止在空间域中对应sinc函数的卷积，导致输出图像出现周期性的波纹（振铃效应）。巴特沃斯滤波器通过平滑过渡大幅减小了振铃，高斯滤波器则完全消除。在实际应用中，通常推荐使用高斯或低阶巴特沃斯滤波器。', indent=True)

add_para('3. 陷波滤波优势：', bold=True)
add_para('对于周期性噪声（如50Hz电源干扰产生的条纹），空间域滤波难以有效处理，因为噪声分布在整个图像上而非局部点。频率域陷波滤波通过在频域精确定位和消除噪声频率分量，可以高效地去除周期性噪声，这是频率域滤波的独特优势。', indent=True)

add_para('4. 同态滤波原理：', bold=True)
add_para('同态滤波基于光照-反射模型f(x,y)=i(x,y)·r(x,y)，通过对数变换将乘性关系转为加性关系ln f=ln i+ln r，在频域中光照分量ln i集中在低频段，反射分量ln r集中在高频段，通过设计合适的频域滤波器可以同时实现动态范围压缩和对比度增强。', indent=True)

# ================================================================
# 七、总结与心得体会
# ================================================================
add_heading('总结与心得体会', level=1)

add_para('通过本次实验，我对图像频率域滤波有了全面而深入的理解：')
add_para('')
add_para('1. 深入理解了傅里叶变换在图像处理中的核心作用。掌握了DFT/FFT的计算和频谱分析方法，理解了幅度谱和相位谱的物理意义及在图像重建中的不同作用。')
add_para('')
add_para('2. 掌握了几种经典频率域滤波器（理想、巴特沃斯、高斯）的设计方法和特性。通过滤波器响应曲线和实际滤波效果的对比，深刻理解了不同滤波器类型的优劣势。')
add_para('')
add_para('3. 学会了陷波滤波在去除周期性噪声中的应用。这体现了频率域滤波相对于空间域滤波的独特优势——在频域中可以精确定位和操作特定的频率分量。')
add_para('')
add_para('4. 理解了同态滤波的物理模型和实现方法。同态滤波巧妙地利用对数变换将照明分量和反射分量分离，在频率域中独立处理，实现了同时压缩动态范围和增强对比度的效果。')
add_para('')
add_para('5. 认识到频率域和空间域滤波是同一问题的两种表示方式。根据卷积定理，空间域卷积等价于频率域乘积，选择哪种域进行处理取决于具体需求和计算效率。频率域滤波在处理全局频率特征（如周期性噪声）时具有明显优势。')

doc.save(REPORT_PATH)
print(f"实验报告已保存至: {REPORT_PATH}")
