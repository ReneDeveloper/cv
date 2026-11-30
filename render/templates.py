"""Registry of reusable CV layouts. Add new renderer classes here."""
from .pdf_renderer import PDFRenderer


class ExecutiveModernTemplate(PDFRenderer):
    """Current executive, two-column CV template."""
    template_id = "executive_modern"
    display_name = "Executive Modern · datos al lado izquierdo"


class ExperienceFirstTemplate(PDFRenderer):
    """Wide experience column with personal details on the right."""
    template_id = "experience_first"
    display_name = "Experience First · experiencia al lado izquierdo"
    reverse_columns = True
    sidebar_width = 160


class CompactSidebarTemplate(PDFRenderer):
    """Compact main column with skills grouped in the right sidebar."""
    template_id = "compact_sidebar"
    display_name = "Compact Sidebar · habilidades al lado derecho"
    reverse_columns = True
    sidebar_width = 190
    skills_in_sidebar = True
    compact_spacing = True


TEMPLATE_REGISTRY = {
    template.template_id: template
    for template in (ExecutiveModernTemplate, ExperienceFirstTemplate, CompactSidebarTemplate)
}


def template_choices() -> list[str]:
    return list(TEMPLATE_REGISTRY)


def template_options() -> list[dict[str, str]]:
    return [{"id": template_id, "name": renderer.display_name}
            for template_id, renderer in TEMPLATE_REGISTRY.items()]


def create_renderer(template_id: str, palette_id: str = "professional_blue") -> PDFRenderer:
    try:
        renderer_type = TEMPLATE_REGISTRY[template_id]
    except KeyError as exc:
        raise ValueError(f"Plantilla desconocida: {template_id}") from exc
    return renderer_type(palette_id)
