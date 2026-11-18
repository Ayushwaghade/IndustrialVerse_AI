import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_cell_margins(cell, top=120, bottom=120, left=160, right=160):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_page_number_to_run(run):
    fld1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instr = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fld2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fld3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    run._r.append(fld3)

def add_chapter_heading(doc, chapter_num, chapter_title):
    # Add page break before every chapter (except if at the very beginning)
    if len(doc.paragraphs) > 1:
        doc.add_page_break()
    
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    run1 = p.add_run(f"CHAPTER {chapter_num}\n")
    run1.font.name = "Times New Roman"
    run1.font.size = Pt(14)
    run1.font.bold = True

    run2 = p.add_run(chapter_title.upper())
    run2.font.name = "Times New Roman"
    run2.font.size = Pt(14)
    run2.font.bold = True

    # Horizontal divider rule under chapter title
    p_div = doc.add_paragraph()
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_div.paragraph_format.space_before = Pt(2)
    p_div.paragraph_format.space_after = Pt(14)
    r_div = p_div.add_run("─" * 45)
    r_div.font.name = "Times New Roman"
    r_div.font.size = Pt(10)
    r_div.font.color.rgb = RGBColor(140, 140, 140)

def add_heading_1(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text.upper())
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.font.bold = True

def add_heading_2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.font.bold = True

