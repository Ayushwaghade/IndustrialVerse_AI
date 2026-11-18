import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

# Ensure report_builder is in path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.append(CURRENT_DIR)

from builder_utils import add_page_number_to_run
from ch1_introduction import build_chapter_1
from ch2_literature_review import build_chapter_2
from ch3_system_architecture import build_chapter_3
from ch4_system_design import build_chapter_4
from ch5_implementation_results import build_chapter_5
from ch6_conclusion_references import build_chapter_6, build_references

def create_full_report():
    print("=" * 70)
    print("BUILDING INDUSTRIALVERSE AI B.TECH PROJECT REPORT (.DOCX)")
    print("Department of Computer Science & Engineering, PRMIT&R, Badnera - Amravati")
    print("=" * 70)

    doc = docx.Document()

    # ── 1. Page Dimensions & Margins (A4, 1.6" Left, 1.0" Right/Top/Bottom) ───
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1.6)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)

    # ── 2. Configure Normal Style ─────────────────────────────────────────────
    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Times New Roman"
    style_normal.font.size = Pt(12)
    style_normal.font.color.rgb = RGBColor(0, 0, 0)
    style_normal.paragraph_format.line_spacing = 1.5
    style_normal.paragraph_format.space_before = Pt(6)
    style_normal.paragraph_format.space_after = Pt(0)
    style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    # ── 3. Configure Header (Right-Aligned Project Title) ─────────────────────
    header = section.header
    p_hdr = header.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_hdr = p_hdr.add_run("IndustrialVerse AI: Autonomous Digital Twin & Industrial Diagnostics Platform")
    r_hdr.font.name = "Times New Roman"
    r_hdr.font.size = Pt(8.5)
    r_hdr.font.italic = True
    r_hdr.font.color.rgb = RGBColor(100, 100, 100)

    # ── 4. Configure Footer (Left: PRMIT&R Info, Right: Page Number) ──────────
    footer = section.footer
    p_ftr = footer.paragraphs[0]
    p_ftr.text = ""  # Clear default

    # Use a 1-row, 2-column table in footer for perfect alignment
    ftr_table = footer.add_table(rows=1, cols=2, width=Inches(5.67))
    ftr_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell in ftr_table.rows[0].cells:
        tcPr = cell._tc.get_or_add_tcPr()
        tcBorders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/><w:right w:val="none"/>'
            f'</w:tcBorders>'
        )
        tcPr.append(tcBorders)

    c_left = ftr_table.rows[0].cells[0]
    c_right = ftr_table.rows[0].cells[1]
    c_left.width = Inches(4.0)
    c_right.width = Inches(1.67)

    p_left = c_left.paragraphs[0]
    p_left.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_left.paragraph_format.space_before = Pt(0)
    p_left.paragraph_format.space_after = Pt(0)
    r_left = p_left.add_run("PRMIT&R // Dept. CS&E // 2026-27")
    r_left.font.name = "Arial"
    r_left.font.size = Pt(8.5)
    r_left.font.color.rgb = RGBColor(100, 100, 100)

    p_right = c_right.paragraphs[0]
    p_right.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_right.paragraph_format.space_before = Pt(0)
    p_right.paragraph_format.space_after = Pt(0)
    r_pg = p_right.add_run("Page ")
    r_pg.font.name = "Arial"
    r_pg.font.size = Pt(9)
    r_pg.font.color.rgb = RGBColor(60, 60, 60)
    add_page_number_to_run(r_pg)

    # ── 5. Build Chapters Sequentially ─────────────────────────────────────────
    print("[1/7] Building Chapter 1: Introduction...")
    build_chapter_1(doc)

    print("[2/7] Building Chapter 2: Literature Review...")
    build_chapter_2(doc)

    print("[3/7] Building Chapter 3: System Architecture / Analysis...")
    build_chapter_3(doc)

    print("[4/7] Building Chapter 4: System Design...")
    build_chapter_4(doc)

    print("[5/7] Building Chapter 5: Implementation and Results...")
    build_chapter_5(doc)

    print("[6/7] Building Chapter 6: Conclusions and Future Scope...")
    build_chapter_6(doc)

    print("[7/7] Appending IEEE Formatted References...")
    build_references(doc)

    # ── 6. Save Document ───────────────────────────────────────────────────────
    output_path = os.path.join(CURRENT_DIR, "..", "IndustrialVerse_AI_BTech_Project_Report.docx")
    output_path = os.path.abspath(output_path)
    doc.save(output_path)

    # Calculate statistics
    total_paras = len(doc.paragraphs)
    total_tables = len(doc.tables)
    total_words = sum(len(p.text.split()) for p in doc.paragraphs)
    # Estimate pages: with 1.5 spacing, tables, equations, and screenshot boxes, approx 320 words per page
    est_pages = max(36, round(total_words / 320) + round(total_tables * 0.8))

    print("=" * 70)
    print("REPORT GENERATION COMPLETE!")
    print(f"Saved to: {output_path}")
    print(f"Total Paragraphs : {total_paras}")
    print(f"Total Tables / Boxes : {total_tables}")
    print(f"Total Word Count : {total_words:,} words")
    print(f"Estimated Book Pages (1.5 line spacing, 12pt TNR): ~{est_pages} pages")
    print("=" * 70)
    return output_path

if __name__ == "__main__":
    create_full_report()
