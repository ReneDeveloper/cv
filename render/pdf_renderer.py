from pathlib import Path
from dataclasses import asdict
import json
import logging
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Table, TableStyle, Spacer, KeepTogether, FrameBreak
from . import styles as cfg
from .components import PDFComponents


class PDFRenderer:
    """Modern two-column renderer. Models remain independent from presentation."""
    sidebar_width = cfg.SIDEBAR_WIDTH
    reverse_columns = False
    skills_in_sidebar = False
    compact_spacing = False

    def __init__(self, palette_id: str = "professional_blue") -> None:
        self.palette = cfg.color_palette(palette_id)
        self.components = PDFComponents(palette=self.palette)

    @staticmethod
    def _font_pair(cv) -> tuple[str, str]:
        content = json.dumps(asdict(cv), ensure_ascii=False)
        if not any("\u3040" <= char <= "\u30ff" or "\u4e00" <= char <= "\u9fff" for char in content):
            return cfg.FONT_NAME, cfg.FONT_BOLD
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        candidates = [
            (cfg.FONT_DIR / "YuGothR.ttc", cfg.FONT_DIR / "YuGothB.ttc"),
            (Path("C:/Windows/Fonts/YuGothR.ttc"), Path("C:/Windows/Fonts/YuGothB.ttc")),
            (Path("C:/Windows/Fonts/meiryo.ttc"), Path("C:/Windows/Fonts/meiryob.ttc")),
        ]
        for regular_path, bold_path in candidates:
            if regular_path.is_file():
                regular, bold = "CVJapanese", "CVJapanese-Bold"
                if regular not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(regular, str(regular_path), subfontIndex=0))
                if bold_path.is_file() and bold not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont(bold, str(bold_path), subfontIndex=0))
                else:
                    bold = regular
                return regular, bold
        logging.getLogger(__name__).warning("No Japanese font found; using ReportLab's standard font.")
        return cfg.FONT_NAME, cfg.FONT_BOLD

    def render(self, cv, output_path: Path) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self.components = PDFComponents(*self._font_pair(cv), locale=cv.locale, compact=self.compact_spacing, palette=self.palette)
        doc = BaseDocTemplate(str(output_path), pagesize=A4, leftMargin=cfg.MARGIN, rightMargin=cfg.MARGIN,
                              topMargin=cfg.MARGIN, bottomMargin=43, title=f"CV - {cv.personal.name}", author=cv.personal.name)
        left, right = self._build_columns(cv)
        width = cfg.PAGE_WIDTH - 2 * cfg.MARGIN
        sidebar_w = self.sidebar_width
        main_w = width - sidebar_w - cfg.GUTTER
        available = cfg.PAGE_HEIGHT - cfg.MARGIN - 45 - 91
        if self.reverse_columns:
            first_frame = Frame(cfg.MARGIN, 45, main_w, available, id="main", leftPadding=0, rightPadding=cfg.GUTTER/2, topPadding=0, bottomPadding=0)
            second_frame = Frame(cfg.MARGIN+main_w+cfg.GUTTER/2, 45, sidebar_w-cfg.GUTTER/2, available, id="sidebar", leftPadding=cfg.GUTTER/2, rightPadding=0, topPadding=0, bottomPadding=0)
            first_story, second_story = right, left
        else:
            first_frame = Frame(cfg.MARGIN, 45, sidebar_w, available, id="sidebar", leftPadding=0, rightPadding=cfg.GUTTER/2, topPadding=0, bottomPadding=0)
            second_frame = Frame(cfg.MARGIN+sidebar_w+cfg.GUTTER/2, 45, main_w-cfg.GUTTER/2, available, id="main", leftPadding=cfg.GUTTER/2, rightPadding=0, topPadding=0, bottomPadding=0)
            first_story, second_story = left, right
        doc.addPageTemplates(PageTemplate(id="columns", frames=[first_frame, second_frame], onPage=lambda canv, d: self._page_chrome(canv, d, cv)))
        doc.build([*first_story, FrameBreak(), *second_story])
        from pypdf import PdfReader
        pages = len(PdfReader(str(output_path)).pages)
        if pages > cfg.MAX_PAGES:
            output_path.unlink(missing_ok=True)
            raise ValueError(f"El CV ocupa {pages} páginas; máximo permitido: {cfg.MAX_PAGES}. Reduce contenido.")

    def _build_columns(self, cv):
        c = self.components
        left = []
        if cv.education:
            left.extend(c.draw_section_title("Education"))
            for e in cv.education:
                left.extend(c.draw_education(e))
        if cv.certifications:
            left.extend(c.draw_section_title("Certifications"))
            for cert in cv.certifications:
                left.extend(c.draw_certification(cert))
        if cv.languages:
            left.extend(c.draw_section_title("Languages"))
            for language in cv.languages:
                left.extend(c.draw_language(language))
        if self.skills_in_sidebar and cv.skills:
            left.extend(c.draw_section_title("Skills"))
            for group in cv.skills:
                left.extend(c.draw_skill_group(group))
        right = []
        if cv.summary:
            right.extend(c.draw_section_title("Profile")); right.append(c.para(cv.summary, c.body))
        if cv.experience:
            right.extend(c.draw_section_title("Experience"))
            for experience in cv.experience:
                right.extend(c.draw_experience(experience))
        if cv.skills and not self.skills_in_sidebar:
            right.extend(c.draw_section_title("Skills"))
            grid_width = cfg.PAGE_WIDTH - 2 * cfg.MARGIN - self.sidebar_width - 1.5 * cfg.GUTTER
            right.append(c.draw_skill_grid(cv.skills, grid_width))
        if cv.projects:
            right.extend(c.draw_section_title("Projects"))
            for project in cv.projects:
                right.extend(c.draw_project(project))
        return left, right

    def _page_chrome(self, canvas, doc, cv):
        canvas.saveState()
        if doc.page == 1:
            y = cfg.PAGE_HEIGHT - cfg.MARGIN - 1
            for flow in self.components.draw_header(cv):
                _, height = flow.wrap(cfg.PAGE_WIDTH-2*cfg.MARGIN, 100)
                y -= height
                flow.drawOn(canvas, cfg.MARGIN, y)
            canvas.setStrokeColor(self.palette["accent"]); canvas.setLineWidth(1)
            canvas.line(cfg.MARGIN, y-8, cfg.PAGE_WIDTH-cfg.MARGIN, y-8)
        self.components.draw_footer(canvas, doc)
        canvas.restoreState()
