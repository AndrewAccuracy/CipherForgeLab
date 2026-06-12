from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


WIDE_LAYOUT = (13.333, 7.5)
BG = RGBColor(245, 248, 252)
NAVY = RGBColor(18, 44, 78)
BLUE = RGBColor(45, 109, 246)
TEAL = RGBColor(39, 174, 161)
ORANGE = RGBColor(242, 153, 74)
DARK = RGBColor(33, 37, 41)
MID = RGBColor(96, 108, 128)
WHITE = RGBColor(255, 255, 255)
LIGHT = RGBColor(231, 238, 247)


def set_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title(slide, title, subtitle=None):
    title_box = slide.shapes.add_textbox(Inches(0.65), Inches(0.4), Inches(9.8), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Microsoft YaHei"
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = NAVY
    if subtitle:
        sub_box = slide.shapes.add_textbox(Inches(0.68), Inches(1.0), Inches(10.8), Inches(0.45))
        p = sub_box.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = subtitle
        r.font.name = "Microsoft YaHei"
        r.font.size = Pt(10.5)
        r.font.color.rgb = MID


def add_footer(slide, page_num):
    box = slide.shapes.add_textbox(Inches(12.3), Inches(7.0), Inches(0.5), Inches(0.2))
    p = box.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    r = p.add_run()
    r.text = str(page_num)
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.color.rgb = MID


def add_bullets(slide, items, left=0.9, top=1.6, width=5.3, height=4.8, font_size=18, color=DARK):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(font_size)
        p.font.color.rgb = color
        p.line_spacing = 1.25
        p.space_after = Pt(8)


def add_highlight_box(slide, title, lines, left, top, width, height, accent=BLUE):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = LIGHT
    shape.line.width = Pt(1.2)

    stripe = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(left),
        Inches(top),
        Inches(0.12),
        Inches(height),
    )
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.18), Inches(width - 0.3), Inches(0.35))
    p = title_box.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Microsoft YaHei"
    r.font.size = Pt(15)
    r.font.bold = True
    r.font.color.rgb = NAVY

    content = slide.shapes.add_textbox(Inches(left + 0.22), Inches(top + 0.58), Inches(width - 0.35), Inches(height - 0.7))
    tf = content.text_frame
    tf.word_wrap = True
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(12.5)
        p.font.color.rgb = DARK
        p.space_after = Pt(6)


def add_table(slide, headers, rows, left, top, width, height):
    table = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height)).table
    col_width = width / len(headers)
    for idx in range(len(headers)):
        table.columns[idx].width = Inches(col_width)

    for idx, value in enumerate(headers):
        cell = table.cell(0, idx)
        cell.text = value
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(12.5)
        p.font.bold = True
        p.font.color.rgb = WHITE

    for r_idx, row in enumerate(rows, start=1):
        for c_idx, value in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.text = value
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 else LIGHT
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Microsoft YaHei"
            p.font.size = Pt(11.5)
            p.font.color.rgb = DARK
            p.alignment = PP_ALIGN.CENTER


def add_process(slide, labels, left=0.85, top=2.5, width=11.5, height=1.15):
    step_w = width / len(labels)
    for idx, label in enumerate(labels):
        x = left + idx * step_w
        shape = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
            Inches(x),
            Inches(top),
            Inches(step_w - 0.18),
            Inches(height),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = WHITE
        shape.line.color.rgb = BLUE if idx in (1, 2) else LIGHT
        shape.line.width = Pt(1.4)
        tf = shape.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = label
        r.font.name = "Microsoft YaHei"
        r.font.size = Pt(13)
        r.font.bold = True
        r.font.color.rgb = NAVY
        if idx < len(labels) - 1:
            arrow = slide.shapes.add_shape(
                MSO_AUTO_SHAPE_TYPE.CHEVRON,
                Inches(x + step_w - 0.22),
                Inches(top + 0.32),
                Inches(0.22),
                Inches(0.42),
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = TEAL
            arrow.line.fill.background()


def add_code_box(slide, title, lines, left, top, width, height, accent=ORANGE):
    add_highlight_box(slide, title, [], left, top, width, height, accent)
    box = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.55), Inches(width - 0.35), Inches(height - 0.7))
    tf = box.text_frame
    tf.word_wrap = True
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Consolas"
        p.font.size = Pt(10.5)
        p.font.color.rgb = DARK
        p.space_after = Pt(2)


