"""Shared typography and writable grids for Word and PDF worksheets."""
import re

from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def configure_styles(doc):
    directions = doc.styles.add_style("Worksheet directions", WD_STYLE_TYPE.PARAGRAPH)
    directions.base_style = doc.styles["Normal"]
    # Word's themed heading fonts override ordinary font names in some readers.
    for name, size, before, after in (
        ("Normal", 11, 0, 0), ("Title", 17, 0, 5), ("Heading 1", 15, 0, 4),
        ("Heading 2", 12, 6, 2), ("Heading 3", 11, 5, 2),
        ("Worksheet directions", 9.5, 0, 4),
    ):
        style = doc.styles[name]
        style.font.name = "Arial"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string("202830")
        style.font.bold = name.startswith("Heading") or name == "Title"
        for attr in ("asciiTheme", "hAnsiTheme"):
            style.element.rPr.rFonts.attrib.pop(qn("w:" + attr), None)
        for node in style.element.xpath("./w:rPr/w:spacing | ./w:pPr/w:pBdr"):
            node.getparent().remove(node)
        fmt = style.paragraph_format
        fmt.space_before, fmt.space_after = Pt(before), Pt(after)
        fmt.line_spacing = 1


def add_student_line(doc):
    line = doc.add_paragraph()
    fmt = line.paragraph_format
    fmt.keep_with_next = True
    fmt.keep_together = True
    fmt.space_after = Pt(4)
    # The writing rules end at fixed positions regardless of font metrics.
    fmt.tab_stops.add_tab_stop(Inches(3.85), leader=WD_TAB_LEADER.LINES)
    fmt.tab_stops.add_tab_stop(Inches(4.3))
    fmt.tab_stops.add_tab_stop(Inches(6.45), leader=WD_TAB_LEADER.LINES)
    line.add_run("Name: \t\tDate: \t").font.size = Pt(10)


def style_grid(table, headers=(0,)):
    """Give writable tables explicit edges even inside a borderless question wrapper."""
    table.style = "Table Grid"
    table.autofit = False
    props = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        line = OxmlElement("w:" + edge)
        line.set(qn("w:val"), "single")
        line.set(qn("w:sz"), "6")
        line.set(qn("w:color"), "58636D")
        borders.append(line)
    props.insert_element_before(borders, "w:tblLayout", "w:tblLook")
    for index, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if index in headers:
                shade = OxmlElement("w:shd")
                shade.set(qn("w:fill"), "E8EDF1")
                cell._tc.get_or_add_tcPr().insert_element_before(shade, "w:vAlign")
            for paragraph in cell.paragraphs:
                if index in headers:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                fmt = paragraph.paragraph_format
                fmt.space_before = fmt.space_after = Pt(1.5)
                fmt.line_spacing = 1
                for run in paragraph.runs:
                    run.font.size = Pt(9 if index in headers else 10)
                    if index in headers:
                        run.bold = True


def print_units(text):
    """Use the same newton-second notation on paper as in the diagrams."""
    return re.sub(r"\bNs\b", "N·s", text)
