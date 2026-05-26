"""
生成实验二报告 Word 文档
"""
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

OUT_DIR = "/Users/lemusakuya/VSCode/DIPExp/Exp2/results/"
REPORT_PATH = "/Users/lemusakuya/VSCode/DIPExp/Exp2/202430227039查宇航数字图像处理实验二.docx"

doc = Document()

# ---- 页面设置 ----
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)

style = doc.styles['Normal']
font = style.font
font.name = '宋体'
font.size = Pt(12)
style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')

# ---- 标题 ----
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

# ---- 学生信息表 ----
info_table = doc.add_table(rows=5, cols=6)
info_table.style = 'Table Grid'
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER

info_data = [
    ['记分', '', '人工智能', '专业', '2024', '年级 1 班'],
    ['学号', '202430227039', '姓名', '查宇航', '', ''],
    ['指导老师', '王润民', '实验日期', '2026 年 5 月 22 日', '', ''],
    ['实验项目名称', 'OpenCV-Python图像几何变换与灰度变换操作', '', '', '', ''],
    ['', '', '', '', '', ''],
]
for i, row_data in enumerate(info_data):
    for j, cell_text in enumerate(row_data):
        info_table.rows[i].cells[j].text = cell_text

doc.add_paragraph()

# ---- 辅助函数 ----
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
add_para('1. 了解图像几何变换处理技术，包括拆分与合并通道、图像几何变换（如缩放、平移、旋转、仿射变换、透视变换和裁剪）。', indent=True)
add_para('2. 理解灰度值变换的基本原理（线性/非线性变换），并掌握 OpenCV/Python 实现灰度变换的方法。', indent=True)
add_para('3. 分析不同变换对图像视觉效果和直方图分布的影响。', indent=True)
add_para('4. 验证冈萨雷斯教材中灰度变换的理论公式（如对数变换、幂律变换）。', indent=True)

add_heading('（2）实验内容', level=2)
add_para('1. 图像几何变换：缩放（不同插值方法）、平移（不同边界模式）、旋转（不同角度和插值）、仿射变换、透视变换。', indent=True)
add_para('2. 图像灰度值变换：线性灰度变换（s = a·r + b）、非线性变换（对数变换、S型曲线、自适应伽马校正）、分段线性变换（对比度拉伸）、局部自适应伽马校正、YUV空间色彩保持增强。', indent=True)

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

add_heading('3.1 图像几何变换', level=2)
add_para('几何变换主要包括缩放、平移、旋转、仿射变换、透视变换和图像裁剪等。执行这些几何变换的两个关键函数是 cv2.warpAffine() 和 cv2.warpPerspective()。', indent=True)
add_para('cv2.warpAffine() 使用 2×3 变换矩阵来变换源图像，cv2.warpPerspective() 使用 3×3 变换矩阵。', indent=True)
add_para('缩放变换使用 cv2.resize()，支持 INTER_NEAREST、INTER_LINEAR、INTER_CUBIC 等多种插值方法。平移变换通过 2×3 矩阵 M = [[1,0,tx],[0,1,ty]] 实现。旋转变换使用 cv2.getRotationMatrix2D(center, angle, scale) 构建旋转矩阵。', indent=True)
add_para('仿射变换通过三对对应点确定 2×3 变换矩阵，保留点、直线和平面的性质，平行线保持平行。透视变换通过四对对应点确定 3×3 变换矩阵，可实现近大远小的透视效果。', indent=True)

add_heading('3.2 灰度值变换', level=2)
add_para('线性变换：s = a·r + b，其中 r 为输入灰度，s 为输出灰度，a 控制对比度，b 控制亮度。', indent=True)
add_para('对数变换：s = c·log(1 + r)，扩展暗部细节，压缩亮部。', indent=True)
add_para('幂律（伽马）变换：s = c·r^γ，γ<1 增强暗部，γ>1 增强亮部。', indent=True)
add_para('分段线性变换：在不同灰度区间使用不同的线性映射，可实现对比度拉伸等效果。', indent=True)

# ================================================================
# 四、实验源程序
# ================================================================
add_heading('实验源程序', level=1)

add_heading('4.1 图像几何变换 (exp_geometric.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp2/exp_geometric.py', 'r') as f:
    geo_code = f.read()
