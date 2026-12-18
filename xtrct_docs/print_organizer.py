"""Blank paper organizers derived from the same definitions as browser support.

Only labels are consumed. Stored givens, statuses, and intermediate answers
must never be prefilled in the student's organizer.
"""
from docx.shared import Inches, Pt
from docx.enum.table import WD_ROW_HEIGHT_RULE
from xtrct_docs.print_styles import print_units, style_grid


def organizer_kind(problem):
    """Select a dedicated organizer from normalized extras, or use the fallback."""
    return next((name for name in ("worksheet_organizer", "projectile_plan", "energy_plan", "force_plan", "setup")
                 if problem.get(name)), "general")


def organizer_groups(problem):
    from utils.quantities import PROFILES, QUANTITIES
    key = organizer_kind(problem)
    if key == "worksheet_organizer":
        return problem[key]
    if key in ("projectile_plan", "energy_plan"):
        plan = problem[key]
        return [("Given information", [f["label"] for f in plan["fields"]]),
                ("Possible in-between calculations", [f["label"] for f in plan.get("steps", [])])]
    if key == "force_plan":
        plan = problem["force_plan"]
        return [("Given information", list(plan["given"])),
                ("Possible in-between calculations", [s["label"] for s in plan["steps"]])]
    if key == "setup":
        roles = PROFILES[problem["setup"]["profile"]]
        labels = [f"{role.name} ({print_units(QUANTITIES[role.quantity].unit)})" for role in roles.values()]
        return [(None, labels)]
    return [("Plan your solution", ["Known information", "Find", "Relationship / plan"])]


def add_print_organizer(target, problem):
    """Compact labeled blanks; includes no solved values or automatic feedback."""
    heading = target.add_paragraph("Organizing help")
    heading.runs[0].bold = True
    heading.runs[0].font.size = Pt(10)
    heading.paragraph_format.space_before = Pt(3)
    heading.paragraph_format.space_after = Pt(0)
    for title, labels in organizer_groups(problem):
        if not labels:
            continue
        if title:
            caption = target.add_paragraph(title)
            caption.paragraph_format.space_before = Pt(2)
            caption.paragraph_format.space_after = Pt(2)
            caption.runs[0].font.size = Pt(9)
        columns = min(3, len(labels))
        bands = (len(labels) + columns - 1) // columns
        table = target.add_table(rows=2 * bands, cols=columns)
        width = Inches((target.width.inches - .15) / columns)
        for column in table.columns:
            column.width = width
        for i, row in enumerate(table.rows):
            for cell in row.cells:
                cell.width = width
            if i % 2:
                row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
                row.height = Inches(.29)
            else:
                offset = i // 2 * columns
                for cell, label in zip(row.cells, labels[offset:offset + columns]):
                    cell.text = label
        style_grid(table, headers=range(0, 2 * bands, 2))
        remainder = len(labels) % columns
        if remainder:
            for row in table.rows[-2:]:
                row.cells[remainder - 1].merge(row.cells[-1])
        # A Word cell needs a paragraph after each nested table. Its default
        # line height adds a blank line between organizer groups.
        spacer = target.paragraphs[-1]
        if not spacer.text:
            spacer.paragraph_format.space_before = Pt(0)
            spacer.paragraph_format.space_after = Pt(0)
            spacer.paragraph_format.line_spacing = Pt(1)
