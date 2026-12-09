# coursekit

[English](README.md)

Producción de cursos e-learning asistida por IA: material de referencia, diseño instruccional,
redacción, revisión, multimedia, montaje y entrega SCORM, con firmas humanas en los puntos de
control. Funciona con [Claude Code](https://claude.com/claude-code), opencode y Codex, de forma
indistinta.

Paquete `slxd-coursekit`, comando `coursekit`. De Studio LXD.

> En desarrollo inicial (`0.10.0`). Publicado en PyPI como `slxd-coursekit`.

## Qué hace

`coursekit` convierte una carpeta en un **proyecto de producción de cursos** y guía el trabajo por un
proceso fijo en el que los agentes de IA redactan y las personas deciden:

1. **Brief** — dejas el material de referencia (documentos, enlaces, notas); coursekit lo convierte para los agentes.
2. **Diseño instruccional** — un agente propone unidades, apartados, objetivos y horas; **tú lo firmas**.
3. **Redacción** — un agente escribe cada unidad en un formato Markdown fijo; `coursekit verify` lo comprueba con las reglas de producción.
4. **Revisión** — un segundo agente (otra herramienta u otro modelo) revisa cada unidad; **tú firmas cada unidad**.
5. **Multimedia** — imágenes, gráficos, vídeo, audio y demos interactivas se planifican y se producen con las herramientas que tengas.
6. **Montaje** — a partir del Markdown aprobado, nunca al revés, con uno de dos backends: el contenido se carga en la plataforma de autoría (slxd creator), o es el propio coursekit quien construye un paquete SCORM por unidad (el backend html, sin plataforma de por medio). Se elige por proyecto o por curso.
7. **Entrega** — los paquetes SCORM (exportados de la plataforma o construidos por coursekit) se registran y se publican en una carpeta compartida con un Excel de seguimiento.

Solo una persona puede firmar (`coursekit approve`); a los agentes les está prohibido ejecutarlo.

## Estado

Desarrollo temprano. Lo que cambió en cada versión está en el [registro de cambios](CHANGELOG.es.md).

- **Asentado:** el proceso del brief a la entrega SCORM, con los dos backends (slxd creator y el backend html), en español y en inglés; el enfoque basado en decisiones con simulaciones; el diseño instruccional local; el modo handoff. Usado de extremo a extremo.
- **Nuevo:** cursos más visuales: un plan visual firmado con el diseño, fotografías con licencia (Pexels, Magnific), el juego de iconos del proyecto (también en notas, paneles y vídeos), una captura por paso dentro de un carrusel, galerías e imágenes junto a su texto, reproductores para los vídeos de canales oficiales, las imágenes del material de referencia como material real, imágenes provisionales en lugar de huecos, y `coursekit capture plan` y `media report`; las opciones de las preguntas barajadas para cada alumno, con `verify` rechazando un feedback que nombra una opción por su posición; la galería de los recursos de un curso (`coursekit media gallery`); el apoyo visual de los apartados y los tipos de recurso `illustration` e `icon`; el criterio pedagógico en la redacción, las ayudas de trabajo y las crucetas en las imágenes con puntos. El detalle está en el [registro de cambios](CHANGELOG.es.md).
- **En desarrollo:** capturas de aplicaciones reales que hace el propio coursekit (`coursekit capture`): aplicaciones web en el navegador, el propio curso, una ventana de escritorio y el modo terminal. Probado en macOS, y el modo terminal en Linux; en Windows y Linux con X11 la captura de escritorio está escrita pero aún sin probar en máquinas reales, y el modo terminal aún no ha llevado un handoff completo.
- **Por demostrar en un curso entero:** la migración desde eXeLearning con agentes reales, el batch de Gemini TTS, el paso de marca del agente del theme, las fuentes de ilustraciones de la marca (`coursekit media stock`), las evaluaciones aparte o como banco de preguntas (aún sin montar aparte en creator ni importar en un LMS real), el ciclo pedagógico, las ayudas de trabajo (aún sin subir a creator), las crucetas, las fuentes oficiales que buscan los agentes, lo aprendido en el curso piloto, las opciones barajadas y lo nuevo de la parte visual (los medios de los paneles, las galerías, los iconos y los reproductores de los vídeos de canales oficiales en creator, Pexels, la búsqueda en YouTube, las imágenes sacadas de los documentos), y lo último: recursos que siguen su sitio en `media extract`, las fotografías ajustadas a sus especificaciones, `media recolour`, las imágenes ampliadas por tipo en creator y los avisos nuevos de `verify`. Cada una se ha probado por separado, contra el servicio real cuando lo hay.
- **Todavía no:** leer paquetes de eXeLearning 4 (`.elpx`) ni exportaciones HTML de un sitio, publicar los componentes del backend html como paquete propio, más idiomas que español e inglés.

La plataforma creator tiene huecos conocidos que el pipeline esquiva: [Límites conocidos del backend creator](docs/es/08-assembly.md#límites-conocidos-del-backend-creator).

## Instalación

Necesitas [uv](https://docs.astral.sh/uv/); él aporta el Python adecuado (de 3.12 a 3.14). Para trabajar los cursos necesitas además git, una herramienta de IA (Claude Code, opencode o Codex) y la URL de tu servidor MCP de SLXD Creator; mira [Primeros pasos](docs/es/01-getting-started.md#requisitos).

```bash
uv tool install slxd-coursekit
coursekit --version
```

Para instalar en su lugar la versión en desarrollo directamente desde el repositorio: `uv tool install git+https://github.com/studiolxd/coursekit`.

Para probarlo desde un clon, con los cambios aplicándose al instante:

```bash
uv tool install --editable /ruta/a/coursekit
```

Hay dos extras opcionales: `docs` convierte a texto los documentos del material de partida y del material de marca (PDF, Word, PowerPoint, Excel, Outlook), y `capture` hace las capturas reales de aplicaciones (`coursekit capture`). Nombra en un solo comando todos los extras que quieras, porque reinstalar con unos quita los demás: `uv tool install --force "slxd-coursekit[docs,capture]"` (desde un clon: `uv tool install --force --editable "/ruta/a/coursekit[docs,capture]"`). `coursekit doctor` dice cuál falta y da el comando.

Para actualizar una copia instalada: `uv tool upgrade slxd-coursekit`. Nada más: el primer comando en cada proyecto regenera sus ficheros gestionados y los de los agentes. Una versión concreta: `uv tool install slxd-coursekit==0.2.1`.

## Inicio rápido

```bash
coursekit init mis-cursos        # un asistente breve: primero el idioma, luego todo lo demás
cd mis-cursos
coursekit doctor                 # qué hay instalado y configurado aquí
```

Después abre tu herramienta de IA en esa carpeta y lanza:

```text
/new-course "Contraseñas seguras" 2
```

o, desde la terminal, sin abrir nada tú:

```bash
coursekit run new-course "Contraseñas seguras" 2
```

`coursekit status` te dice siempre en qué punto está cada curso y cuál es el siguiente paso.

## Idiomas

La herramienta habla **español e inglés**: el asistente pregunta primero el idioma y todo lo que
viene después (mensajes, ayuda, Excel, plantillas para personas) lo sigue. Los cursos se pueden
escribir en cualquiera de los dos; el formato del contenido se adapta.

## Documentación

La documentación completa, en español e inglés, está en [`docs/`](docs/es/index.md)
([English version](docs/en/index.md)):

| | |
|---|---|
| [Primeros pasos](docs/es/01-getting-started.md) | instalación, `init`, primer curso |
| [Flujo de trabajo](docs/es/02-workflow.md) | el proceso, los estados y las firmas |
| [Comandos](docs/es/03-commands.md) | todos los comandos y opciones |
| [Configuración](docs/es/04-configuration.md) | `project.yaml`, `.env`, `config/`, `course.yaml` |
| [Agentes](docs/es/05-agents.md) | Claude Code, opencode, Codex, roles, modelos, MCP |
| [Contenido](docs/es/06-content.md) | estructura del curso, formato, directivas, verificación |
| [Multimedia](docs/es/07-media.md) | planificar y producir multimedia, voz, subtítulos |
| [Montaje](docs/es/08-assembly.md) | backends creator y html, el plan, los límites conocidos de creator |
| [Entrega y publicación](docs/es/09-delivery.md) | SCORM, carpeta compartida, catálogo |
| [Revisión del cliente](docs/es/10-client-review.md) | enlaces de revisión y rondas |
| [Resolución de problemas](docs/es/11-troubleshooting.md) | `doctor`, problemas habituales |

## Contribuir

Mira [`CONTRIBUTING.es.md`](CONTRIBUTING.es.md) (en inglés: [`CONTRIBUTING.md`](CONTRIBUTING.md)) y [`AGENTS.md`](AGENTS.md) (para los agentes de código que trabajan en el paquete).

## Licencia

MIT — ver [`LICENSE`](LICENSE).
