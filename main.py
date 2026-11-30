import argparse
import logging
import sys
from pathlib import Path

from models import CV
from render.pdf_renderer import PDFRenderer
from render.templates import create_renderer, template_choices

BASE_DIR = Path(__file__).resolve().parent
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("cv_generator")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Genera un CV profesional en PDF.")
    parser.add_argument("--data", type=Path, default=BASE_DIR / "data" / "cv.json", help="Ruta al archivo JSON del CV")
    parser.add_argument("--output", type=Path, default=BASE_DIR / "output" / "Rene_Silva_CV.pdf", help="Ruta del PDF generado")
    parser.add_argument("--template", choices=template_choices(), default="executive_modern", help="Plantilla visual")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    data_path = args.data if args.data.is_absolute() else (Path.cwd() / args.data).resolve()
    output_path = args.output if args.output.is_absolute() else (Path.cwd() / args.output).resolve()
    if not data_path.is_file():
        logger.error("No se encontró el archivo JSON: %s", data_path)
        return 2
    try:
        cv = CV.from_json(data_path)
        create_renderer(args.template).render(cv, output_path)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        logger.error("No se pudo generar el CV: %s", exc)
        return 2
    logger.info("PDF generado: %s", output_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