add_code_block(geo_code[:3000] + "\n... (完整代码见 exp_geometric.py)")

add_heading('4.2 图像灰度值变换 (exp_grayscale.py)', level=2)
with open('/Users/lemusakuya/VSCode/DIPExp/Exp2/exp_grayscale.py', 'r') as f:
    gray_code = f.read()
add_code_block(gray_code[:3000] + "\n... (完整代码见 exp_grayscale.py)")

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
    ['通道', '3 通道 (BGR)', '3 通道 (BGR)', ''],
]
for j, h in enumerate(data_headers):
    data_table.rows[0].cells[j].text = h
for i, row_data in enumerate(data_content):
    for j, cell_text in enumerate(row_data):
        data_table.rows[i + 1].cells[j].text = cell_text

doc.add_paragraph()

add_heading('5.2 图像几何变换实验结果', level=2)

add_para('（1）图像缩放 - 不同插值方法对比（图1）', bold=True)
add_para('本实验测试了缩小(0.5×)和放大(1.5×)两种缩放操作，分别使用 NEAREST、BILINEAR、BICUBIC 三种插值方法。PSNR 值用于评估图像质量损失，BICUBIC 插值通常提供最佳视觉效果。')
add_image('exp1_scaling.png', 5.5)

add_para('（2）图像平移 - 不同边界模式对比（图2）', bold=True)
add_para('测试了向右下(300,250)和左上(-250,380)两个方向的平移，对比了 CONSTANT（常数填充）、REFLECT（反射填充）、REPLICATE（复制填充）三种边界模式。')
add_image('exp2_translation.png', 5.5)

add_para('（3）图像旋转 - 不同角度和插值方法（图3）', bold=True)
add_para('测试了30°和45°旋转角度，对比了三种插值方法的旋转效果。还测试了以不同中心旋转和旋转+缩放组合的效果。')
add_image('exp3_rotation.png', 5.5)
add_image('exp3_rotation_special.png', 5.5)

add_para('（4）仿射变换（图4）', bold=True)
add_para('通过三对对应点定义仿射变换矩阵，对比了三种插值方法的效果。仿射变换保持了直线的平行性。')
add_image('exp4_affine.png', 5.5)

add_para('（5）透视变换（图5）', bold=True)
add_para('通过四对对应点定义透视变换矩阵，实现图像的透视校正，可恢复倾斜拍摄的矩形物体。')
add_image('exp5_perspective.png', 5.5)

add_heading('5.3 图像灰度值变换实验结果', level=2)

add_para('（1）线性灰度变换（图6）', bold=True)
add_para('验证了 s = a·r + b 公式。通过调整对比度系数 a 和亮度偏移 b，观察不同参数组合对图像视觉效果的影响。')
add_image('exp6_linear_transform.png', 5.5)
add_image('exp6_linear_curves.png', 4.0)

add_para('（2）非线性灰度变换（图7）', bold=True)
add_para('对低照度图像应用对数变换、S型曲线变换和自适应伽马校正。对数变换扩展了暗部细节，自适应伽马校正根据像素亮度动态调整伽马值，效果优于单一伽马值。')
add_image('exp7_nonlinear_transform.png', 5.5)
add_image('exp7_nonlinear_normal.png', 5.5)

add_para('（3）分段线性变换 - 对比度拉伸（图8）', bold=True)
add_para('通过定义不同的分段点，实现了标准对比度拉伸、二值化类效果和低对比度效果。展示了变换前后的直方图变化。')
add_image('exp8_piecewise_linear.png', 5.5)
add_image('exp8_piecewise_histogram.png', 5.0)

add_para('（4）局部自适应伽马校正（图9）', bold=True)
add_para('基于局部亮度动态调整每个图像块的伽马值：暗区使用较小的伽马值增强细节，亮区使用较大的伽马值抑制过曝。相比全局伽马校正，局部自适应方法更好地保留了图像各区域的细节。')
add_image('exp9_adaptive_gamma.png', 5.5)

add_para('（5）YUV空间色彩保持增强（图10）', bold=True)
add_para('在YUV色彩空间仅对亮度Y通道进行伽马校正，保持UV色度通道不变。这样可以增强图像亮度的同时保持原始色彩信息，避免RGB空间直接处理导致的色彩失真。')
add_image('exp10_yuv_enhance.png', 5.5)

