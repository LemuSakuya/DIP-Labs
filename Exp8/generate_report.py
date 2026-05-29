"""
生成实验八报告 Word 文档
实验八 图像复原
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp8/results/"
REPORT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp8/202430227039查宇航数字图像处理实验八.docx"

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
    ['实验项目名称', '图像复原', '', '', '', ''],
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
add_para('1. 理解图像退化的数学模型及其物理意义，掌握退化过程的空间域和频率域表示。', indent=True)
add_para('2. 学会模拟常见的图像退化类型，包括运动模糊、高斯模糊（离焦）和噪声退化。', indent=True)
add_para('3. 掌握逆滤波和维纳滤波的原理、实现方法及适用条件。', indent=True)
add_para('4. 学会使用PSNR等指标定量评估图像复原质量。', indent=True)
add_para('5. 分析不同复原算法的性能差异和参数选择策略。', indent=True)

add_heading('（2）实验内容', level=2)
add_para('1. 图像退化模拟：运动模糊（不同长度和角度）、高斯模糊（不同σ）+ 加性高斯噪声。', indent=True)
add_para('2. 频域退化分析：对比原图和退化图像的频谱特征。', indent=True)
add_para('3. 逆滤波：实现带截止频率的逆滤波，分析不同截止频率对复原效果的影响。', indent=True)
add_para('4. 维纳滤波：实现维纳滤波，分析K参数对噪声抑制和细节恢复的平衡作用。', indent=True)
add_para('5. PSNR评估：定量对比所有方法的复原性能。', indent=True)
add_para('6. K参数分析：绘制PSNR vs K曲线，验证自适应K选择的合理性。', indent=True)
add_para('7. 不同噪声水平下的复原对比。', indent=True)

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

add_heading('3.1 图像退化模型', level=2)
add_para('在空间域中，图像退化过程可以建模为：g(x,y)=h(x,y)*f(x,y)+η(x,y)，其中h为退化函数（点扩散函数PSF），η为加性噪声。在频率域中简化为乘积形式：G(u,v)=H(u,v)F(u,v)+N(u,v)，这为频率域复原提供了便利。', indent=True)

add_heading('3.2 退化类型', level=2)
add_para('运动模糊的PSF是一条线段，方向由运动方向决定，长度由运动速度决定。在频率域中表现为带有周期性零点的sinc函数调制，零点方向垂直于运动方向。高斯模糊（离焦）的PSF为高斯核，频率域中表现为高频衰减。', indent=True)

add_heading('3.3 逆滤波', level=2)
add_para('理想逆滤波：F̂=G/H=F+N/H。当H(u,v)趋近零时，噪声项N/H被急剧放大，导致复原失败。实用逆滤波加入截止频率D0：在H的幅值小于阈值时不进行逆运算。', indent=True)

add_heading('3.4 维纳滤波', level=2)
add_para('维纳滤波基于最小均方误差准则：E[|f-f̂|²]→min。频域解为F̂=[H*/(|H|²+K)]·G，其中K为噪声-信号功率比。K→0时退化为逆滤波（噪声放大但细节好）；K→∞时响应趋近于0（噪声抑制但模糊）。最优K值需根据噪声水平自适应选择，理论估计K≈(σ_noise/255)²。', indent=True)

# ================================================================
# 四、实验源程序
# ================================================================
add_heading('实验源程序', level=1)
add_heading('实验八源程序 (exp_restoration.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp8/exp_restoration.py', 'r') as f:
    code = f.read()
add_code_block(code[:3000] + "\n... (完整代码见 exp_restoration.py)")

# ================================================================
# 五、实验数据、分析与实验结果
# ================================================================
add_heading('实验数据、分析与实验结果', level=1)

add_heading('5.1 实验数据', level=2)
data_table = doc.add_table(rows=3, cols=4)
data_table.style = 'Table Grid'
data_table.alignment = WD_TABLE_ALIGNMENT.CENTER
data_headers = ['属性', 'medical_image.JPG', '', '']
data_content = [
    ['尺寸/分辨率', '根据实际图像', '', ''],
    ['通道', '灰度', '', ''],
]
for j, h in enumerate(data_headers):
    data_table.rows[0].cells[j].text = h
for i, row_data in enumerate(data_content):
    for j, cell_text in enumerate(row_data):
        data_table.rows[i + 1].cells[j].text = cell_text

doc.add_paragraph()

add_heading('5.2 实验结果', level=2)

add_para('（1）图像退化模拟（图1）', bold=True)
add_para('成功模拟了多种退化类型：运动模糊（L=12, 0°/90°/45°）、高斯模糊（σ=3）、以及模糊+噪声的组合退化。PSNR评估量化了不同程度的退化对图像质量的影响。运动模糊的PSF可视化展示了退化核的结构。')
add_image('exp1_degradation.png', 5.5)

add_para('（2）频域退化分析（图2）', bold=True)
add_para('对比了原图、运动模糊和高斯模糊图像的频谱特征。运动模糊的频谱中出现了明显的方向性零点（与运动方向垂直），这是运动模糊的频域指纹。高斯模糊的频谱表现为全方位的高频衰减。这些频域特征为退化类型识别和参数估计提供了线索。')
add_image('exp2_degradation_spectrum.png', 5.5)

add_para('（3）逆滤波与维纳滤波对比（图3）', bold=True)
add_para('在运动模糊+噪声(σ=5)的退化图像上对比了逆滤波（不同截止频率）和维纳滤波（不同K参数）的复原效果。理想逆滤波（无噪声）能近乎完美复原（PSNR最高），但有噪声时噪声被严重放大。带截止频率的逆滤波部分缓解了噪声问题。维纳滤波通过K参数在噪声抑制和细节恢复之间取得了平衡。')
add_image('exp3_inverse_wiener.png', 5.5)

add_para('（4）高斯模糊复原（图4）', bold=True)
add_para('针对高斯模糊+噪声的退化，对比了逆滤波和维纳滤波（K=0.005/0.02/0.05）的复原效果。K参数较小时（0.005）更接近逆滤波，细节恢复好但噪声可见；K较大时（0.05）噪声平滑但细节模糊。')
add_image('exp4_gaussian_restoration.png', 5.5)

add_para('（5）PSNR定量评估（图5）', bold=True)
add_para('通过柱状图对比了所有复原方法的PSNR。维纳滤波在适合的K值下PSNR显著优于逆滤波。红色虚线标记了退化图像的PSNR基线，展示了各方法的改进幅度。')
add_image('exp5_psnr_comparison.png', 5.5)

add_para('（6）K参数分析（图6）', bold=True)
add_para('绘制了PSNR vs K的半对数曲线（K从10⁻⁴到10⁰）。曲线呈现先升后降的趋势，存在一个最优K值使PSNR最大化。实验还验证了理论自适应K≈(σ_noise/255)²的合理性：该公式能给出接近最优的K值估计。')
add_image('exp6_wiener_k_analysis.png', 5.5)

add_para('（7）不同噪声水平复原（图7）', bold=True)
add_para('测试了不同噪声强度（σ=1/3/5/7/10/15/20）下的维纳滤波表现。PSNR vs σ曲线显示，维纳滤波在所有噪声水平下都能提升PSNR，且低噪声时提升更显著。像素轮廓对比展示了复原结果对原始信号的追踪能力。')
add_image('exp7_noise_level_analysis.png', 5.5)

add_para('（8）综合对比分析（图8）', bold=True)
add_para('将原始图像、退化图像和所有复原方法的结果在12格图中综合展示，PSNR标注于每张子图上。')
add_image('exp8_comprehensive.png', 5.5)

# ================================================================
# 六、实验分析与讨论
# ================================================================
add_heading('实验分析与讨论', level=1)

add_para('1. 逆滤波的局限性：', bold=True)
add_para('理想逆滤波在理论上可以完美复原无噪声的退化图像，但实际图像总是含有噪声。当退化函数H(u,v)在某些频率处趋近于零时（如运动模糊的方向性零点），1/H趋近于无穷大，噪声被急剧放大，导致复原图像被噪声淹没。这是逆滤波的病态问题，也是实际中极少单独使用逆滤波的原因。带截止频率的改进方法只能部分缓解此问题。', indent=True)

add_para('2. 维纳滤波的优势：', bold=True)
add_para('维纳滤波通过在分母中引入K参数（噪声-信号功率比），在H(u,v)接近零的频率处仍保持有限的响应，有效抑制了噪声放大。K参数实现了噪声抑制和细节恢复之间的调节：小K偏重细节恢复（接近逆滤波），大K偏重噪声抑制（接近平滑滤波）。这种灵活性使维纳滤波成为实际中最常用的图像复原方法之一。', indent=True)

add_para('3. K参数的自适应选择：', bold=True)
add_para('实验验证了K≈(σ_noise/255)²作为自适应K选择公式的有效性。该公式基于噪声功率和信号功率的比例关系，能够根据噪声强度自动调整正则化强度。在噪声较小（σ≤5）时，该公式给出的K值接近最优；在噪声较大时（σ>10），可能需要适当调整。', indent=True)

add_para('4. 运动模糊 vs 高斯模糊复原：', bold=True)
add_para('运动模糊在频域中具有方向性特征（sinc函数的零点），这为退化参数估计（运动方向和长度）提供了线索。正确估计退化参数对复原效果至关重要。高斯模糊没有方向性，其PSF仅由σ参数控制，参数估计相对简单但缺乏方向性信息。', indent=True)

# ================================================================
# 七、总结与心得体会
# ================================================================
add_heading('总结与心得体会', level=1)

add_para('通过本次实验，我对图像复原的理论和方法有了全面而深入的理解：')
add_para('')
add_para('1. 深入理解了图像退化的数学模型g=h*f+n。掌握了运动模糊和高斯模糊的PSF建模方法和频域特征分析。退化模型的准确建立是成功复原的前提。')
add_para('')
add_para('2. 理解了逆滤波的病态问题——退化函数零值点处的噪声放大。这解释了为什么理想逆滤波在实际中几乎不可用，以及为什么需要正则化方法。')
add_para('')
add_para('3. 掌握了维纳滤波的原理和实现。维纳滤波通过引入噪声-信号功率比K作为正则化参数，巧妙地在噪声抑制和细节恢复之间求得平衡，是最小均方误差意义上的最优线性滤波器。')
add_para('')
add_para('4. 通过系统的参数分析实验（K参数扫描、噪声水平扫描），深入理解了K参数的选择策略和自适应方法。掌握了K≈(σ_noise/255)²的实用估计公式。')
add_para('')
add_para('5. 学会了使用PSNR等定量指标评估复原质量，避免了纯主观判断的偏差。同时认识到PSNR只是一种客观指标，实际应用中还需结合视觉质量进行综合评估。')

doc.save(REPORT_PATH)
print(f"实验报告已保存至: {REPORT_PATH}")