def build_presentation(output_path):
    prs = Presentation()
    prs.slide_width = Inches(WIDE_LAYOUT[0])
    prs.slide_height = Inches(WIDE_LAYOUT[1])

    # 1 Cover
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, NAVY)
    band = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, Inches(0), Inches(5.55), Inches(13.333), Inches(1.95))
    band.fill.solid()
    band.fill.fore_color.rgb = RGBColor(12, 32, 58)
    band.line.fill.background()
    box = slide.shapes.add_textbox(Inches(0.8), Inches(1.05), Inches(8.7), Inches(1.6))
    p = box.text_frame.paragraphs[0]
    r = p.add_run()
    r.text = "网络信息安全密码算法实验平台\n设计与实现"
    r.font.name = "Microsoft YaHei"
    r.font.size = Pt(28)
    r.font.bold = True
    r.font.color.rgb = WHITE
    p.space_after = Pt(8)
    p2 = box.text_frame.add_paragraph()
    p2.text = "课程项目答辩 PPT"
    p2.font.name = "Arial"
    p2.font.size = Pt(15)
    p2.font.color.rgb = RGBColor(176, 212, 255)
    add_highlight_box(
        slide,
        "项目关键词",
        ["密码算法统一实现", "HTTP 接口调用", "可见可测实验平台", "FastAPI + Python"],
        9.55,
        1.15,
        2.7,
        2.45,
        accent=TEAL,
    )
    footer = slide.shapes.add_textbox(Inches(0.85), Inches(6.15), Inches(6.5), Inches(0.7))
    tf = footer.text_frame
    for idx, txt in enumerate(["课程名称：网络信息安全", "项目名称：网络信息安全密码算法实验平台设计与实现", "日期：2026 年 4 月"]):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = txt
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(13)
        p.font.color.rgb = WHITE

    # 2 Background
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "01 研究背景", "为什么要做这样一个密码算法实验平台")
    add_bullets(
        slide,
        [
            "密码技术是网络信息安全的底层支撑，广泛应用于登录认证、数据传输、文件保护和身份签名。",
            "教学场景常常需要同时覆盖对称加密、哈希、公钥密码、签名与接口调用。",
            "课程项目不仅要求算法实现，还要求结果可展示、接口可调用、过程可验证。",
        ],
    )
    add_highlight_box(slide, "典型应用场景", ["HTTPS 通信", "口令派生与存储", "消息完整性校验", "数字签名与身份认证"], 7.0, 1.8, 5.2, 2.05, TEAL)
    add_highlight_box(slide, "课程答辩关注点", ["实现是否完整", "接口是否统一", "测试是否充分", "报告与展示是否清晰"], 7.0, 4.05, 5.2, 1.9, ORANGE)
    add_footer(slide, 2)

    # 3 Problem
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "02 问题提出", "围绕作业要求，需要解决哪些实际问题")
    add_table(
        slide,
        ["现有痛点", "对课程实验的影响", "本项目对应思路"],
        [
            ["算法实现分散", "不利于统一演示与维护", "按模块统一封装"],
            ["输入输出格式不统一", "测试与比对成本高", "统一 JSON 返回格式"],
            ["缺少第三方调用方式", "接口部分难以展示", "提供 FastAPI / Swagger / curl"],
            ["只跑 happy path", "完整性和工程性不足", "补充异常处理与测试"],
        ],
        0.8,
        1.75,
        11.8,
        3.45,
    )
    add_highlight_box(slide, "核心问题", ["如何把多类密码算法做成一个可运行、可测试、可调用、可汇报的统一系统。"], 0.9, 5.55, 11.5, 0.95, BLUE)
    add_footer(slide, 3)

    # 4 Goals
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "03 项目目标与作业要求", "用系统化方式满足课程项目评分点")
    add_process(slide, ["多类算法实现", "统一接口封装", "输入输出可见", "自动化测试", "报告与答辩支撑"], top=2.0)
    add_table(
        slide,
        ["要求", "本项目落实方式"],
        [
            ["算法实现", "覆盖编码、哈希、HMAC、PBKDF2、AES、SM4、RC6、RSA、ECC、ECDSA"],
            ["支持接口调用", "基于 FastAPI 提供 HTTP JSON 接口与 Swagger 文档"],
            ["执行结果可展示", "统一返回 code/message/algorithm/data"],
            ["支持测试验证", "提供 pytest 用例与接口样例"],
            ["形成完整材料", "同步产出 README、报告草稿、PPT"],
        ],
        1.0,
        3.3,
        11.2,
        2.6,
    )
    add_footer(slide, 4)

    # 5 Overall solution
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "04 系统总体方案", "平台采用 Python + FastAPI + 模块化算法封装")
    add_bullets(
        slide,
        [
            "以 FastAPI 作为接口框架，负责参数校验、路由分发和 Swagger 自动文档。",
            "以 Crypto Core 作为算法核心层，实现各类密码算法逻辑。",
            "以统一响应和异常处理机制保证第三方调用体验一致。",
        ],
        left=0.9,
        top=1.7,
        width=5.2,
        height=2.9,
        font_size=16,
    )
    add_process(slide, ["Client", "FastAPI API", "Schema 校验", "Crypto Core", "JSON Result"], left=0.8, top=4.05, width=11.8, height=1.05)
    add_highlight_box(slide, "总体定位", ["不是单一算法演示，而是面向课程实验的密码算法统一实现与接口服务平台。"], 7.1, 1.8, 5.0, 1.6, TEAL)
    add_footer(slide, 5)

    # 6 Architecture
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "05 系统架构设计", "分层结构便于开发、测试和后续扩展")
    layers = [
        ("展示与调用层", "Swagger / curl / 第三方程序", BLUE),
        ("接口与校验层", "FastAPI 路由 + Pydantic Schema", TEAL),
        ("算法核心层", "Encoding / Hash / HMAC / AES / SM4 / RC6 / RSA / ECC / ECDSA", ORANGE),
        ("公共工具层", "Padding / Encoding Utils / Errors / Response", RGBColor(155, 89, 182)),
        ("测试与文档层", "pytest / docs / report / demo", RGBColor(112, 120, 130)),
    ]
    y = 1.6
    for title, desc, color in layers:
        shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(y), Inches(10.9), Inches(0.78))
        shape.fill.solid()
        shape.fill.fore_color.rgb = WHITE
        shape.line.color.rgb = color
        shape.line.width = Pt(2.0)
        tx = slide.shapes.add_textbox(Inches(1.35), Inches(y + 0.1), Inches(10.4), Inches(0.5))
        p = tx.text_frame.paragraphs[0]
        p.text = f"{title}：{desc}"
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(16)
        p.font.color.rgb = DARK
        y += 0.95
    add_footer(slide, 6)

    # 7 modules
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "06 功能模块设计", "按功能域组织算法，更适合测试与汇报")
    add_table(
        slide,
        ["模块", "已实现功能"],
        [
            ["编码模块", "Base64 编解码，UTF-8 编码展示与解码"],
            ["哈希模块", "SHA1，SHA256，SHA3-256，RIPEMD160"],
            ["消息认证模块", "HMAC-SHA1，HMAC-SHA256"],
            ["密钥派生模块", "PBKDF2-HMAC-SHA256"],
            ["对称加密模块", "AES-CBC，SM4-CBC，RC6-CBC"],
            ["公钥密码模块", "RSA-1024，ECC-160（secp160r1）"],
            ["数字签名模块", "RSA-SHA1，ECDSA"],
        ],
        0.8,
        1.75,
        11.8,
        4.2,
    )
    add_footer(slide, 7)

    # 8 key implementation
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "07 关键算法实现", "选取三类代表算法说明实现思路")
    add_highlight_box(slide, "哈希代表：SHA256", ["输入：任意长度消息", "处理：摘要运算", "输出：64 位十六进制摘要"], 0.8, 1.75, 3.8, 2.0, BLUE)
    add_highlight_box(slide, "对称加密代表：AES / SM4 / RC6", ["输入：明文 + 密钥 + IV", "模式：CBC", "填充：PKCS7", "输出：Base64 密文"], 4.75, 1.75, 3.8, 2.0, TEAL)
    add_highlight_box(slide, "签名代表：RSA / ECDSA", ["输入：消息 + 私钥", "处理：摘要后签名", "输出：签名结果", "公钥验签返回 valid"], 8.7, 1.75, 3.8, 2.0, ORANGE)
    add_process(slide, ["参数输入", "算法执行", "结果编码", "JSON 返回"], left=1.25, top=4.35, width=10.8, height=1.0)
    add_highlight_box(slide, "说明", ["本项目实现重点放在统一封装、流程展示和实验验证，适合课程系统答辩。"], 1.2, 5.6, 10.8, 0.9, RGBColor(155, 89, 182))
    add_footer(slide, 8)

    # 9 interface
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "08 接口设计", "第三方程序可以通过 HTTP JSON 方式直接调用")
    add_bullets(
        slide,
        [
            "接口风格：REST + JSON",
            "主要请求方式：POST",
            "自动文档：Swagger `/docs`",
            "调用方式：浏览器、curl、Postman、第三方程序",
        ],
        left=0.9,
        top=1.7,
        width=4.7,
        height=3.0,
        font_size=16,
    )
    add_code_box(
        slide,
        "统一返回格式",
        [
            "{",
            '  "code": 200,',
            '  "message": "success",',
            '  "algorithm": "SHA256",',
            '  "data": {"input": "hello", "output": "2cf24d..."}',
            "}",
        ],
        6.0,
        1.7,
        5.6,
        2.65,
        accent=BLUE,
    )
    add_table(
        slide,
        ["状态码", "含义"],
        [["200", "执行成功"], ["400", "参数错误"], ["500", "内部执行错误"]],
        6.0,
        4.7,
        4.2,
        1.45,
    )
    add_footer(slide, 9)

    # 10 test
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "09 测试与运行结果", "通过自动化测试验证功能正确性与接口可用性")
    add_table(
        slide,
        ["测试类型", "覆盖内容"],
        [
            ["单元测试", "编码、哈希、HMAC、PBKDF2、AES、SM4、RC6、RSA、ECC、ECDSA"],
            ["接口测试", "SHA256、AES、SM4、RC6、ECDSA 等典型 API"],
            ["一致性测试", "加密解密还原原文，签名验签返回有效"],
            ["错误处理", "参数不合法时返回统一错误信息"],
        ],
        0.85,
        1.8,
        11.5,
        2.55,
    )
    add_highlight_box(slide, "当前测试结果", ["19 passed in 0.44s"], 0.9, 4.8, 3.4, 1.0, TEAL)
    add_code_box(
        slide,
        "命令示例",
        [".venv/bin/python -m pytest -q", "curl -X POST http://127.0.0.1:8000/api/hash/sha256", "curl -X POST http://127.0.0.1:8000/api/symmetric/aes/encrypt"],
        4.7,
        4.7,
        7.0,
        1.55,
        accent=ORANGE,
    )
    add_footer(slide, 10)

    # 11 example 1
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "10 实例展示一", "SHA256 摘要与 AES 加解密")
    add_code_box(
        slide,
        "示例 A：SHA256",
        [
            "请求：POST /api/hash/sha256",
            '参数：{"text":"hello"}',
            "结果：2cf24dba5fb0a30e26e83b2ac5b9e29e...",
        ],
        0.8,
        1.7,
        5.6,
        2.1,
        accent=BLUE,
    )
    add_code_box(
        slide,
        "示例 B：AES-CBC",
        [
            "请求：POST /api/symmetric/aes/encrypt",
            '参数：{"text":"hello aes","key":"1234567890abcdef","iv":"abcdef1234567890"}',
            '返回：{"ciphertext":"AjiUvND7c45bLbrhD62tuA=="}',
        ],
        0.8,
        4.1,
        5.6,
        2.0,
        accent=TEAL,
    )
    add_highlight_box(slide, "展示重点", ["输入明确", "输出可见", "接口可调", "算法结果可验证"], 7.0, 2.15, 4.8, 2.1, ORANGE)
    add_footer(slide, 11)

    # 12 example 2
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "11 实例展示二", "RSA、ECC-160 与 ECDSA")
    add_table(
        slide,
        ["功能", "展示内容"],
        [
            ["RSA-1024", "生成密钥 -> 公钥加密 -> 私钥解密"],
            ["ECC-160", "生成 secp160r1 私钥与公钥坐标"],
            ["ECDSA", "对消息签名 -> 返回 (r,s) -> 验签 valid = true"],
        ],
        0.8,
        1.8,
        7.0,
        2.2,
    )
    add_code_box(
        slide,
        "ECDSA 调用流程",
        [
            "1. POST /api/ecc/generate",
            "2. POST /api/ecdsa/sign",
            "3. POST /api/ecdsa/verify",
            "4. 返回 valid = true",
        ],
        8.2,
        1.9,
        4.1,
        2.0,
        accent=BLUE,
    )
    add_highlight_box(slide, "说明", ["这一页适合在最终答辩时补上 Swagger 实际截图，效果会更直观。"], 1.0, 4.7, 11.1, 0.95, TEAL)
    add_footer(slide, 12)

    # 13 summary
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, "12 总结与展望", "项目已经形成可运行、可测试、可调用的完整雏形")
    add_highlight_box(slide, "完成情况", ["实现了多类密码算法", "完成统一接口封装", "通过自动化测试验证", "支持报告与答辩展示"], 0.9, 1.8, 5.1, 2.2, BLUE)
    add_highlight_box(slide, "项目亮点", ["算法覆盖面完整", "系统结构清晰", "接口风格统一", "便于继续扩展"], 6.3, 1.8, 5.1, 2.2, TEAL)
    add_highlight_box(slide, "后续可继续完善", ["补充 Swagger 实际截图", "扩展报告到 35 页以上", "增加更多标准测试向量", "增强日志记录与前端可视化"], 0.9, 4.5, 10.5, 1.55, ORANGE)
    add_footer(slide, 13)

    prs.save(output_path)


if __name__ == "__main__":
    build_presentation("slides/网络信息安全密码算法实验平台答辩PPT.pptx")
