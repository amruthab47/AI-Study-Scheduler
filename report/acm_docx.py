"""Minimal ACM SIG Proceedings layout helpers on top of python-docx.

Letter page, 0.75" side/top margins, 1" bottom, two 3.33" columns with 0.33"
gutter, Times 9 pt justified body, Helvetica 18 pt bold title, numbered
all-caps 12 pt section heads, table captions above, figure captions below,
blank 1.5" copyright box at the bottom of the left column on page 1, and no
headers / footers / page numbers.

Inline markup in text: *italic*, **bold**, _{sub}, ^{sup}.
"""
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

SERIF, SANS = "Times New Roman", "Arial"   # Arial stands in for Helvetica on Windows
J, C, L = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT
_TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|_\{.+?\}|\^\{.+?\})")


class ACMDoc:
    def __init__(self):
        self.doc = Document()
        st = self.doc.styles["Normal"]
        st.font.name = SERIF
        st.font.size = Pt(9)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), SERIF)
        pf = st.paragraph_format
        pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(0), 1.0
        s = self.doc.sections[0]
        s.page_width, s.page_height = Inches(8.5), Inches(11)
        s.left_margin = s.right_margin = s.top_margin = Inches(0.75)
        s.bottom_margin = Inches(1.0)
        s.header_distance = s.footer_distance = Inches(0.3)
        self.sec, self.sub = 0, 0
        self.fig_n, self.tab_n = 0, 0

    # ------------------------------------------------------------ text
    def _runs(self, p, text, size=9, font=SERIF, bold=False, italic=False, color=None):
        for tok in _TOKEN.split(text):
            if not tok:
                continue
            b, i, sub, sup = bold, italic, False, False
            if tok.startswith("**"):
                tok, b = tok[2:-2], True
            elif tok.startswith("*"):
                tok, i = tok[1:-1], True
            elif tok.startswith("_{"):
                tok, sub = tok[2:-1], True
            elif tok.startswith("^{"):
                tok, sup = tok[2:-1], True
            r = p.add_run(tok)
            r.font.name, r.font.size, r.bold, r.italic = font, Pt(size), b, i
            r._element.rPr.rFonts.set(qn("w:eastAsia"), font)
            if sub:          # setting the other flag to None would clear vertAlign
                r.font.subscript = True
            if sup:
                r.font.superscript = True
            if color:
                r.font.color.rgb = RGBColor.from_string(color)
        return p

    def para(self, text, size=9, font=SERIF, align=J, bold=False, italic=False,
             before=0, after=0, indent=None, keep_next=False):
        p = self.doc.add_paragraph()
        pf = p.paragraph_format
        pf.alignment, pf.space_before, pf.space_after = align, Pt(before), Pt(after)
        if indent is not None:
            pf.first_line_indent = Inches(indent)
        pf.keep_with_next = keep_next
        return self._runs(p, text, size, font, bold, italic)

    def body(self, text):
        return self.para(text, after=3)

    def bullets(self, items):
        for it in items:
            p = self.para("• " + it, after=1.5)
            p.paragraph_format.left_indent = Inches(0.15)
            p.paragraph_format.first_line_indent = Inches(-0.1)

    def equation(self, text, number):
        t = self.doc.add_table(rows=1, cols=2)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        a, b = t.rows[0].cells
        a.width, b.width = Inches(2.95), Inches(0.38)
        self._runs(a.paragraphs[0], text, italic=False).alignment = C
        self._runs(b.paragraphs[0], f"({number})").alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for c in (a, b):
            c.paragraphs[0].paragraph_format.space_before = Pt(2)
            c.paragraphs[0].paragraph_format.space_after = Pt(2)

    # ------------------------------------------------------------ headings
    def section(self, title):
        self.sec += 1
        self.sub = 0
        self.para(f"{self.sec}. {title.upper()}", size=12, bold=True, align=L, before=6, after=2,
                  keep_next=True)

    def unnumbered(self, title):
        self.para(title.upper(), size=12, bold=True, align=L, before=6, after=2, keep_next=True)

    def subsection(self, title):
        self.sub += 1
        self.para(f"{self.sec}.{self.sub} {title}", size=12, bold=True, align=L, before=2, after=2,
                  keep_next=True)

    # ------------------------------------------------------------ layout
    @staticmethod
    def _cols(section, n):
        sp = section._sectPr
        cols = sp.find(qn("w:cols"))
        if cols is None:
            cols = OxmlElement("w:cols")
            sp.append(cols)
        cols.set(qn("w:num"), str(n))
        cols.set(qn("w:space"), str(int(0.33 * 1440)))

    def two_column(self):
        s = self.doc.add_section(WD_SECTION.CONTINUOUS)
        self._cols(s, 2)

    def one_column(self):
        s = self.doc.add_section(WD_SECTION.CONTINUOUS)
        self._cols(s, 1)

    def copyright_box(self, lines):
        """Framed paragraph pinned to the bottom of the left column (3.33" x 1.5")."""
        first = None
        for i, ln in enumerate(lines):
            p = self.para(ln, size=7, align=L if i else J)
            fp = OxmlElement("w:framePr")
            for k, v in dict(w=str(int(3.33 * 1440)), h=str(int(1.5 * 1440)), hRule="exact",
                             wrap="around", vAnchor="margin", hAnchor="margin",
                             xAlign="left", yAlign="bottom").items():
                fp.set(qn(f"w:{k}"), v)
            p._p.get_or_add_pPr().insert(0, fp)
            first = first or p
        return first

    # ------------------------------------------------------------ floats
    def figure(self, path, caption, width=3.33):
        p = self.doc.add_paragraph()
        p.alignment = C
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(path, width=Inches(width))
        self.fig_n += 1
        self.para(f"Figure {self.fig_n}. {caption}", bold=True, align=C, after=6)
        return self.fig_n

    def table(self, rows, caption, widths, header_bold=True, size=8):
        self.tab_n += 1
        self.para(f"Table {self.tab_n}. {caption}", bold=True, align=C, before=4, after=3, keep_next=True)
        t = self.doc.add_table(rows=len(rows), cols=len(rows[0]))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, row in enumerate(rows):
            for j, val in enumerate(row):
                cell = t.cell(i, j)
                cell.width = Inches(widths[j])
                cp = cell.paragraphs[0]
                cp.alignment = C if j else L
                self._runs(cp, str(val), size=size, bold=header_bold and i == 0)
        self.para("", after=4)
        return self.tab_n

    def reference(self, n, text):
        p = self.para(f"[{n}] " + text, align=L, after=2)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)

    def column_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.COLUMN)

    def save(self, path):
        self.doc.save(path)
