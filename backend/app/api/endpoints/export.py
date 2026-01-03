from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from io import BytesIO
from typing import List, Dict, Any
from urllib.parse import quote
import fitz  # PyMuPDF
from docx import Document
from docx.shared import Pt, Cm, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from app.core.database import get_db
from app.models.user import User
from app.models.case import Case, UploadedFile, Evidence
from app.services.auth import get_current_user

router = APIRouter()


def set_cell_border(cell, **kwargs):
    """设置单元格边框"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = f'w:{edge}'
            element = OxmlElement(tag)
            element.set(qn('w:val'), edge_data.get('val', 'single'))
            element.set(qn('w:sz'), str(edge_data.get('sz', 4)))
            element.set(qn('w:color'), edge_data.get('color', '000000'))
            tcBorders.append(element)
    tcPr.append(tcBorders)


@router.get("/word/{case_id}")
async def export_word(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """导出 Word 证据清单（法院模板格式）"""
    # 验证案件
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    # 获取证据列表（按关联度排序，只导出相关证据）
    evidences = db.query(Evidence).filter(
        Evidence.case_id == case_id,
        Evidence.confidence_score >= 0.3  # 只导出相关证据
    ).order_by(Evidence.confidence_score.desc()).all()
    
    if not evidences:
        raise HTTPException(status_code=400, detail="暂无证据数据")
    
    # 创建 Word 文档
    doc = Document()
    
    # 设置默认字体
    doc.styles['Normal'].font.name = '宋体'
    doc.styles['Normal']._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    
    # 标题
    title = doc.add_paragraph()
    title_run = title.add_run('证 据 清 单')
    title_run.font.size = Pt(18)
    title_run.font.bold = True
    title_run.font.name = '黑体'
    title_run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # 案件信息
    case_info = doc.add_paragraph()
    case_info.add_run(f'案件名称：{case.name}')
    case_info.alignment = WD_ALIGN_PARAGRAPH.LEFT
    
    doc.add_paragraph()  # 空行
    
    # 创建表格（4列：序号、证据名称、证明目的、页码）
    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # 表头
    header_cells = table.rows[0].cells
    headers = ['序号', '证据名称', '证明目的', '页码']
    for i, header in enumerate(headers):
        header_cells[i].text = header
        header_cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        header_cells[i].paragraphs[0].runs[0].font.bold = True
        # 设置边框
        set_cell_border(
            header_cells[i],
            top={"sz": 12, "val": "single", "color": "000000"},
            bottom={"sz": 12, "val": "single", "color": "000000"},
            left={"sz": 12, "val": "single", "color": "000000"},
            right={"sz": 12, "val": "single", "color": "000000"},
        )
    
    # 设置列宽
    widths = [Cm(1.5), Cm(5), Cm(8), Cm(2)]
    for i, width in enumerate(widths):
        table.columns[i].width = width
    
    # 预先计算每个证据在PDF合集中的实际页码
    current_page = 2  # 封面是第1页，证据从第2页开始
    page_mapping = {}  # {evidence_id: start_page}
    
    for evidence in evidences:
        page_mapping[evidence.id] = current_page
        # 获取该证据PDF的实际页数
        file_obj = db.query(UploadedFile).filter(UploadedFile.id == evidence.file_id).first()
        page_count = 1
        if file_obj and file_obj.file_path:
            try:
                src_pdf = fitz.open(file_obj.file_path)
                page_count = len(src_pdf)
                src_pdf.close()
            except:
                pass
        current_page += page_count
    
    # 填充数据
    for idx, evidence in enumerate(evidences, 1):
        row = table.add_row()
        cells = row.cells
        
        # 序号
        cells[0].text = str(idx)
        cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 证据名称
        cells[1].text = evidence.evidence_name or ''
        
        # 证明目的
        cells[2].text = evidence.proof_purpose or ''
        
        # 页码（使用计算出的PDF合集页码）
        page_num = page_mapping.get(evidence.id, idx + 1)
        cells[3].text = str(page_num)
        cells[3].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # 设置边框
        for cell in cells:
            set_cell_border(
                cell,
                top={"sz": 4, "val": "single", "color": "000000"},
                bottom={"sz": 4, "val": "single", "color": "000000"},
                left={"sz": 4, "val": "single", "color": "000000"},
                right={"sz": 4, "val": "single", "color": "000000"},
            )
    
    # 保存到内存
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    filename = f"{case.name}_证据清单.docx"
    encoded_filename = quote(filename)
    
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        }
    )


@router.get("/pdf/{case_id}")
async def export_pdf(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """导出 PDF 证据合集（美化封面 + 证据页眉 + 居中页码）"""
    # 验证案件
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    # 获取证据列表（按关联度排序，只包含相关证据）
    evidences = db.query(Evidence).filter(
        Evidence.case_id == case_id,
        Evidence.confidence_score >= 0.3  # 只导出相关证据
    ).order_by(Evidence.confidence_score.desc()).all()
    
    if not evidences:
        raise HTTPException(status_code=400, detail="暂无证据数据")
    
    # 创建输出 PDF
    output_pdf = fitz.open()
    
    # ============ 1. 创建美化封面页 ============
    cover_page = output_pdf.new_page(width=595, height=842)  # A4 尺寸
    
    # 封面标题（居中，大字）
    title_rect = fitz.Rect(50, 120, 545, 180)
    cover_page.insert_textbox(
        title_rect,
        "证 据 合 集",
        fontsize=28,
        fontname="china-s",
        align=fitz.TEXT_ALIGN_CENTER
    )
    
    # 案件信息（居中）
    info_rect = fitz.Rect(50, 200, 545, 280)
    case_info = f"案件名称：{case.name}\n\n证据数量：{len(evidences)} 项"
    cover_page.insert_textbox(
        info_rect,
        case_info,
        fontsize=14,
        fontname="china-s",
        align=fitz.TEXT_ALIGN_CENTER
    )
    
    # 分隔线
    cover_page.draw_line(fitz.Point(100, 300), fitz.Point(495, 300), color=(0, 0, 0), width=0.5)
    
    # 目录标题
    toc_title_rect = fitz.Rect(50, 320, 545, 350)
    cover_page.insert_textbox(
        toc_title_rect,
        "目    录",
        fontsize=16,
        fontname="china-s",
        align=fitz.TEXT_ALIGN_CENTER
    )
    
    # 预先计算每个证据的页码
    current_page = 2  # 封面是第1页，内容从第2页开始
    page_mapping = {}  # {evidence_id: (start_page, page_count)}
    evidence_info = []  # [(idx, name, start_page)]
    
    for idx, evidence in enumerate(evidences, 1):
        file_obj = db.query(UploadedFile).filter(UploadedFile.id == evidence.file_id).first()
        page_count = 1
        if file_obj and file_obj.file_path:
            try:
                src_pdf = fitz.open(file_obj.file_path)
                page_count = len(src_pdf)
                src_pdf.close()
            except:
                pass
        
        page_mapping[evidence.id] = (current_page, page_count)
        evidence_info.append((idx, evidence.evidence_name, current_page))
        current_page += page_count
    
    # 绘制目录（标准目录格式：序号. 名称 ............... 页码）
    toc_y = 370
    for idx, name, start_page in evidence_info:
        # 限制名称长度
        display_name = name if len(name) <= 25 else name[:22] + "..."
        
        # 序号和名称（左对齐）
        left_text = f"证据{idx}  {display_name}"
        cover_page.insert_text(
            (60, toc_y),
            left_text,
            fontsize=11,
            fontname="china-s"
        )
        
        # 页码（右对齐）
        page_text = str(start_page)
        text_width = fitz.get_text_length(page_text, fontsize=11)
        cover_page.insert_text(
            (520 - text_width, toc_y),
            page_text,
            fontsize=11,
            fontname="helv"
        )
        
        # 点线连接
        name_width = fitz.get_text_length(left_text, fontsize=11, fontname="china-s")
        dots_start = 60 + name_width + 10
        dots_end = 520 - text_width - 10
        if dots_end > dots_start:
            dots = "." * int((dots_end - dots_start) / 3)
            cover_page.insert_text(
                (dots_start, toc_y),
                dots,
                fontsize=11,
                fontname="helv"
            )
        
        toc_y += 22
        if toc_y > 750:  # 防止超出页面
            break
    
    # ============ 2. 合并证据文件并添加页眉 ============
    evidence_page_ranges = {}  # {evidence_id: (global_start, global_end)}
    current_global_page = 1  # 封面之后开始计数
    
    for idx, evidence in enumerate(evidences, 1):
        file_obj = db.query(UploadedFile).filter(UploadedFile.id == evidence.file_id).first()
        if file_obj and file_obj.file_path:
            try:
                src_pdf = fitz.open(file_obj.file_path)
                start_page = len(output_pdf)
                output_pdf.insert_pdf(src_pdf)
                end_page = len(output_pdf)
                
                # 记录该证据在合并后PDF中的页码范围
                evidence_page_ranges[evidence.id] = (start_page, end_page, idx, evidence.evidence_name)
                
                src_pdf.close()
            except Exception as e:
                print(f"无法合并文件 {file_obj.original_name}: {e}")
                continue
    
    # ============ 3. 添加页眉和页脚 ============
    total_pages = len(output_pdf)
    for page_num in range(total_pages):
        page = output_pdf[page_num]
        rect = page.rect
        
        # 页脚：居中页码
        footer_text = f"- {page_num + 1} -"
        text_length = fitz.get_text_length(footer_text, fontsize=10)
        x = (rect.width - text_length) / 2
        y = rect.height - 25
        page.insert_text((x, y), footer_text, fontsize=10, fontname="helv")
        
        # 页眉：证据编号（跳过封面）
        if page_num > 0:
            for eid, (start, end, idx, name) in evidence_page_ranges.items():
                if start <= page_num < end:
                    # 页眉格式：【证据N】+ 完整名称
                    # 限制名称最多35个字符
                    display_name = name if len(name) <= 35 else name[:32] + "..."
                    header_text = f"【证据{idx}】{display_name}"
                    
                    # 使用textbox替代insert_text，解决数字间距问题
                    header_rect = fitz.Rect(40, 10, rect.width - 40, 26)
                    page.insert_textbox(
                        header_rect,
                        header_text,
                        fontsize=10,
                        fontname="china-ss",  # 使用宋体变体，数字间距更正常
                        align=fitz.TEXT_ALIGN_LEFT
                    )
                    # 页眉下划线
                    page.draw_line(
                        fitz.Point(40, 28),
                        fitz.Point(rect.width - 40, 28),
                        color=(0.6, 0.6, 0.6),
                        width=0.5
                    )
                    break
    
    # 更新数据库中的页码信息
    for evidence in evidences:
        if evidence.id in page_mapping:
            evidence.page_number = page_mapping[evidence.id][0]
    db.commit()
    
    # 保存到内存
    buffer = BytesIO()
    output_pdf.save(buffer)
    output_pdf.close()
    buffer.seek(0)
    
    filename = f"{case.name}_证据合集.pdf"
    encoded_filename = quote(filename)
    
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        }
    )
