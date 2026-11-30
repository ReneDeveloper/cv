from xml.sax.saxutils import escape, quoteattr
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, KeepTogether, Table, TableStyle, Image
from . import styles as cfg


class PDFComponents:
    """Reusable ReportLab flowable builders; contains no profile-specific data."""
    SECTION_LABELS = {
        "es": {"PROFILE": "PERFIL", "EXPERIENCE": "EXPERIENCIA", "SKILLS": "HABILIDADES", "PROJECTS": "PROYECTOS", "EDUCATION": "EDUCACIÓN", "CERTIFICATIONS": "CERTIFICACIONES", "LANGUAGES": "IDIOMAS"},
        "ja": {"PROFILE": "プロフィール", "EXPERIENCE": "職務経歴", "SKILLS": "スキル", "PROJECTS": "プロジェクト", "EDUCATION": "学歴", "CERTIFICATIONS": "資格", "LANGUAGES": "言語"},
    }

    def __init__(self, font_name: str = cfg.FONT_NAME, font_bold: str = cfg.FONT_BOLD, locale: str = "en", compact: bool = False, palette: dict | None = None) -> None:
        self.font_name = font_name
        self.font_bold = font_bold
        self.locale = locale
        self.palette = palette or cfg.color_palette("professional_blue")
        body_size = 7.8 if compact else cfg.BODY_SIZE
        body_leading = 9.2 if compact else cfg.LINE_LEADING
        self.body = ParagraphStyle("body", fontName=self.font_name, fontSize=body_size, leading=body_leading, textColor=self.palette["text"], spaceAfter=2 if compact else 3)
        self.muted = ParagraphStyle("muted", parent=self.body, fontSize=cfg.SMALL_SIZE, leading=9.5, textColor=self.palette["secondary"])

    @staticmethod
    def para(text: str, style: ParagraphStyle) -> Paragraph:
        return Paragraph(escape(text).replace("\n", "<br/>"), style)

    def draw_header(self, cv) -> list:
        name_style = ParagraphStyle("name", fontName=self.font_bold, fontSize=cfg.TITLE_SIZE, leading=27, textColor=self.palette["primary"])
        highlight_style = ParagraphStyle("highlight", fontName=self.font_bold, fontSize=8.2, leading=10, textColor=self.palette["accent"])
        role_style = ParagraphStyle("role", fontName=self.font_name, fontSize=10, leading=13, textColor=self.palette["accent"])
        tagline = ParagraphStyle("tagline", fontName=self.font_name, fontSize=8, leading=11, textColor=self.palette["secondary"])
        p = cv.personal
        contact = "  ·  ".join(x for x in (p.location, p.email, p.phone, p.website) if x)
        name_line = Table([[self.para(p.name.upper(), name_style), self.para(p.highlight, highlight_style) if p.highlight else Spacer(1, 1)]], colWidths=[200, cfg.PAGE_WIDTH - 2 * cfg.MARGIN - 294])
        name_line.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"), ("LEFTPADDING",(0,0),(-1,-1),0),
                                       ("RIGHTPADDING",(0,0),(-1,-1),0), ("TOPPADDING",(0,0),(-1,-1),0),
                                       ("BOTTOMPADDING",(0,0),(-1,-1),0)]))
        taglines = {
            "es": "Administración de bases de datos · Ingeniería de datos · Analítica · Datos en la nube",
            "ja": "データベース管理 · データエンジニアリング · 分析 · クラウドデータ",
        }
        tagline_text = taglines.get(self.locale, "Database Administration · Data Engineering · Analytics · Cloud Data")
        details = [name_line, self.para(p.headline, role_style),
                   self.para(contact, self.muted) if contact else Spacer(1, 2),
                   self.para(tagline_text, tagline), Spacer(1, 8)]
        photo_cell = ""
        if p.photo_path:
            from pathlib import Path
            path = Path(p.photo_path)
            if path.is_file():
                class RaisedImage(Image):
                    def drawOn(self, canvas, x, y, _sW=0):
                        super().drawOn(canvas, x, y + 5, _sW)

                photo_cell = RaisedImage(str(path), width=82, height=82, kind="proportional", hAlign="RIGHT")
        header = Table([[details, photo_cell]], colWidths=[cfg.PAGE_WIDTH - 2 * cfg.MARGIN - 94, 94])
        header.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"), ("ALIGN",(1,0),(1,0),"RIGHT"),
                                    ("LEFTPADDING",(0,0),(-1,-1),0), ("RIGHTPADDING",(0,0),(-1,-1),0),
                                    ("TOPPADDING",(0,0),(-1,-1),0), ("BOTTOMPADDING",(0,0),(-1,-1),0)]))
        return [header]

    def draw_section_title(self, title: str) -> list:
        style = ParagraphStyle("section", fontName=self.font_bold, fontSize=cfg.SECTION_SIZE, leading=12, textColor=self.palette["accent"], spaceBefore=5, spaceAfter=4)
        from reportlab.platypus import HRFlowable
        label = self.SECTION_LABELS.get(self.locale, {}).get(title.upper(), title.upper())
        return [self.para(label, style), HRFlowable(width="100%", thickness=.55, color=self.palette["light"], spaceAfter=5)]

    def draw_skill_group(self, group) -> list:
        label = ParagraphStyle("skilllabel", fontName=self.font_bold, fontSize=7.2, leading=9, textColor=self.palette["primary"])
        return [self.para(group.category, label), self.para(" · ".join(group.items), self.body), Spacer(1, 3)]

    def draw_skill_grid(self, groups, width: float) -> Table:
        category_style = ParagraphStyle("skillgridcategory", fontName=self.font_bold, fontSize=7.3, leading=9, textColor=self.palette["primary"])
        grid_body = ParagraphStyle("skillgridbody", parent=self.body, fontSize=7.9, leading=9.4, spaceAfter=1)
        rows = [[self.para(group.category, category_style), self.para(" · ".join(group.items), grid_body)] for group in groups]
        table = Table(rows, colWidths=[82, width - 82], hAlign="LEFT", splitByRow=1)
        table.setStyle(TableStyle([
            ("VALIGN", (0,0),(-1,-1),"TOP"),
            ("GRID", (0,0),(-1,-1),.4,self.palette["light"]),
            ("BACKGROUND", (0,0),(0,-1),self.palette["light"]),
            ("LEFTPADDING",(0,0),(-1,-1),5), ("RIGHTPADDING",(0,0),(-1,-1),5),
            ("TOPPADDING",(0,0),(-1,-1),0.5), ("BOTTOMPADDING",(0,0),(-1,-1),0.5),
        ]))
        return table

    def draw_language(self, language) -> list:
        content = f"<b>{escape(language.name)}</b>"
        if language.detail:
            detail = escape(language.detail).replace("\n", "<br/>")
            content += f"<br/>{detail}"
        return [Paragraph(content, self.body), Spacer(1, 4)]

    def draw_certification(self, certification) -> list:
        content = f"<b>{escape(certification.name)}</b>"
        detail = " - ".join(x for x in (certification.year, certification.issuer) if x)
        if detail:
            content += f"<br/>{escape(detail)}"
        return [Paragraph(content, self.body), Spacer(1, 4)]

    def draw_education(self, education) -> list:
        content = f"<b>{escape(education.qualification)}</b>"
        detail = " - ".join(x for x in (education.start_date, education.end_date, education.institution) if x)
        if detail:
            content += f"<br/>{escape(detail)}"
        return [Paragraph(content, self.body), Spacer(1, 4)]

    def draw_profile_photo(self, image_path: str, width: float = 108) -> list:
        from pathlib import Path
        path = Path(image_path)
        if not path.is_file():
            return []
        photo = Image(str(path), width=width, height=width, kind="proportional", hAlign="CENTER")
        photo.hAlign = "CENTER"
        return [photo, Spacer(1, 10)]

    def draw_experience(self, item) -> list:
        heading = ParagraphStyle("exphead", fontName=self.font_bold, fontSize=9.2, leading=11, textColor=self.palette["primary"], spaceAfter=1)
        role = ParagraphStyle("roleline", fontName=self.font_name, fontSize=8, leading=10, textColor=self.palette["accent"])
        bullet_style = ParagraphStyle("expbullet", parent=self.body, fontSize=7.9, leading=9.2, spaceAfter=1.5)
        end_date = {"es": {"now": "Actualidad"}, "ja": {"now": "現在"}}.get(self.locale, {}).get(item.end_date, item.end_date)
        date_text = " – ".join(x for x in (item.start_date, end_date) if x)
        company_text = escape(item.company)
        if item.company_url:
            company_text = f"<link href={quoteattr(item.company_url)} color=\"#16324F\">{company_text}</link>"
        company_paragraph = Paragraph(company_text, heading)
        title_row = Table([[company_paragraph, self.para(date_text, self.muted)]], colWidths=[260, 82])
        title_row.setStyle(TableStyle([("VALIGN", (0,0),(-1,-1),"TOP"), ("ALIGN", (1,0),(1,0),"LEFT"),
                                       ("LEFTPADDING",(0,0),(-1,-1),0), ("RIGHTPADDING",(0,0),(-1,-1),0),
                                       ("TOPPADDING",(0,0),(-1,-1),0), ("BOTTOMPADDING",(0,0),(-1,-1),0)]))
        tenure = item.tenure
        if self.locale == "es" and tenure.lower().startswith("more than "):
            tenure = "Más de " + tenure[10:]
        elif self.locale == "ja" and tenure.lower().startswith("more than "):
            tenure = tenure[10:] + "以上"
        story = [title_row, self.para(" · ".join(x for x in (item.position, tenure, item.note, item.location) if x), role)]
        for bullet in item.bullets:
            story.append(Paragraph("•  " + escape(bullet), bullet_style))
        story.append(Spacer(1, 3))
        return [KeepTogether(story)]

    def draw_project(self, project) -> list:
        style = ParagraphStyle("proj", parent=self.body, fontName=self.font_bold, textColor=self.palette["primary"])
        parts = [self.para(project.name, style)]
        if project.description:
            parts.append(self.para(project.description, self.body))
        if project.technologies:
            parts.append(self.para(" · ".join(project.technologies), self.muted))
        return parts + [Spacer(1, 4)]

    def draw_footer(self, canvas, doc) -> None:
        canvas.saveState()
        canvas.setStrokeColor(self.palette["light"])
        canvas.setLineWidth(.5)
        canvas.line(cfg.MARGIN, 27, cfg.PAGE_WIDTH - cfg.MARGIN, 27)
        watermark = "Resume generated by my own software: https://github.com/ReneDeveloper/cv"
        canvas.setFont(self.font_name, 5.8)
        canvas.setFillColor(self.palette["secondary"])
        canvas.drawString(cfg.MARGIN, 16, watermark)
        link_width = canvas.stringWidth(watermark, self.font_name, 5.8)
        canvas.linkURL("https://github.com/ReneDeveloper/cv", (cfg.MARGIN, 14, cfg.MARGIN + link_width, 23), relative=0, thickness=0)
        canvas.setFont(self.font_name, 7)
        canvas.drawRightString(cfg.PAGE_WIDTH - cfg.MARGIN, 16, f"{doc.page}")
        canvas.restoreState()