add_para('（6）综合对比分析（图11）', bold=True)
add_para('将所有灰度变换方法在同一张图中进行对比，包括变换曲线和直方图分析，便于直观比较各种方法的差异。')
add_image('exp11_comprehensive.png', 5.5)

# ================================================================
# 六、实验分析与讨论
# ================================================================
add_heading('实验分析与讨论', level=1)

add_para('1. 几何变换分析：', bold=True)
add_para('在图像缩放中，INTER_CUBIC（双三次插值）相比 INTER_LINEAR（双线性插值）和 INTER_NEAREST（最近邻插值）能提供更平滑的缩放效果，PSNR 值也最高，但计算开销最大。对于缩小操作，INTER_AREA 插值方法效果最好。', indent=True)
add_para('在图像平移中，BORDER_REFLECT（反射填充）和 BORDER_REPLICATE（复制填充）相比 CONSTANT（常数填充）能产生更自然的边界效果，适用于图像拼接等场景。', indent=True)
add_para('在图像旋转中，为了确保旋转后的图像不被裁剪，需要根据旋转角度重新计算输出图像的宽度和高度，并调整变换矩阵中的平移参数。', indent=True)

add_para('2. 灰度变换分析：', bold=True)
add_para('线性变换通过调整参数 a 和 b 可以分别控制图像的对比度和亮度。当 a > 1 时对比度增强，a < 1 时对比度减弱。正值 b 增加亮度，负值 b 降低亮度。线性变换对所有灰度级一视同仁，不会改变图像固有的灰度分布规律。', indent=True)
add_para('非线性变换中，对数变换（s = c·log(1+r)）能够显著扩展暗部细节，对于低照度图像增强效果明显。S型曲线变换可以同时增强暗部和亮部。幂律（伽马）变换通过调整 γ 值可以灵活地控制不同亮度区域的增强程度，是最常用的非线性变换方法之一。', indent=True)
add_para('自适应伽马校正相比全局伽马校正具有明显优势。它根据局部区域的亮度动态计算合适的伽马值，暗区域使用较小的伽马值以增强可见度，亮区域使用较大的伽马值以防止过曝，从而在整幅图像中获得均衡的增强效果。', indent=True)
add_para('YUV空间色彩保持增强方法通过在YUV空间仅处理亮度通道，成功避免了传统RGB空间灰度变换可能导致的色彩失真问题，保持了原始图像的色调和饱和度信息。', indent=True)

# ================================================================
# 七、总结与心得体会
# ================================================================
add_heading('总结与心得体会', level=1)

add_para('通过本次实验，我对 OpenCV 中的图像几何变换和灰度值变换有了全面的理解和掌握，具体收获如下：')
add_para('')
add_para('1. 掌握了图像几何变换的核心概念和实现方法。理解了缩放、平移、旋转、仿射变换和透视变换的数学原理及 OpenCV 实现。学会了 cv2.warpAffine() 和 cv2.warpPerspective() 的使用，理解了 2×3 和 3×3 变换矩阵的作用。')
add_para('')
add_para('2. 深入理解了灰度值变换的理论基础。通过实验验证了冈萨雷斯教材中的线性变换（s = a·r + b）、对数变换（s = c·log(1+r)）和幂律变换（s = c·r^γ）等理论公式，加深了对灰度映射关系的理解。')
add_para('')
add_para('3. 学会了通过直方图分析来评估变换效果。直方图能够直观地反映图像灰度分布的变化，是评估灰度变换效果的重要工具。不同变换方法对直方图的影响各不相同。')
add_para('')
add_para('4. 认识到不同变换方法的适用场景。对数变换和伽马校正适用于低照度图像增强；分段线性变换适用于对比度拉伸；局部自适应方法在保持细节方面优于全局方法；YUV空间处理能有效保持色彩信息。')
add_para('')
add_para('5. 在代码改进方面，本实验将教材中的交互式显示（cv2.imshow/waitKey）改进为自动保存结果的方式（Matplotlib savefig），更适合批量实验和报告生成，提高了实验效率。同时添加了综合对比图，便于直观比较不同变换方法的效果差异。')

# ---- 保存文档 ----
doc.save(REPORT_PATH)
print(f"实验报告已保存至: {REPORT_PATH}")