def add_heading_3(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    run.font.italic = True
    run.font.bold = True

def add_paragraph(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Inches(0.5)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    return p

def add_bullet_point(doc, bold_prefix, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.left_indent = Inches(0.5)
    p.paragraph_format.first_line_indent = Inches(-0.25)
    
    r_bullet = p.add_run("• ")
    r_bullet.font.name = "Times New Roman"
    r_bullet.font.size = Pt(12)
    r_bullet.font.bold = True
    
    if bold_prefix:
        r_pre = p.add_run(bold_prefix + ": ")
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.font.bold = True
    
    r_text = p.add_run(text)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(12)
    return p

def add_table(doc, headers, rows_data, caption, col_widths=None):
    # Caption on Top
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(10)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(11)
    r_cap.font.bold = True

    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Header Row
    hdr_cells = table.rows[0].cells
    for i, h_text in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(h_text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(10)
        r.font.bold = True
        set_cell_background(hdr_cells[i], "E8EEF5")
        set_cell_margins(hdr_cells[i])

    # Data Rows
    for r_idx, row_values in enumerate(rows_data):
        row_cells = table.rows[r_idx + 1].cells
        bg_color = "FAFBFC" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_values):
            row_cells[c_idx].text = ""
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(str(val))
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
            set_cell_background(row_cells[c_idx], bg_color)
            set_cell_margins(row_cells[c_idx])

    # Set Column Widths if provided
    if col_widths and len(col_widths) == len(headers):
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)

    # Space after table
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(4)
    p_sp.paragraph_format.space_after = Pt(6)

def add_mermaid_figure(doc, mermaid_code, caption, description=None):
    # Bordered container box for Mermaid code
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F8FAFC")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    cell.width = Inches(5.8)

    p_header = cell.paragraphs[0]
    p_header.paragraph_format.space_before = Pt(2)
    p_header.paragraph_format.space_after = Pt(4)
    r_hdr = p_header.add_run("MERMAID ARCHITECTURE / FLOW DIAGRAM CODE:")
    r_hdr.font.name = "Times New Roman"
    r_hdr.font.size = Pt(9)
    r_hdr.font.bold = True
    r_hdr.font.color.rgb = RGBColor(70, 90, 120)

    p_code = cell.add_paragraph()
    p_code.paragraph_format.space_before = Pt(2)
    p_code.paragraph_format.space_after = Pt(4)
    p_code.paragraph_format.line_spacing = 1.05
    r_code = p_code.add_run(mermaid_code.strip())
    r_code.font.name = "Courier New"
    r_code.font.size = Pt(9)

    if description:
        p_desc = cell.add_paragraph()
        p_desc.paragraph_format.space_before = Pt(4)
        p_desc.paragraph_format.space_after = Pt(2)
        r_desc = p_desc.add_run(f"Diagram Notes: {description}")
        r_desc.font.name = "Times New Roman"
        r_desc.font.size = Pt(9)
        r_desc.font.italic = True

    # Caption at bottom
    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(4)
    p_cap.paragraph_format.space_after = Pt(10)
    r_cap = p_cap.add_run(caption)
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(11)
    r_cap.font.bold = True

def add_formula_block(doc, title, plain_words, formula_text, variable_defs, practical_example=None):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F7F9FB")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    cell.width = Inches(5.8)

    # Title
    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(2)
    p0.paragraph_format.space_after = Pt(4)
    r0 = p0.add_run(f"FORMULATION: {title.upper()}")
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(10)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(30, 60, 110)

    # Plain English
    p1 = cell.add_paragraph()
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(4)
    p1.paragraph_format.line_spacing = 1.25
    r1_pre = p1.add_run("In Plain English: ")
    r1_pre.font.name = "Times New Roman"
    r1_pre.font.size = Pt(10)
    r1_pre.font.bold = True
    r1_txt = p1.add_run(plain_words)
    r1_txt.font.name = "Times New Roman"
    r1_txt.font.size = Pt(10)

    # Display Math Box
    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(4)
    p2.paragraph_format.space_after = Pt(6)
    r2 = p2.add_run(formula_text)
    r2.font.name = "Courier New"
    r2.font.size = Pt(10)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(180, 40, 20)

    # Variable Definitions in Words
    p3 = cell.add_paragraph()
    p3.paragraph_format.space_before = Pt(2)
    p3.paragraph_format.space_after = Pt(4)
    p3.paragraph_format.line_spacing = 1.2
    r3_pre = p3.add_run("Variable Definitions & Physical Units in Words:\n")
    r3_pre.font.name = "Times New Roman"
    r3_pre.font.size = Pt(9.5)
    r3_pre.font.bold = True
    for item in variable_defs:
        r3_it = p3.add_run(f"   • {item}\n")
        r3_it.font.name = "Times New Roman"
        r3_it.font.size = Pt(9.5)

    if practical_example:
        p4 = cell.add_paragraph()
        p4.paragraph_format.space_before = Pt(2)
        p4.paragraph_format.space_after = Pt(2)
        p4.paragraph_format.line_spacing = 1.2
        r4_pre = p4.add_run("Real Factory Example: ")
        r4_pre.font.name = "Times New Roman"
        r4_pre.font.size = Pt(9.5)
        r4_pre.font.bold = True
        r4_txt = p4.add_run(practical_example)
        r4_txt.font.name = "Times New Roman"
        r4_txt.font.size = Pt(9.5)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(2)
    p_sp.paragraph_format.space_after = Pt(4)

def add_screenshot_placeholder(doc, s_num, title, location, visual_elements, tech_description):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.rows[0].cells[0]
    set_cell_background(cell, "F4F6F9")
    set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
    cell.width = Inches(5.8)

    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(2)
    p0.paragraph_format.space_after = Pt(4)
    r0 = p0.add_run(f"SCREENSHOT ATTACHMENT BOX — SCREENSHOT {s_num}: {title.upper()}")
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(10)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(15, 45, 90)

    p1 = cell.add_paragraph()
    p1.paragraph_format.space_before = Pt(2)
    p1.paragraph_format.space_after = Pt(4)
    r1_pre = p1.add_run("Screen Location / Navigation Route: ")
    r1_pre.font.name = "Times New Roman"
    r1_pre.font.size = Pt(9.5)
    r1_pre.font.bold = True
    r1_txt = p1.add_run(location)
    r1_txt.font.name = "Times New Roman"
    r1_txt.font.size = Pt(9.5)

    p2 = cell.add_paragraph()
    p2.paragraph_format.space_before = Pt(2)
    p2.paragraph_format.space_after = Pt(4)
    p2.paragraph_format.line_spacing = 1.2
    r2_pre = p2.add_run("Exact Visual Elements to Capture in the Image:\n")
    r2_pre.font.name = "Times New Roman"
    r2_pre.font.size = Pt(9.5)
    r2_pre.font.bold = True
    for item in visual_elements:
        r2_it = p2.add_run(f"   [ ] {item}\n")
        r2_it.font.name = "Times New Roman"
        r2_it.font.size = Pt(9.5)

    p3 = cell.add_paragraph()
    p3.paragraph_format.space_before = Pt(2)
    p3.paragraph_format.space_after = Pt(2)
    p3.paragraph_format.line_spacing = 1.2
    r3_pre = p3.add_run("Technical Engineering Description: ")
    r3_pre.font.name = "Times New Roman"
    r3_pre.font.size = Pt(9.5)
    r3_pre.font.bold = True
    r3_txt = p3.add_run(tech_description)
    r3_txt.font.name = "Times New Roman"
    r3_txt.font.size = Pt(9.5)

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(4)
    p_cap.paragraph_format.space_after = Pt(10)
    r_cap = p_cap.add_run(f"Screenshot {s_num}: {title}")
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(11)
    r_cap.font.bold = True

print("Builder utilities written successfully.")
