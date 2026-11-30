"""Local CV JSON editor with multilingual files and PDF generation."""
from __future__ import annotations

import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from models import CV
from render.templates import create_renderer, template_options
from render.styles import palette_options

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
WEB_DIR = BASE_DIR / "web"
LANGUAGES = {"en": "English", "es": "Español", "ja": "日本語"}
MODE_IDS = {"dba", "data_engineer"}
MODE_DEFAULTS = [{"id": "dba", "name": "DBA"}, {"id": "data_engineer", "name": "DATA_ENGINEER"}]
MODES_PATH = DATA_DIR / "modes.json"
MAX_BODY_SIZE = 1_000_000
LOG = logging.getLogger("cv_web")


def locale_path(language: str, mode: str = "dba") -> Path:
    if language not in LANGUAGES:
        raise ValueError("Idioma no válido.")
    if mode not in MODE_IDS:
        raise ValueError("Perfil no válido.")
    if mode == "dba":
        return DATA_DIR / ("cv.json" if language == "en" else f"cv_{language}.json")
    suffix = "" if language == "en" else f"_{language}"
    return DATA_DIR / f"cv_data_engineer{suffix}.json"


def output_filename(mode: str, language: str) -> str:
    if mode not in MODE_IDS or language not in LANGUAGES:
        raise ValueError("Perfil o idioma no válido.")
    locale = {"en": "English", "es": "Spanish", "ja": "Japanese"}[language]
    profile = "" if mode == "dba" else "_DATA_ENGINEER"
    return f"Rene_Silva_CV{profile}_{locale}.pdf"


