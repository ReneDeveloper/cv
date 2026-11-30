# CV_GENERATOR

Generador de CV profesional A4 en PDF. Lee los datos desde JSON y utiliza ReportLab Platypus para producir una presentación moderna de dos columnas. Los modelos y la presentación están separados para permitir agregar plantillas, incluida una futura plantilla ATS.

## Requisitos

- Python 3.11 o superior
- Dependencias de `requirements.txt` (ReportLab y pypdf, usado para verificar el PDF y el límite de páginas)

## Instalación

Desde la carpeta `CV_GENERATOR`:

```bash
python -m pip install -r requirements.txt
```

## Ejecución

```bash
python main.py
python main.py --output output/Rene_Silva_CV.pdf
python main.py --data data/cv.json
python main.py --template experience_first
python web_app.py
```

Por defecto genera `output/Rene_Silva_CV.pdf`. Se puede usar una ruta absoluta o relativa para ambas opciones. `python web_app.py` inicia el editor local en `http://127.0.0.1:8765`.

## Estructura

```text
CV_GENERATOR/
├── main.py
├── requirements.txt
├── README.md
├── data/cv.json
├── data/cv_es.json     # CV en español
├── data/cv_ja.json     # CV en japonés
├── models/             # Dataclasses y carga/validación de datos
├── render/             # Renderer, componentes y configuración visual
├── assets/fonts/       # Fuentes opcionales
└── output/             # PDF generado
```

## Modificar el CV

Edita `data/cv.json`. Los campos `personal` y `summary` son obligatorios; `personal.name` debe tener contenido. `personal.photo_path` apunta a la foto que aparece a la derecha del nombre en el encabezado; las rutas relativas se resuelven desde `data/cv.json`. La imagen vive en `assets/profile.jpg` por defecto. Las listas de skills, experiencia, educación, proyectos, certificaciones e idiomas pueden editarse o dejarse vacías. Usa `TODO` cuando un dato deba confirmarse. No agregues fechas, títulos, certificaciones o métricas hasta verificarlos.

### Agregar experiencia

Agrega un objeto a `experience` con `company`, `position`, `start_date`, `end_date` y una lista breve de `bullets`. `tenure` puede guardar una duración aproximada conocida (por ejemplo, "More than 5 years"). Si no se conocen las fechas exactas, usa `TODO`; estas se muestran a la derecha del nombre de la empresa.

`certifications` y `languages` son listas independientes en el JSON y aparecen en apartados separados de la columna izquierda. Cada entrada de `education` contiene `qualification`, `start_date`, `end_date` e `institution`; completa los valores reales y conserva `TODO` mientras falten.

## Cambiar el diseño

Los colores, tipografía, medidas de página y márgenes están en `render/styles.py`. Los bloques reutilizables están en `render/components.py`; la composición de columnas vive en `render/pdf_renderer.py`. ReportLab usa Helvetica estándar, por lo que no requiere fuentes externas. Se pueden registrar fuentes TTF opcionales desde `assets/fonts/` si se actualiza `styles.py`.

## Añadir un renderer ATS

Implementa una clase `ATSRenderer` con el mismo método `render(cv, output_path)` y compón los mismos modelos. La fuente de datos y `models/` no deben incorporar decisiones visuales. Puede seleccionarse posteriormente desde `main.py` mediante una opción de plantilla.

## Editor web local y traducciones

Ejecuta `python web_app.py` y abre `http://127.0.0.1:8765`. El editor permite editar JSON en tres idiomas y en dos perfiles independientes: DBA y Data Engineer. El nombre visible de cada perfil se puede cambiar desde la interfaz y guardar. El perfil Data Engineer prioriza el titular, resumen y habilidades de ingeniería de datos, manteniendo la trayectoria documentada. Los datos de perfiles están en `data/cv*.json` y `data/modes.json` guarda sus nombres editables. También puedes copiar el JSON inglés al japonés y generar un PDF con el idioma, perfil, plantilla y paleta seleccionados. Hay tres diseños: `executive_modern` (datos personales en la columna izquierda), `experience_first` (experiencia en la izquierda y datos personales a la derecha) y `compact_sidebar` (experiencia a la izquierda, habilidades agrupadas en la barra derecha). El selector **Colores** ofrece Azul profesional, Grafito y cobre, Verde bosque y Borgoña; las paletas se definen en `render/styles.py`. Todos los PDFs incluyen al pie un sello pequeño con enlace al repositorio. Para agregar diseños, crea un renderer en `render/templates.py` y añádelo al registro.

El botón **Traducir a...** usa MyMemory cuando el usuario lo solicita. El servicio gratuito anónimo indica un límite de 5.000 caracteres al día. El texto del CV seleccionado se envía al servicio; los nombres propios, las empresas, las fechas, las URLs y los nombres de tecnologías se conservan. Revisa siempre las traducciones automáticas antes de generar una versión final. Para PDFs en japonés, el renderer usa una fuente japonesa instalada (Yu Gothic/Meiryo en Windows, o una fuente añadida a `assets/fonts/`); en otro caso mantiene la fuente estándar de ReportLab.

Todas las certificaciones tienen un campo `year` propio y la interfaz las ordena por año descendente. Si se desconoce, deja `year` vacío; esa certificación aparece al final.

## Validación y límites

La aplicación informa de JSON inválido, archivo faltante y campos obligatorios ausentes, crea la carpeta de salida y registra el resultado. La plantilla limita el resultado a dos páginas e informa si el contenido excede ese límite; reduce bullets o contenido para ajustarlo.
