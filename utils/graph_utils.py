import matplotlib.pyplot as plt
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
import io


def embed_graph_in_doc(target, fig, width_inches=5):
    """Generic function to embed any matplotlib figure in a Word doc or cell."""
    image = io.BytesIO()
    fig.savefig(image, format="png", dpi=200, bbox_inches='tight')
    plt.close(fig)
    image.seek(0)

    if hasattr(target, "add_picture"):
        target.add_picture(image, width=Inches(width_inches))
    else:
        # Reuse a cell's existing empty paragraph rather than add a blank line.
        paragraph = target.paragraphs[-1] if target.paragraphs else target.add_paragraph()
        if paragraph.text or paragraph._p.xpath('.//w:drawing | .//m:oMath'):
            paragraph = target.add_paragraph()
        else:
            previous = paragraph._p.getprevious()
            if previous is not None and previous.tag == qn("w:tbl"):
                paragraph.paragraph_format.space_before = Pt(4)
        # A reused table spacer can have a fixed height that clips the graph.
        paragraph.paragraph_format.line_spacing = 1
        run = paragraph.add_run()
        run.add_picture(image, width=Inches(width_inches))