def load_modes() -> list[dict[str, str]]:
    if not MODES_PATH.exists():
        MODES_PATH.write_text(json.dumps({"modes": MODE_DEFAULTS}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    payload = json.loads(MODES_PATH.read_text(encoding="utf-8"))
    modes = payload.get("modes")
    if (not isinstance(modes, list) or len(modes) != len(MODE_IDS)
            or any(not isinstance(item, dict) or item.get("id") not in MODE_IDS
                   or not isinstance(item.get("name"), str) or not item["name"].strip() for item in modes)
            or {item["id"] for item in modes} != MODE_IDS):
        raise ValueError("El archivo data/modes.json debe contener los perfiles DBA y DATA_ENGINEER.")
    return modes


def load_cv_data(language: str, mode: str = "dba") -> dict[str, Any]:
    path = locale_path(language, mode)
    if not path.exists():
        fallback = locale_path(language, "dba")
        data = json.loads(fallback.read_text(encoding="utf-8"))
        data["mode"] = mode
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_cv(data: Any) -> None:
    if not isinstance(data, dict):
        raise ValueError("El contenido debe ser un objeto JSON.")
    if not isinstance(data.get("personal"), dict) or not data["personal"].get("name", "").strip():
        raise ValueError("Falta personal.name, que es obligatorio.")
    if "summary" not in data:
        raise ValueError("Falta el campo obligatorio summary.")
    for index, certification in enumerate(data.get("certifications", []), start=1):
        if not isinstance(certification, dict) or "year" not in certification:
            raise ValueError(f"La certificación {index} debe tener el campo year para poder ordenarla.")


def sort_certifications(data: dict[str, Any]) -> None:
    data["certifications"] = sorted(
        data.get("certifications", []),
        key=lambda cert: int(cert.get("year", "")) if str(cert.get("year", "")).isdigit() else -1,
        reverse=True,
    )


PROTECTED_KEYS = {
    "company", "company_url", "photo_path", "email", "phone", "website",
    "start_date", "end_date", "year", "tenure", "items", "url", "issuer",
}


def split_for_translation(text: str, limit: int = 440) -> list[str]:
    """Split long text into API-sized chunks, preferring sentence boundaries."""
    if len(text.encode("utf-8")) <= limit:
        return [text]
    chunks: list[str] = []
    for line in text.splitlines() or [text]:
        current = ""
        for segment in line.split(" "):
            candidate = f"{current} {segment}".strip()
            if current and len(candidate.encode("utf-8")) > limit:
                chunks.append(current)
                current = segment
            else:
                current = candidate
        if current:
            chunks.append(current)
    return chunks


def translate_text(text: str, source: str, target: str) -> str:
    """Translate through MyMemory's free, anonymous API when the user asks."""
    translated_lines: list[str] = []
    for line in text.splitlines() or [text]:
        translated_chunks: list[str] = []
        for chunk in split_for_translation(line):
            params = urllib.parse.urlencode({"q": chunk, "langpair": f"{source}|{target}", "mt": "1"})
            request = urllib.request.Request(
                f"https://api.mymemory.translated.net/get?{params}",
                headers={"User-Agent": "CV_GENERATOR-local-editor/1.0"},
            )
            with urllib.request.urlopen(request, timeout=20) as response:
                result = json.loads(response.read().decode("utf-8"))
            if result.get("responseStatus") != 200:
                raise RuntimeError(result.get("responseDetails") or "El traductor no pudo traducir el texto.")
            translated_chunks.append(result["responseData"]["translatedText"])
        translated_lines.append(" ".join(translated_chunks))
    return "\n".join(translated_lines)


def translate_tree(value: Any, source: str, target: str, key: str = "", parent_key: str = "") -> Any:
    if isinstance(value, dict):
        return {child_key: translate_tree(child, source, target, child_key, key)
                for child_key, child in value.items()}
    if isinstance(value, list):
        return [translate_tree(item, source, target, key, parent_key) for item in value]
    protected_name = key == "name" and parent_key == "personal"
    if isinstance(value, str) and value.strip() and key not in PROTECTED_KEYS and not protected_name:
        return translate_text(value, source, target)
    return value


class RequestHandler(BaseHTTPRequestHandler):
    server_version = "CVGeneratorLocal/1.0"

    def log_message(self, fmt: str, *args: Any) -> None:
        LOG.info("%s - %s", self.address_string(), fmt % args)

    def _json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> Any:
        length = int(self.headers.get("Content-Length", "0"))
        if length > MAX_BODY_SIZE:
            raise ValueError("El JSON supera el límite local de 1 MB.")
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/cv":
            language = urllib.parse.parse_qs(parsed.query).get("lang", ["en"])[0]
            mode = urllib.parse.parse_qs(parsed.query).get("mode", ["dba"])[0]
            try:
                self._json(200, {"language": language, "mode": mode, "data": load_cv_data(language, mode), "modes": load_modes(), "templates": template_options(), "palettes": palette_options()})
            except (ValueError, OSError, json.JSONDecodeError) as exc:
                self._json(400, {"error": str(exc)})
            return
        if parsed.path.startswith("/download/"):
            filename = parsed.path.removeprefix("/download/")
            allowed = {output_filename(mode, language) for mode in MODE_IDS for language in LANGUAGES}
            if filename not in allowed:
                self.send_error(404)
                return
            file_path = OUTPUT_DIR / filename
            if not file_path.is_file():
                self.send_error(404)
                return
            body = file_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", f'inline; filename="{filename}"')
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/":
            file_path = WEB_DIR / "index.html"
        else:
            self.send_error(404)
            return
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        try:
            payload = self._read_json()
            if self.path == "/api/modes/save":
                mode = payload.get("mode", "")
                name = payload.get("name", "").strip()
                if mode not in MODE_IDS or not name or len(name) > 40:
                    raise ValueError("Escribe un nombre de perfil de 1 a 40 caracteres.")
                modes = load_modes()
                for item in modes:
                    if item["id"] == mode:
                        item["name"] = name
                MODES_PATH.write_text(json.dumps({"modes": modes}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                self._json(200, {"ok": True, "modes": modes})
                return
            if self.path == "/api/save":
                language = payload.get("language", "")
                mode = payload.get("mode", "dba")
                data = payload.get("data")
                validate_cv(data)
                sort_certifications(data)
                locale_path(language, mode).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                self._json(200, {"ok": True, "data": data})
                return
            if self.path == "/api/copy":
                source = payload.get("source", "en")
                target = payload.get("target", "ja")
                mode = payload.get("mode", "dba")
                data = payload.get("data") if "data" in payload else load_cv_data(source, mode)
                validate_cv(data)
                sort_certifications(data)
                locale_path(target, mode).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                self._json(200, {"ok": True, "data": data})
                return
            if self.path == "/api/translate":
                source = payload.get("source")
                target = payload.get("target")
                if source not in LANGUAGES or target not in LANGUAGES or source == target:
                    raise ValueError("Selecciona dos idiomas distintos.")
                data = payload.get("data")
                validate_cv(data)
                translated = translate_tree(data, source, target)
                validate_cv(translated)
                sort_certifications(translated)
                self._json(200, {"ok": True, "data": translated})
                return
            if self.path == "/api/generate":
                language = payload.get("language", "en")
                template_id = payload.get("template", "executive_modern")
                palette_id = payload.get("palette", "professional_blue")
                mode = payload.get("mode", "dba")
                data = load_cv_data(language, mode)
                validate_cv(data)
                sort_certifications(data)
                cv_path = locale_path(language, mode)
                cv = CV.from_json(cv_path)
                safe_name = {"en": "English", "es": "Spanish", "ja": "Japanese"}[language]
                output = OUTPUT_DIR / output_filename(mode, language)
                create_renderer(template_id, palette_id).render(cv, output)
                self._json(200, {"ok": True, "file": output.name, "url": f"/download/{output.name}"})
                return
            self.send_error(404)
        except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError, RuntimeError, urllib.error.URLError) as exc:
            self._json(400, {"error": str(exc)})

def serve() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    OUTPUT_DIR.mkdir(exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 8765), RequestHandler)
    LOG.info("Editor local disponible en http://127.0.0.1:8765")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        LOG.info("Servidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    serve()
