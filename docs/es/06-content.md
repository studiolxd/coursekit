# Contenido del curso

Cómo se organiza la carpeta de un curso, el formato de `content.md` y `assessment.md`, las directivas interactivas y las reglas que aplica `coursekit verify`.

## Carpeta del curso

`coursekit new` crea la carpeta; el resto de ficheros aparecen a medida que el curso avanza por el flujo de trabajo (consulta [02-workflow.md](02-workflow.md)).

```text
courses/PWD/
├── course.yaml                  ficha del curso: unidades, estado, aprobaciones, entregas, historial
├── brief/                       material de referencia (links.md, notes.md, sources/; text/ e index.md tras `coursekit brief`)
├── decisions.md                 lo que las personas decidieron y comprobaron: la redacción y la revisión lo respetan
├── design/
│   ├── matrix.json              diseño instruccional, tal como se exporta de la plataforma
│   ├── PWD-instructional-design.xlsx   el fichero que revisan las personas
│   ├── proposal-notes.md        notas del agente de diseño
│   ├── visuals.yaml             el plan visual: lo que ve el alumnado en cada apartado, firmado con el diseño
│   ├── misconceptions.yaml      errores típicos por objetivo, firmados con el diseño
│   └── validation.json          hallazgos de la validación (opcional)
├── content/
│   └── unit-01/
│       ├── content.md           las lecciones de la unidad
│       └── assessment.md        actividades sumativas y banco de preguntas
├── reviews/
│   └── unit-01-ai-review.md     informe de la revisión con IA
├── media/
│   ├── manifest.yaml            una entrada por cada recurso multimedia
│   ├── scripts/ · src/ · files/ guiones, fuentes y ficheros producidos (consulta 07-media.md)
├── theme/                       theme propio del curso (opcional): tokens.json, tokens.css, maqueta.css (backend html)
├── assembly/
│   ├── unit-01.plan.json        plan generado, backend creator (consulta 08-assembly.md)
│   ├── unit-01.applied.json     lo que hay cargado en la plataforma, backend creator
│   └── html/unit-01/            paquete construido por el backend html (generado, no se versiona)
└── delivery/
    └── PWD-U01-v1.0-scorm12.zip paquetes SCORM
```

`coursekit new` crea `brief/`, `design/`, `content/`, `media/` (con un `manifest.yaml` vacío), `reviews/`, `decisions.md` y `course.yaml`. `assembly/` aparece con el primer `coursekit assemble plan` (backend creator) o `coursekit assemble build` (backend html) y `delivery/` con el primer paquete. `theme/` existe solo si el curso tiene un theme propio (`/define-theme PWD`); si no, el curso usa el `theme/` del proyecto (junto a `courses/`), que guarda los tokens de diseño que heredan todos los cursos.

Otras dos carpetas del proyecto importan al backend html, ambas junto a `courses/` y ambas escritas por personas:

| Ruta | Qué es |
|---|---|
| `theme/maqueta.css` | La hoja de estilos que da otro aspecto al paquete del backend html (la «maqueta»). Un curso puede tener la suya en `courses/PWD/theme/maqueta.css`; va por encima de la del proyecto. `coursekit theme import theme/maqueta.css` deriva los tokens de diseño de sus variables CSS |
| `components/` | `*.css` adicionales (estilos que se añaden a todos los paquetes) y `*.js` (comportamiento que se empaqueta en el reproductor) del proyecto. Opcional |

Ambas se explican en [Estilos](08-assembly.md#estilos).

### Quién escribe qué

| Ruta | La crea | La modifica |
|---|---|---|
| `course.yaml` | `coursekit new` | Los comandos de coursekit escriben `units`, `status`, `history`, `approvals` y `deliveries`; las personas y los agentes rellenan `owners`, `links`, `design` y `slxd`. No edites `units` ni `approvals` a mano |
| `design/*` | agente de diseño | agente de diseño. `matrix.json` no se edita a mano: al firmar el diseño se registra su huella |
| `content/unit-NN/*.md` | `coursekit sync` (esqueleto, solo si faltan) | agente redactor; las personas, para cambios editoriales |
| `reviews/unit-NN-ai-review.md` | agente revisor | agente revisor |
| `media/manifest.yaml` | `coursekit media extract` | `coursekit media extract` y `coursekit media set` |
| `media/scripts`, `src`, `files` | agente de multimedia | agente de multimedia |
| `theme/{tokens.json,tokens.css}` (proyecto) y `courses/<CODE>/theme/{tokens.json,tokens.css}` (curso) | `coursekit theme import` (lo ejecuta `/define-theme`) | `coursekit theme import` otra vez, `coursekit theme tokens` para el CSS. Nunca a mano: se derivan del theme de la plataforma y llevan su `origin` (id del theme, nombre, versión, fecha). La importación escribe `course.yaml › slxd.theme_id` en un curso con theme propio |
| `theme/maqueta.css` y `courses/<CODE>/theme/maqueta.css`, `components/*` (backend html) | Las personas | Las personas. Son el único lugar donde se escribe el aspecto del paquete html; el paquete en sí no se edita nunca |
| `assembly/*.json` | `coursekit assemble` (backend creator) | `coursekit assemble` (nunca a mano) |
| `assembly/html/` | `coursekit assemble build` (backend html) | `coursekit assemble build` lo reconstruye desde cero; es generado y git lo ignora |
| `delivery/*.zip` | agente de montaje (descarga, backend creator) o `coursekit assemble build --version` (backend html) | se registran con `coursekit delivery add` |
| `brief/` | `coursekit new` | las personas dejan el material; `coursekit brief` lo convierte |
| `decisions.md` | `coursekit new` (o `coursekit brief`) | las personas, o un agente al que se lo dicta una persona |

Las aprobaciones (`approvals` en `course.yaml`) las escribe solo `coursekit approve`, y solo lo ejecuta una persona.

### Decisiones del curso

`courses/PWD/decisions.md` es el registro de lo que una persona ya ha decidido o comprobado en el curso, para que la redacción y la revisión no lo vuelvan a abrir. Lo crea `coursekit new`, en el idioma de la interfaz, y `coursekit brief CODE` lo crea en un curso hecho antes de que existiera. Tiene dos partes:

- **Decisiones**: una línea cada una, con la fecha y quién la tomó (`- 2026-10-18 · Ana: el encabezado de las unidades se queda como está`).
- **Rótulos de interfaz comprobados**: los textos de la interfaz real (menús, botones, pestañas, opciones) tal como se ven en la versión que enseña el curso, comprobados por una persona (una captura, la aplicación abierta). El redactor los usa tal cual; el revisor no los cuestiona, y un rótulo de la unidad que difiere de ellos es un hallazgo.

Lo escribe una persona, o un agente cuando una persona se lo dicta en la conversación, nunca un agente por su cuenta; para cambiar una decisión, se cambia su línea. El revisor nunca propone en contra de él y, antes de repetir una propuesta de una revisión anterior, la comprueba contra el estado actual de la unidad, del diseño y de este fichero: lo que ya está hecho o decidido sale de la lista de propuestas pendientes de decisión.

## Idioma del contenido e idioma de la interfaz

| | Ajuste | Qué controla |
|---|---|---|
| Idioma del contenido | `content_language` en `project.yaml` (`language` en `course.yaml` lo sustituye por curso; `coursekit new --language`) | Las palabras del formato de contenido (encabezado de apartado, etiqueta de objetivo, recurso multimedia, nombres de campo), las plantillas del esqueleto, el formato de los números (`5,000` en inglés, `5.000` en español), el idioma en que escriben los agentes y el tratamiento (`tu` / `usted` / `you`) |
| Idioma de la interfaz | `ui_language` en `project.yaml`; `COURSEKIT_LANG` en `.env` lo sustituye para una persona | Los mensajes de coursekit (incluidos los hallazgos de `verify`), los informes de revisión, las notas de diseño y el idioma del Excel de catálogo |

Ambos aceptan `es` o `en`. Si no hay `ui_language`, se usa `content_language`. Un idioma de curso como `es-ES` se lee como `es`.

## Formato de `content.md`

Las palabras del formato salen de `src/coursekit/lang/en.yaml` y `es.yaml`. `verify`, `outline`, `media` y `assemble` las leen, así que los encabezados deben escribirse exactamente como se muestran. Las palabras del contenido son las del idioma del curso: no las mezcles (consulta [Tipos de recurso y claves de las directivas por idioma](#tipos-de-recurso-y-claves-de-las-directivas-por-idioma)).

| Elemento | Contenido en inglés | Contenido en español |
|---|---|---|
| Título de la unidad | `# Unit N — <title>` | `# Unidad N — <título>` |
| Encabezado de apartado | `## Section N — <title> *(min. 1,000 words)*` | `## Apartado N — <título> *(mín. 1.000 palabras)*` |
| Etiqueta de objetivo | `*[Objective U1.2 — Verb]*` | `*[Objetivo U1.2 — Verbo]*` |
| Recurso multimedia | `> **[MEDIA ASSET — <type>]**` (`<type>`: `Image`, `Infographic`…) | `> **[RECURSO MULTIMEDIA — <tipo>]**` (`<tipo>`: `Imagen`, `Infografía`…) |
| Campos del recurso | `Title`, `Description`, `How it is made`, `Specifications` | `Título`, `Descripción`, `Cómo se elabora`, `Especificaciones` |
| Encabezado de actividad de evaluación | `## ASSESSMENT ACTIVITY N.M — <name>` | `## ACTIVIDAD DE EVALUACIÓN N.M — <nombre>` |
| Clave de objetivo en las preguntas | `objective:` | `objetivo:` |
| Otras claves y palabras de las directivas | `question:`, `answer:`, `feedback-correct:`, `true`/`false`, `(starts)` | `pregunta:`, `respuesta:`, `feedback-correcto:`, `verdadero`/`falso`, `(empieza)` |
| Título de introducción (por defecto) | `Introduction and objectives` | `Introducción y objetivos` |
| Título de resumen (por defecto) | `Summary` | `Resumen` |

### Cabecera de la unidad y apartados

`coursekit sync` escribe el esqueleto. Sustituye cada comentario `<!-- kind … -->` por el contenido de ese apartado:

```markdown
# Unidad 1 — Contraseñas que protegen

> **Duración:** 1 horas · **Páginas mínimas:** 10 · **Palabras mínimas:** 5.000
> **Objetivos de la unidad:**
> - **U1.1** — Crear contraseñas robustas
> - **U1.2** — Identificar contraseñas débiles

---

## Apartado 1 — Introducción y objetivos *(mín. 1.000 palabras)*

<!-- kind: intro -->

## Apartado 2 — Qué hace fuerte a una contraseña *(mín. 3.000 palabras)*

<!-- kind: content · objectives: U1.1, U1.2 -->
```

- El número, el orden y el título de cada apartado vienen del diseño aprobado. La parte `*(mín. …)*` es opcional e informativa. El guion puede ser `—` o `-`.
- Cada apartado se convierte en una lección. Usa `###` para los subapartados; la prosa, las listas, las tablas Markdown y los bloques de código se convierten tal cual.
- Cada apartado tiene un `kind`: `intro` (el primero, si `design.intro_section` es `true`), `summary` (el último, si `design.summary_section` es `true`), `content` (desarrolla objetivos) o `activities` (sin objetivos: actividades de aprendizaje).
- Prosa completa, sin listas sueltas, **sin emojis** (consulta los símbolos permitidos más abajo). `verify` solo comprueba la regla de los emojis; la calidad de la prosa es una norma editorial.

### Etiquetas de objetivo

Todo apartado `content` termina con una etiqueta por cada objetivo que cubre, una por línea:

```markdown
*[Objetivo U1.1 — Crear]*
*[Objetivo U1.2 — Identificar]*
```

La etiqueta es metadato editorial: no se publica. `verify` lee los identificadores (`U1.1`) para comprobar que cada objetivo de la unidad se cubre al menos una vez. Solo exige una etiqueta por apartado `content` (las etiquetas en otros tipos de apartado no se leen) y cada objetivo de la unidad etiquetado en algún sitio: no compara las etiquetas con los objetivos que el diseño asigna a ese apartado ni comprueba que el identificador exista.

### Recursos multimedia

Un recurso multimedia reserva el sitio de una imagen, un vídeo u otro recurso hasta que se produce:

```markdown
> **[RECURSO MULTIMEDIA — Imagen]**
> **Título:** Nota adhesiva en un monitor
> **Descripción:** Una contraseña escrita en una nota pegada a la pantalla.
> **Cómo se elabora:** Fotografía de stock con licencia.
> **Especificaciones:** 1280x720 px, texto alternativo obligatorio.
```

Los cuatro campos son obligatorios. El `<tipo>` es uno de once tipos de recurso, escrito con la palabra del idioma del curso (en español: `Imagen`, `Ilustración`, `Icono`, `Vídeo`, `GIF animado`, `Infografía`, `Esquema/Diagrama`, `Simulación interactiva`, `Demo interactiva en terminal`, `Audio`, `Ayuda de trabajo`; las palabras en inglés están en la tabla siguiente). Cada tipo tiene además un id (`image`, `illustration`, `icon`, `video`, `animated_gif`, `infographic`, `diagram`, `simulation`, `terminal_demo`, `audio`, `job_aid`) que se usa en la configuración y en el manifiesto. Una **ayuda de trabajo** (una lista de comprobación o una guía rápida que el alumno descarga en PDF) lleva, después de los cuatro campos, su texto en Markdown en líneas que también empiezan por `>` (`> ## Comprueba`, `> - [ ] …` para una casilla, `> 1. …`); sus palabras no cuentan, y `verify` falla cuando no tiene texto (ver [Ayudas de trabajo](07-media.md#ayudas-de-trabajo)). La producción se explica en [07-media.md](07-media.md).

**Dónde va un recurso y cómo se maqueta.** Solo entre párrafos, es una figura con su pie. Un marcador de imagen con un quinto campo, `> **Disposición:** junto al texto` (en un curso en inglés `> **Layout:** beside the text`), va al lado del párrafo que se escribe justo después, y solo de ese: los párrafos siguientes van debajo, a todo el ancho. Junto a una lista se lleva la lista; un párrafo que presenta una lista (acaba en dos puntos) se lleva su lista, como los objetivos de una introducción. Varios marcadores seguidos, sin nada entre ellos, van juntos: en rejilla hasta cuatro imágenes y, si son más, en un carrusel de imágenes. Dentro de un panel de `:::accordion`, `:::tabs` o `:::carousel` (entre el texto de un panel `#### `), un marcador pasa a ser el medio de ese panel, uno por panel: un procedimiento sobre una pantalla es un carrusel en el que cada paso lleva su captura. En cualquier otra directiva se perdería, y `coursekit verify` falla; también falla con dos marcadores en un mismo panel. Los marcadores de dentro de los paneles se numeran con los de su apartado, en el orden en que se escriben.

**El plan visual.** El diseño decide qué verá el alumnado en cada apartado, en `design/visuals.yaml`, firmado con él por `coursekit approve design` (un cambio posterior pide una firma nueva, como uno de `matrix.json`):

```yaml
U1.S2:                         # unidad 1, apartado 2, como lo imprime `coursekit sync CODE --check`
  - {type: image, what: Captura de la ventana de configuración, con el campo de longitud mínima}
  - {type: infographic, what: Longitud frente a complejidad, una al lado de otra}
```

`coursekit sync` muestra el plan de cada apartado en su esqueleto (`<!-- kind: content · … · visuals: Imagen: …; Infografía: … -->`), quien redacta escribe un marcador para cada uno, y `coursekit verify` avisa cuando un apartado lleva menos recursos visuales que su plan, o cuando una clave no es un apartado o un tipo no es visual.

**Apoyo visual.** Cada apartado se ve, no solo se lee, y las interactividades no son imágenes. Antes de escribirlo, quien redacta decide qué verá el alumnado, según el tipo de contenido: una captura de la aplicación para cada paso de un procedimiento sobre una pantalla real; una fotografía (una `Imagen`) de una situación de trabajo, un lugar o un objeto, nunca una genérica; una `Ilustración` de una idea, en la línea de las ilustraciones de referencia de la marca; un `Icono` en grande para una idea en un signo; una infografía o un esquema para una comparación, una estructura o un proceso de un vistazo; un vídeo o un GIF animado para lo que se mueve. La introducción y el resumen llevan siempre uno (la introducción, una ilustración junto a sus objetivos: con `Disposición: junto al texto`, la frase que los presenta, acabada en dos puntos, y su lista van a su lado); un apartado de contenido que se queda sin ninguno dice por qué, con un comentario donde habría ido, solo cuando ninguna imagen ayudaría:

```markdown
<!-- SIN IMAGEN: una definición de tres líneas -->
```

(en un curso en inglés, `<!-- NO IMAGE: … -->`). Las interactividades no cuentan. `coursekit verify` lo comprueba (`content.visual_types`, `visual_sections` y `visual_decision`) y avisa, sin fallar nunca, cuando una unidad se queda corta: un apartado de contenido con un visual para más de `visual_per_words` palabras suyas, una unidad con menos de `photos_per_unit` fotografías o capturas (`photo_types`) o con menos de una por cada `photo_per_words` palabras de sus apartados de contenido, una unidad cuyas tres o más fotografías abren todas su apartado (una fotografía va donde el texto describe la situación que muestra: al principio, en medio o al final), y una unidad con tres visuales o más de los que más de `visual_mix_max` son infografías o esquemas (`drawn_types`); mira [Reglas y cifras reales](#reglas-y-cifras-reales). La revisión con IA añade los marcadores que faltan y juzga si cada uno lleva su idea. Una imagen que solo ambienta también merece la pena: «decorativa» solo quiere decir que no lleva texto alternativo ([Imágenes decorativas](07-media.md#imágenes-decorativas)).

### Qué cuenta como palabra

Solo cuenta el texto que lee el alumno: se descartan el recuadro del recurso (sus líneas `>`, hasta la primera línea que no empiece por `>`), las etiquetas de objetivo (cada una en su propia línea), los comentarios HTML y las líneas `:::` de las directivas. El texto *dentro* de una directiva sí cuenta, y también una cita Markdown simple (`> texto`). Las palabras son los fragmentos separados por espacios en blanco de lo que queda, así que un marcador de lista, un `####` o las barras de una tabla cuentan como uno cada uno. Se cuentan por apartado; la cabecera de la unidad no cuenta.

`coursekit outline` muestra otra cifra, aproximada: cuenta todas las palabras del apartado sin comentarios, incluidos los recuadros de recurso, las etiquetas y los nombres de directiva, así que sale más alta que la de `verify`. El número que vale es el que imprime `verify`.

### Tipos de recurso y claves de las directivas por idioma

Algunas palabras del formato se escriben en el idioma del curso, pero la configuración y el manifiesto no deben depender de ese idioma. Por eso un tipo de recurso tiene un **id** (siempre en inglés, igual en todos los cursos) y una **palabra** por idioma de contenido (`media_types` en `src/coursekit/lang/<código>.yaml`):

| Id | Contenido en inglés | Contenido en español |
|---|---|---|
| `image` | `Image` | `Imagen` |
| `illustration` | `Illustration` | `Ilustración` |
| `icon` | `Icon` | `Icono` |
| `video` | `Video` | `Vídeo` |
| `animated_gif` | `Animated GIF` | `GIF animado` |
| `infographic` | `Infographic` | `Infografía` |
| `diagram` | `Diagram` | `Esquema/Diagrama` |
| `simulation` | `Interactive simulation` | `Simulación interactiva` |
| `terminal_demo` | `Interactive terminal demo` | `Demo interactiva en terminal` |
| `audio` | `Audio` | `Audio` |
| `job_aid` | `Job aid` | `Ayuda de trabajo` |

- En `content.md` escribes en el recurso la **palabra** del idioma del curso (`> **[RECURSO MULTIMEDIA — Infografía]**`). No importan las mayúsculas ni los espacios alrededor, pero sí las tildes: en un curso en español `Video` e `Infografia` son errores, solo se aceptan `Vídeo` e `Infografía`. El guion del encabezado del recurso puede ser `—` o `-`.
- En cualquier otro sitio se usa el **id**: `content.placeholder_types` en `config/rules.yaml`, las claves de `types` y la lista `uses_theme` en `config/media.yaml` (consulta [04-configuration.md](04-configuration.md)) y `type` en `media/manifest.yaml › assets`. `coursekit media extract` convierte la palabra en el id, así que el manifiesto es el mismo sea cual sea el idioma del curso.
- Una palabra del otro idioma es un error: en un curso en español, `Infographic` falla con `tipo de recurso multimedia desconocido o no permitido 'Infographic' (usa: Imagen, Vídeo, GIF animado, …)`.

Las claves de las líneas `clave: valor` dentro de las directivas, y las pocas palabras que algunas admiten, también siguen el idioma del contenido (`directive_keys` y `directive_words` en el mismo fichero; la clave de objetivo es `question_objective_key`):

| Para qué | Contenido en inglés | Contenido en español |
|---|---|---|
| Texto de la pregunta | `question:` | `pregunta:` |
| Respuesta de `true-false` | `answer:` | `respuesta:` |
| Respuestas aceptadas de `short-answer` | `answers:` | `respuestas:` |
| Retroalimentación general, correcta e incorrecta | `feedback:` · `feedback-correct:` · `feedback-incorrect:` | `feedback:` · `feedback-correcto:` · `feedback-incorrecto:` |
| Imagen de `labelled-graphic` | `image:` | `imagen:` |
| Posición de un punto | `position:` | `posición:` |
| Título de `note` | `title:` | `título:` |
| Tipo de `note` e icono de una nota o un panel | `kind:` (`tip`, `warning`, `info`, `example`) · `icon:` | `tipo:` (`consejo`, `aviso`, `información`, `ejemplo`) · `icono:` |
| Objetivo de una pregunta | `objective:` | `objetivo:` |
| Barajar las opciones de una pregunta (`single-choice`, `multi-select`, `sorting-groups`) | `shuffle: yes` · `shuffle: no` | `barajar: sí` · `barajar: no` |
| Valor de `true-false` | `true` · `false` | `verdadero` · `falso` |
| Modo de un elemento de `pasapalabra` | `(starts)` · `(contains)` | `(empieza)` · `(contiene)` |

Los **nombres** de las directivas (`:::single-choice`, `:::tabs`…) son los mismos en los dos idiomas. Una clave que pertenece al otro idioma no se ignora: `coursekit assemble plan` y `coursekit verify` fallan con `la clave 'question:' es del idioma «en»; en este curso se usan: …` y enumeran las válidas. La referencia de formato que leen los agentes (`.coursekit/docs/content-format.md`) muestra las palabras del idioma del curso. Un idioma nuevo necesita `media_types`, `directive_keys` y `directive_words` en su `lang/<código>.yaml` (consulta `CONTRIBUTING.md`).

### Vídeos de canales oficiales

Un vídeo de un canal oficial (quien hace la aplicación, el organismo que publica una norma) se escribe en una línea propia, no como marcador:

```markdown
> **[Vídeo]** https://www.youtube.com/watch?v=abc123 Cómo fijar la longitud mínima de una contraseña
```

La etiqueta es `Vídeo` o `Video`; el texto después de la dirección es su pie. Una dirección de YouTube o de Vimeo, o la de un fichero de vídeo, pasa a ser un reproductor en el curso (`VIDEO` con `videoUrl` en creator; el reproductor de YouTube con privacidad mejorada, `youtube-nocookie.com`, en el backend html, con la dirección debajo para un LMS sin internet); cualquier otra dirección queda como texto. Quien redacta los busca con [`coursekit videos find`](03-commands.md#coursekit-videos) en los canales oficiales de `rules › videos › channels`; en un sitio que `rules › forbidden` lista, el vídeo tiene que estar aprobado o propuesto en `coursekit videos`, o `verify` falla.

### Dudas y marcas VERIFICAR

Cuando quien redacta no puede confirmar un dato (una versión, un comando, una opción, el nombre de un producto) con el material de referencia de `brief/`, busca su fuente oficial con `coursekit research --fact` y, si la encuentra, la añade a `brief/links.md` y cita el brief (la revisión la aprueba o la retira). Si no la encuentra, no se inventa el dato: deja `<!-- VERIFICAR: qué comprobar -->` junto al texto. Es un comentario HTML, así que no cuenta como palabras y no se publica. `coursekit verify` no busca estas marcas y una unidad pasa con ellas dentro: son una convención entre quien redacta y quien revisa. Quien revisa localiza cada una, la resuelve con el material o con una fuente oficial que encuentre (una afirmación que contradice el material es un hallazgo bloqueante) y la elimina. En el [modo handoff](02-workflow.md#modo-handoff), donde no se puede preguntar a nadie, las dudas quedan escritas en las unidades y en los informes. Las mejoras que cambian el enfoque no las aplica quien revisa: van bajo «Propuestas pendientes de decisión humana» en `reviews/unit-NN-ai-review.md`, para que la persona las resuelva antes de firmar.

## Formato de `assessment.md`

Las actividades sumativas de la unidad, en el orden en que se hacen. Un encabezado `##` por cada actividad del diseño, con estos subapartados `###`:

```markdown
# Unidad 1 — Actividades de evaluación

## ACTIVIDAD DE EVALUACIÓN 1.1 — Test de la unidad
### Objetivos que evalúa
### Instrucciones para el alumnado
### Desarrollo e implementación
### Corrección automática y puntuación
### Intentos y retroalimentación
### Banco de preguntas
```

| Español | Inglés |
|---|---|
| `Objetivos que evalúa` | `Objectives assessed` |
| `Instrucciones para el alumnado` | `Instructions for the learner` |
| `Desarrollo e implementación` | `Development and implementation` |
| `Corrección automática y puntuación` | `Automatic marking and scoring` |
| `Intentos y retroalimentación` | `Attempts and feedback` |
| `Banco de preguntas` | `Question bank` |

El montaje carga en la lección de evaluación de la plataforma solo lo que hay bajo **Instrucciones para el alumnado** y **Banco de preguntas** (texto y directivas); los demás subapartados documentan la actividad para el equipo. Pon las directivas de pregunta (consulta más abajo) en el banco. Toda pregunta lleva la clave de objetivo y retroalimentación.

- `verify` no comprueba los encabezados de `assessment.md`, pero el montaje los empareja exactamente, con las palabras del idioma del curso: un `### Banco de preguntas` mal escrito no carga ninguna pregunta. Se construye una lección de evaluación por cada encabezado `## ACTIVIDAD DE EVALUACIÓN`.
- `verify` cuenta todas las directivas de pregunta del fichero, estén donde estén. Una colocada en otro subapartado cuenta para `verify`, pero nunca llega al alumno.
- La nota de aprobado, los intentos y el peso de un test no se leen del Markdown: salen de su actividad de evaluación en el diseño (`notaAprobado`, `intentosMax`, `peso`) y, para lo que el diseño deja vacío, de `course.yaml › design.grading` (`passing_score` y `attempts`; consulta [Calificación de un test](08-assembly.md#calificación-de-un-test)). Los subapartados `Corrección automática y puntuación` e `Intentos y retroalimentación` solo documentan la actividad.

## Directivas

Una directiva es un bloque que se convierte en un elemento interactivo del curso:

```markdown
:::tabs
#### Longitud
La longitud importa más que la complejidad.
#### Unicidad
No reutilices nunca una contraseña.
:::
```

`:::nombre` abre el bloque y una línea con solo `:::` lo cierra. Las directivas no se pueden anidar (solo los [bloques adaptativos](#bloques-adaptativos) contienen otras directivas) y las líneas dentro de bloques de código se ignoran. El registro está en `src/coursekit/defaults/directives.yaml`; un proyecto puede cambiarlo en `config/directives.yaml` (su copia completa está en `config/directives.example.yaml`).

### Roles

| Rol | Significado |
|---|---|
| `interactive` | Cuenta para el mínimo de interactivas de un apartado `content` |
| `question` | Pregunta de práctica o de evaluación; necesita la clave de objetivo |
| `simulation` | Una simulación del enfoque basado en decisiones (`scenario`, `conversation`); su cuerpo es YAML (ver [Simulaciones](#simulaciones)); cuenta como interactiva |
| `static` | Texto destacado; **no** cuenta como interactivo |

### Tabla de directivas

| Directiva | Brick de creator | Rol | Uso | Backend html |
|---|---|---|---|---|
| `accordion` | `ACCORDION` | interactive | Contenido largo dividido en secciones plegables que se abren a demanda | ✔ |
| `tabs` | `TABS` | interactive | Vistas alternativas de contenido relacionado en pestañas | ✔ |
| `carousel` | `CAROUSEL` | interactive | Diapositivas paso a paso, con portada y resumen opcionales | ✔ |
| `carousel-quotes` | `CAROUSEL_QUOTES` | interactive | Conjunto rotatorio de citas o testimonios | ✔ |
| `flashcards` | `FLASHCARD_CAROUSEL` | interactive | Memorizar y recordar, una tarjeta cada vez (término ↔ definición) | ✔ |
| `flashcard-gallery` | `FLASHCARD_GALLERY` | interactive | Rejilla de tarjetas para autoevaluar el recuerdo | ✔ |
| `labelled-graphic` | `LABELLED_GRAPHIC` | interactive | Imagen con puntos calientes que explican sus partes (diagramas) | ✔ |
| `timeline` | `TIMELINE` | interactive | Hechos o pasos cronológicos o secuenciales | ✔ |
| `dialog` | `DIALOG` | interactive | Conversación guionizada entre personajes (roleplay, ejemplos resueltos) | ✔ |
| `word-search` | `WORD_SEARCH` | interactive | Sopa de letras; refuerzo de vocabulario | ✔ |
| `wordle` | `WORDLE` | interactive | Adivinar la palabra; vocabulario | ✔ |
| `hangman` | `HANGMAN` | interactive | Ahorcado; vocabulario | ✔ |
| `pasapalabra` | `PASAPALABRA` | interactive | Rosco con una pista por letra; repaso amplio de un tema | ✔ |
| `memory` | `MEMORY` | interactive | Parejas de memoria; recuerdo y asociación | ✔ |
| `trivial` | `TRIVIAL` | interactive | Trivial por categorías; repaso gamificado | ✔ |
| `single-choice` | `SINGLE_CHOICE` | question | Comprobar la comprensión con una única opción correcta | ✔ |
| `multi-select` | `MULTI_SELECT` | question | Evaluar cuando varias opciones pueden ser correctas | ✔ |
| `true-false` | `TRUE_FALSE` | question | Comprobación rápida de una afirmación | ✔ |
| `sorting` | `SORTING` | question | Ordenar elementos en la secuencia correcta | ✔ |
| `match` | `MATCH` | question | Emparejar elementos de la izquierda con los de la derecha | ✔ |
| `sorting-groups` | `SORTING_GROUPS` | question | Clasificar elementos en sus categorías | ✔ |
| `fill-in-the-blank` | `FILL_IN_THE_BLANK` | question | Recordar palabras concretas dentro de una frase (huecos) | ✔ |
| `order-words` | `ORDER_WORDS` | question | Reconstruir frases a partir de palabras desordenadas | ✔ |
| `short-answer` | `SHORT_ANSWER` | question | Respuesta libre comparada con una lista de respuestas aceptadas | ✔ |
| `note` | `NOTE` | static | Nota, consejo o advertencia separada del texto principal | ✔ |
| `highlight` | `HIGHLIGHT` | static | Destacar una idea clave | ✔ |
| `quote` | `QUOTE` | static | Cita de una persona experta o fuente, con atribución | ✔ |
| `reflection` | `NOTE` | static | Reflexión de cierre de una unidad: preguntas abiertas sobre lo que hizo el alumno, qué cambiaría y cómo lo aplicará | ✔ |

Los juegos (`word-search` a `trivial`) cuentan como interactivos; úsalos con moderación, para repasar o premiar. Son práctica: no se califican ni se mandan al LMS. Todas las directivas, juegos incluidos, se construyen como se describe en [Componentes](08-assembly.md#componentes). Una cita Markdown simple (`> texto`) que no sea un recurso multimedia se convierte en un brick `HIGHLIGHT`.

El resto del Markdown se convierte en bricks sin directiva: los párrafos en `TEXT`, los encabezados `###`–`######` en `HEADING`, las listas en `LIST`, las tablas en `TABLE` y los bloques de código en `CODE`. Los recursos multimedia se explican en [07-media.md](07-media.md).

### Estructura interna

Lo que no siga estas formas falla al convertir la unidad (`verify` lo indica).

| Directiva | Estructura interna |
|---|---|
| `accordion`, `tabs`, `carousel` | Un `#### Título` por panel, pestaña o diapositiva, seguido de texto Markdown; opcionalmente `icono: <nombre>` justo bajo el título (un icono del juego del proyecto, pequeño encima del texto cuando el panel no lleva otro medio) y un marcador multimedia |
| `timeline` | `#### <fecha> — <título>` por hito (sin ` — `, toda la línea es el título) + texto |
| `flashcards`, `flashcard-gallery` | `#### Anverso` + texto del reverso |
| `labelled-graphic` | `imagen: <título exacto del recurso de imagen>`, después `#### Punto` + texto; opcional `posición: x,y` (0–100) bajo cada punto |
| `dialog` | `**Personaje:** línea`, una por línea |
| `carousel-quotes` | Una cita por párrafo, con `— autor` en su última línea |
| `note` | Línea opcional `título: …` (título por defecto: `Nota`), opcional `tipo: consejo`, `aviso`, `información` o `ejemplo` (el icono de ese tipo de nota, `media › icons › note`) o `icono: <nombre>` (un icono del juego del proyecto) + texto |
| `highlight` | Texto |
| `quote` | Cita + `— autor` en la última línea |
| `reflection` | Línea opcional `título: …` (título por defecto: `Para reflexionar`) + dos o tres preguntas abiertas; va en el apartado de resumen |
| `word-search`, `wordle`, `hangman` | `- PALABRA` por línea |
| `memory` | `- contenido de la tarjeta` por línea |
| `pasapalabra` | `- A (empieza): definición :: RESPUESTA` (o `(contiene)`) por línea; la respuesta admite alternativas separadas por `/` (`RESPUESTA/OTRA`) |
| `trivial` | `#### Categoría`, después bloques con `pregunta: …` y opciones `- [x]` / `- [ ]`, separados por una línea en blanco |

La `imagen:` de un `labelled-graphic` se empareja con el título de un recurso de `media/manifest.yaml`, así que el recurso debe existir en el manifiesto (ejecuta antes `coursekit media extract`) y estar producido. Si no, `assemble` solo avisa (`labelled-graphic: la imagen 'X' aún no está producida`) y el gráfico se queda sin imagen. Solo las líneas anteriores al primer `####` son claves del propio gráfico; una `posición:` va bajo el punto al que pertenece. El agente de multimedia da las posiciones mirando la imagen y `coursekit media anchors` dibuja una cruceta donde va cada punto, que se queda en la imagen ([Imágenes con puntos](07-media.md#imágenes-con-puntos)).

Una imagen se ve o se explora, nunca las dos cosas. La ficha de un `labelled-graphic` va en el mismo apartado, justo antes, y solo declara el recurso: el gráfico muestra la imagen, que `assemble` no pone además sola (mientras no está producida, la ficha conserva su nota). `verify` avisa cuando el gráfico nombra la ficha de otro apartado, que allí sacaría la imagen sola. La imagen de un gráfico es una base para los puntos, no una infografía: las partes con rótulos cortos, y lo que significa cada parte en su punto. Cuando una idea se entiende de un vistazo (una comparación, un proceso), es una infografía sola y el apartado lleva otra interactividad.

Dentro de una directiva, una línea que empieza por una palabra en minúsculas y dos puntos (`consejo: …`) se lee como una clave, no como texto. En `note`, `highlight`, `quote` y `carousel-quotes` se elimina en silencio del texto publicado; en las demás directivas, una clave del otro idioma provoca el error descrito más arriba. Escribe `Consejo:` con mayúscula o reformula la frase. Las claves van en una línea propia, no detrás de un marcador de lista.

### Directivas de pregunta

```markdown
:::single-choice
objetivo: U1.1
pregunta: ¿Cuál es la contraseña más robusta?
- [ ] Verano2024!
- [x] caballo correcto bateria grapa rio
- [ ] P@ssw0rd
feedback-correcto: Ganan la longitud y la aleatoriedad.
feedback-incorrecto: Repasa el apartado sobre la longitud.
:::
```

| Directiva | Cuerpo |
|---|---|
| `single-choice` | Opciones `- [x]` / `- [ ]`; exactamente una `- [x]` |
| `multi-select` | Opciones `- [x]` / `- [ ]` |
| `true-false` | `respuesta: verdadero` o `respuesta: falso` |
| `sorting` | Una lista en el orden correcto |
| `match` | Líneas `- término :: definición` |
| `sorting-groups` | `#### Categoría` + lista de sus elementos |
| `fill-in-the-blank` | Huecos escritos en `pregunta:` con la palabra correcta entre llaves, como `{larga}` (varias respuestas aceptadas: `{a/b}`); no hay línea `respuesta:` |
| `order-words` | Una `- frase completa` por frase |
| `short-answer` | `respuestas: a \| b \| c` |

Cada clave va en una sola línea. Los nombres de clave dentro de las directivas (`pregunta:`, `respuesta:`, `respuestas:`, `feedback-correcto:`, `feedback-incorrecto:`, `feedback:`, `título:`, `imagen:`, `posición:`, `barajar:`) y la clave de objetivo (`objetivo:`) son los del idioma del contenido que se muestra aquí; un curso en inglés escribe `question:`, `answer:`, `objective:`… (consulta [Tipos de recurso y claves de las directivas por idioma](#tipos-de-recurso-y-claves-de-las-directivas-por-idioma)). Mezclar idiomas es un error.

Las opciones de un `single-choice`, un `multi-select` o un `sorting-groups` se muestran en otro orden a cada alumno, en la práctica y en las evaluaciones (`delivery › shuffle_options`, consulta [Configuración](04-configuration.md)). Una pregunta que debe conservar su orden (una escala de menos a más, opciones que solo se leen bien seguidas) lo dice con `barajar: no`; una que debe barajarse cuando el curso no lo hace, con `barajar: sí`. La clave solo va en esas tres directivas (en otra es un error) y lleva las palabras del idioma del curso.

`pregunta:` es obligatoria, pero `verify` solo avisa cuando falta `objetivo:`. Una pregunta sin `pregunta:`, un `multi-select` sin ningún `- [x]`, un `match` sin ningún par `::` o un `short-answer` sin `respuestas:` pasa `verify` y se publica vacía o rota, así que revísalas a mano. `objetivo:` lleva el identificador de un objetivo de la unidad (`U1.1`); su valor no se valida. Toda pregunta debería llevar además retroalimentación (`feedback-correcto:`, `feedback-incorrecto:` o `feedback:`); es una norma editorial que `verify` no comprueba.

El texto que lee el alumno nombra los objetivos por lo que dicen, nunca por su identificador: la introducción enumera «Descomponer un proyecto en encargos pequeños», no «U6.1 — Descomponer un proyecto…». Los identificadores van solo en las etiquetas de objetivo, en la clave `objetivo:` de las preguntas, en las simulaciones y en los comentarios; `verify` da un error con un identificador en cualquier otro sitio de `content.md`.

Lo que `verify` no puede comprobar lo sigue el redactor y lo comprueba la revisión (skills `content-writing` y `content-review`):

- Solo la interfaz, la norma o el producto tal como son en la versión que enseña el curso: nunca lo que fueron («se ha retirado», «antes se llamaba»), salvo que el cambio sea lo que enseña el objetivo.
- Un glosario va como `:::flashcard-gallery` (tarjetas en cuadrícula), nunca como el carrusel `:::flashcards`; cuando sus definiciones no caben en una tarjeta (más de `content.card_max_words`), el glosario entero va como `:::accordion` (`verify` avisa de una tarjeta demasiado larga).
- Una lista cuyos elementos tienen cada uno un título y una descripción nunca va como lista: con dos elementos va como `:::tabs` y con más como `:::accordion`, un `#### Título` por elemento. Un proceso (pasos en orden) va siempre como `:::carousel`, una diapositiva por paso, nunca como lista numerada; una ayuda de trabajo conserva sus pasos numerados (`verify` avisa cuando encuentra una de estas listas).
- Una pregunta `sorting` u `order-words` tiene un solo orden defendible, y su retroalimentación de acierto dice por qué.
- El banco del test pone al alumno ante situaciones nuevas, no las de la práctica (`verify` avisa cuando una pregunta del banco comparte demasiadas palabras con una de práctica, `rules › content.bank_practice_overlap`).
- Toda retroalimentación es pedagógica: la de acierto dice por qué la respuesta es correcta y la de error por qué la elección es incorrecta y por qué la correcta lo es (el cálculo, la razón), porque también la lee quien falla; «Correcto» o «Repasa el apartado 2» sin más no es retroalimentación. Nombra las opciones por su contenido («la respuesta correcta es la que dice que…»), nunca por su posición o su letra, ni con «ambas», «todas las anteriores» o «ninguna de las anteriores» (`verify` da un error en las posicionales); el texto previo a una actividad no da la respuesta; un `fill-in-the-blank` acepta los sinónimos que escribiría un alumno y nunca pide un nombre que se inventó el contenido.
- Cada actividad de aprendizaje mantiene el tipo que le da el diseño (`verify` avisa cuando su sección no tiene ninguna de las directivas de `directives › activity_types`; un `hotspot_analysis` es un escenario con `hotspots`, no una selección múltiple).
- Cuando el diseño está desfasado (contradice el brief, las notas, `decisions.md` o la interfaz real), el redactor lo sigue, marca el sitio con `<!-- VERIFICAR -->` y lo lista en su resumen en «Diseño desfasado» para que decida una persona; nunca lo rodea en el texto.
- Las especificaciones de un marcador de recurso respetan la guía de estilo de los recursos (`theme/branding/media-style.md`), que el redactor lee antes de describir un recurso.

### Errores típicos

Lo que el público hace mal hoy, y por qué, forma parte del diseño: `design/misconceptions.yaml` recoge, por objetivo, al
menos `misconceptions.per_objective` errores típicos (2 por defecto), escritos por el agente de diseño en el idioma del
curso y firmados con el diseño. El contenido pone delante del alumno cada error de los objetivos de una unidad y lo
explica:

```yaml
U1.1:
  corta: Pensar que ocho caracteres bastan si llevan símbolos
  anio: Cambiar solo el año de la contraseña de siempre
U1.2:
  mascota: Usar el nombre de la mascota porque nadie lo sabe
```

- En `single-choice` y `multi-select`, cada distractor es uno de esos errores y termina con su id entre `‹ ›`:
  `- [ ] Verano2024! ‹anio›`. El alumno nunca lo ve (se quita al montar) y la retroalimentación dice por qué la opción
  es incorrecta.
- En una simulación, una decisión que representa uno lo dice con `error: anio`; su `feedback` o el debriefing lo
  explican. `coursekit paths` lo muestra junto a la decisión.

`coursekit verify` falla cuando un error de los objetivos de la unidad no aparece en ningún distractor ni decisión de la
unidad, cuando un `‹id›` o un `error:` no está en el fichero y cuando la opción correcta lleva uno; avisa de los
distractores y de las decisiones que restan puntos sin él. Sin el fichero solo avisa (un curso firmado antes de que
existiera); `coursekit approve design` lo pide cuando `misconceptions.per_objective` es mayor que 0.

### Componentes que no son directivas

Si el nombre de una directiva no está en el registro, `verify` falla y sugiere el equivalente:

| Componente habitual | Usa en su lugar |
|---|---|
| stepper | `carousel` (o `timeline` si es una secuencia temporal) |
| hotspots | `labelled-graphic` |
| reveal | `accordion` o `flashcards` |
| toggle-compare | `tabs` |
| checklist | `multi-select` (como autoevaluación) |
| tooltips | `note`, o un glosario en un `accordion` |
| modal | `accordion` |
| branching-scenario | `dialog` (ramas complejas: recurso `Simulación interactiva`) |
| simulated-terminal | recurso `Demo interactiva en terminal` |

## Cursos expositivos

En un curso expositivo (`design.approach: expository`) cada apartado de contenido sigue el ciclo de `rules › expository ›
cycle`, basado en los primeros principios de instrucción y en cómo aprenden los adultos (quieren ver para qué les sirve algo
en su trabajo y parten de lo que ya saben o hacen):

| Parte | Qué es |
|---|---|
| `problem` | el apartado se abre con una tarea o una situación del trabajo del público y lo que está en juego, no con una definición |
| `activation` | lo que el alumno ya sabe o hace, o lo que enseñó la unidad anterior, para construir sobre ello |
| `demonstration` | el principio explicado y mostrado en un ejemplo resuelto, paso a paso, con el porqué de cada paso |
| `application` | las actividades de aprendizaje del apartado, con menos ayuda cada vez: primero una para completar, después el problema entero |
| `integration` | cómo lo usará el alumno en su propio trabajo |

Un proyecto (`config/rules.yaml`) o un curso (`course.yaml › rules`) deja solo las partes que quiere; una lista vacía deja los
apartados sin un orden fijo. La **introducción** de la unidad la presenta desde el problema que resuelve y, con `activation`,
conecta con lo que el alumno ya hace; el **resumen** hace la `integration` en su `:::reflection`. Ninguno tiene más palabras
por ello. Un apartado de contenido repite la activación o la integración solo cuando aporta algo propio, para que no acaben
todos los apartados con la misma frase.

La redacción sigue también reglas de **carga cognitiva**: tramos de prosa de `content.chunk_max_words` palabras como mucho,
divididos por ideas (un encabezado que nombra la idea, una directiva que ordena el contenido; nunca una lista puesta solo para
cortar), una idea por párrafo de `content.paragraph_max_words` palabras como mucho, encabezados que dicen la idea, el término clave en negrita cuando se define, el mismo término
para lo mismo, los términos antes del procedimiento que los usa, los procesos como `:::carousel`, una diapositiva por paso, nada decorativo, el
texto que explica un medio junto a él, y en un vídeo la voz no lee lo que hay en pantalla. Algunas actividades de aprendizaje
recuperan un objetivo de una unidad anterior (práctica espaciada). `coursekit verify` solo comprueba los tramos de prosa y la longitud de los párrafos; la
revisión comprueba el resto con su criterio de pedagogía. En un curso importado el ciclo y los tramos no se aplican al texto
del cliente: la revisión solo propone cómo mejorarlo.

## Cursos basados en decisiones

Un curso tiene un **enfoque** (`course.yaml › design.approach`, elegido con `coursekit new --approach`; por defecto,
`rules › defaults.approach`):

- `expository`: cada apartado explica y después practica y evalúa, con el ciclo de [Cursos expositivos](#cursos-expositivos). Es lo que describe todo lo anterior de esta página.
- `decision-based`: el alumno no empieza leyendo. Cada apartado de contenido abre con una **simulación** en la que decide,
  se equivoca o acierta y ve las consecuencias; la explicación llega después y parte de lo que acaba de vivir. El curso
  conserva alrededor de las simulaciones todas las directivas y recursos de un curso expositivo.

Las partes de un apartado de contenido siguen `rules › decision_based › cycle`:

| Parte | Qué es |
|---|---|
| `challenge` | una simulación abre el apartado, sin texto antes |
| `explanation` | cualquier contenido (texto, pestañas, gráficos con etiquetas, vídeo, diálogos…), construido sobre lo que el alumno acaba de vivir |
| `practice` | directivas interactivas y preguntas sobre lo explicado |
| `decide_again` | una segunda simulación, más corta o una variante, en la que se aplica lo aprendido (opcional: `decision_based › optional`) |
| `closing` | la idea clave y el enlace con el siguiente reto |

Las reglas del enfoque están en [`rules`](04-configuration.md#rules-reglas-de-producción) (`decision_based.*`). En un
curso basado en decisiones `coursekit verify` comprueba además que cada apartado de contenido **abre con una simulación**
(antes solo puede haber títulos y comentarios), que tiene `decision_based.min_simulations_per_content_section` y que cada
objetivo de la unidad se practica en alguna (`objective`).

Este enfoque está en construcción: los agentes lo diseñan, lo redactan y lo revisan (mapa de acciones, biblia narrativa,
simulaciones, bloques adaptativos, [`coursekit paths`](03-commands.md#coursekit-paths) para revisar todos los caminos) y
`coursekit verify` lo comprueba, y los dos backends lo montan: html lo juega en el paquete ([Componentes](08-assembly.md#componentes)); creator
monta cada simulación como un EMBED de su propio paquete y la rama neutra de los bloques adaptativos, y la puntuación de las
simulaciones no llega a su SCORM ([Simulaciones en creator](08-assembly.md#simulaciones-en-creator)).

### Biblia narrativa

Un curso basado en decisiones tiene **una historia** para todo el curso. El agente de diseño la escribe con el diseño en
`courses/<CODE>/design/story.md`, teniendo en cuenta la sección *Historia* de `brief/notes.md` (del curso y del proyecto),
donde puedes describir el mundo, el sector, el tono y los personajes que quieres. Es Markdown con una cabecera YAML que
coursekit lee:

```markdown
---
world: ACME, una aseguradora mediana, hoy
protagonist: {role: auxiliar administrativo recién llegado, mission: mantener seguras las cuentas del equipo en la mudanza a la nube}
characters:
  - name: Marta
    role: responsable de seguridad informática
    personality: tranquila, directa
    speech: frases cortas
    look: unos cuarenta años, pelo corto canoso, gafas, americana azul marino
    expressions: [neutral, preocupada, satisfecha]
    voice: ""
---
# Biblia narrativa — Contraseñas seguras

## Mundo
## Protagonista
## Reparto
## Arco
## Mapa de simulaciones
```

Las claves de un personaje son `name` (obligatoria y única), `role`, `personality`, `speech`, `look` (para las
ilustraciones), `expressions` (las que necesitan las simulaciones) y `voice` (se elige con el multimedia). El resto del
fichero es prosa para los agentes y para ti: el mundo, el arco del curso y el mapa de simulaciones (qué simulación va en
cada apartado, qué objetivos practica y qué está en juego).

[`coursekit approve design`](03-commands.md#coursekit-approve) la firma con el diseño: se niega si falta o si su cabecera no
es válida (`world`, `protagonist` y `characters` obligatorias), y un cambio posterior de `story.md` invalida la firma, igual
que un cambio de `matrix.json`. `coursekit verify` comprueba que todo personaje que usa una simulación (`character`,
`characters` de las escenas) está en el reparto, y también quien habla en un `:::dialog`: por su nombre completo, por su
nombre de pila si nadie más del reparto lo tiene («Aisha» por «Aisha Benali») o como `Tú` / `You`, el alumno, que no tiene
retrato.

### Simulaciones

`:::scenario` y `:::conversation` (cualquier curso puede usarlas). Su cuerpo es **YAML con un esquema fijo en inglés**; solo
los textos van en el idioma del curso. Lo que se lee en su camino más largo (situación, variantes, decisiones tomadas, su
feedback y el debriefing) cuenta como palabras de su apartado, al mismo ritmo que el resto del curso, más
`decision_based.decision_seconds` por decisión. Las simulaciones evaluables de `assessment.md` cuentan en el apartado de
actividades de su unidad, que el diseño reserva para ellas; una simulación nunca puede durar más que su apartado.

```markdown
:::scenario
id: call
title: La llamada de soporte
skin: phone
objective: [U1.1, U1.2]
scored: true
state: {risk: 0, trust: 2, called: false}
scenes:
  begin:
    background: Puesto de Marta en ACME
    characters: [{name: Technician, expression: hurried}]
    text: |
      Son las 9:10 y suena tu teléfono. Alguien de soporte necesita tu contraseña
      «para migrar tu buzón antes de las 10».
    checkpoint: true
    choices:
      - {text: Se la doy, goto: leak, effects: {risk: 3}, score: -2}
      - {text: Le pido su extensión y le llamo yo, goto: safe, set: {called: true}, score: 2}
      - {text: Lo consulto antes con mi responsable, goto: safe, if: "trust >= 2 && !called", score: 1}
    hotspots:
      - {label: Pósit en el monitor, area: [62, 30, 8, 6], goto: note, effects: {risk: 1}}
  note:
    text: Tu contraseña está escrita en el pósit.
    next: [{if: "risk >= 1", goto: leak}, {goto: safe}]
  safe:
    text: El «técnico» cuelga.
    ending: good
    debriefing: Verificar por otro canal desmonta el engaño.
  leak:
    text: Tres días después tu cuenta envía 400 correos a clientes.
    variants: [{if: "risk >= 4", text: "Y el pósit seguía en el monitor."}]
    ending: bad
    debriefing: La urgencia es la palanca habitual de la ingeniería social.
:::
```

| Clave | Valor |
|---|---|
| `id` | Único en el curso: minúsculas, números y `_` (sin `-`). El contenido lee su estado como `id.variable`. |
| `title` | Título que ve el alumno. |
| `skin` | Opcional: la aplicación en la que ocurre: `mail-desktop`, `mail-web`, `chat-workspace`, `messenger`, `phone`, `browser` (ver [Pieles](#pieles)). |
| `screen` | Con una `skin`: lo que muestra la aplicación, para todas las escenas (cada escena puede añadir su propio `screen`). |
| `character` | Solo en `conversation`, obligatoria: la persona con la que habla el alumno. |
| `objective` | `U1.2` o una lista: los objetivos que practica. |
| `scored`, `weight` | Si cuenta para la nota (por defecto `false`) y su peso entre las evaluables (por defecto 1). |
| `audio` | `true`: cada escena tiene su narración (su `text`; las variantes no se narran), con la voz del personaje de una conversación o la del curso; `coursekit media narrate` la produce y el reproductor la ofrece bajo la escena, sin reproducirla sola (por defecto `false`). |
| `pass_requires` | Solo evaluables: una condición que cumple todo camino que aprueba, para la conducta sin la que nadie debería aprobar (p. ej. `"reported"`). `coursekit verify` falla si un camino aprueba sin ella, y avisa si un camino llega a un final `good` y suspende, o a uno `bad` y aprueba (aprobado: `design.grading.passing_score`). |
| `state` | Variables y su valor inicial: números, `true`, `false`. |
| `start` | Escena inicial; por defecto, la primera. |
| `scenes.<id>` | `text` (obligatorio), `skin` (otra aplicación para esta escena), `screen`, `background`, `layers` (`image`, `area`, `if`), `characters` (`name`, `expression`, `position`: `left`, `right` o `center` en una escena con fondo), `variants` (`if`, `text`: texto añadido cuando se cumple la condición), `checkpoint` (el alumno puede volver aquí si `decision_based.rewind` está activo) y **una** salida: `choices`, `hotspots`, `next` o `ending`. |
| Una opción o zona | `text` (opción) o `label` y, o bien `area` `[x, y]` o `[x, y, ancho, alto]` en % de la escena, o bien `target`, una parte de la pantalla de la piel (zona); `goto`; opcionalmente `if`, `effects` (suma a variables), `set` (les da un valor), `score` (puntos, positivos o negativos), `feedback` y `error` (el [error típico](#errores-típicos) que representa). |
| `next` | Avanza sin decisión: una lista de `{if, goto}`; la primera que se cumple. |
| `symptoms` | Diagnóstico: una lista de lo que observa el alumno, bajo el texto; las causas posibles son las `choices` de la escena. |
| `clues`, `min_clues` | Investigación: una lista de `{label, text}` que el alumno abre una a una; las decisiones aparecen cuando ha abierto `min_clues` (por defecto, todas). No cambian el estado. La escena necesita `choices` o `hotspots`. |
| `inbox` | Clasificar cada mensaje en una categoría: `categories` (dos o más), `items` (`{text, answer}`, `answer` una de las categorías), `points` por mensaje bien clasificado (por defecto 1) y `store`, una variable de `state` que guarda cuántos acertó. El alumno responde todos, confirma, ve cuáles acertó y sigue por el `next` de la escena (con condiciones sobre `store`); sin `choices`. Cada resultado posible (de ninguno a todos bien) es una salida para `paths` y `verify`. |
| `allocation` | Repartir hasta `total` (un número entero) entre `options` (`{label, target: [mínimo, máximo]}`, enteros de 1 a `total`, con mínimos que suman como mucho `total`); una opción está bien cuando su parte cae en su objetivo. `points`, `store` y la salida, como en `inbox`. |
| `ending` | `good`, `mixed` o `bad`, con su `debriefing` (obligatorio). |

**Condiciones** con sintaxis de código, igual en todos los idiomas: `risk >= 3 && !called || trust < 2`, con números, `true`,
`false`, `+`, `-`, `==`, `!=`, `<`, `<=`, `>`, `>=`, `!`, `&&`, `||` y paréntesis (entre comillas en YAML).

**Puntos:** cada decisión suma o resta su `score`. La nota de una simulación evaluable es la puntuación del camino del alumno
sobre la máxima alcanzable, que calcula `coursekit verify`; una simulación evaluable necesita algún camino que sume puntos.

[`coursekit paths`](03-commands.md#coursekit-paths) escribe todos los caminos con un diagrama para la revisión. `coursekit verify` recorre todos los caminos de cada simulación con su estado e informa de escenas desconocidas o
inalcanzables, callejones sin salida (una escena en la que, con algún estado, no queda ninguna opción), finales sin
debriefing, variables no declaradas, condiciones no válidas e ids repetidos en el curso.

### Pieles

Con `skin`, la simulación ocurre dentro de una aplicación dibujada en HTML: texto real (lo leen los lectores de pantalla,
se traduce y se edita sin imágenes nuevas), el aspecto de las aplicaciones que se usan a diario, pero nunca sus nombres,
logotipos ni iconos. Lo que muestra sale de `screen`: el de la simulación, completado por el de cada escena (una escena
solo escribe lo que cambia). Una escena con `background` ocurre en ese lugar, no en la pantalla; una escena puede ocurrir en otra aplicación con su propia `skin` (un mensaje del chat te
manda al correo): entonces muestra solo su propio `screen`, y al volver a la primera aplicación esta sigue como estaba.
`body` y `text` son Markdown.

| Piel | Recuerda a | `screen` | `target` de una zona |
|---|---|---|---|
| `mail-desktop` | un cliente de correo de escritorio: barra de título, cinta, carpetas, lista y panel de lectura | `app`, `account`, `folder`, `inbox` (lista de `from`, `subject`, `preview`, `time`, `unread`), `message` (`from`, `address`, `to`, `subject`, `time`, `body`, `attachments`) | `sender`, `address`, `subject`, `attachment:N`, `link:N`, `inbox:N` |
| `mail-web` | un correo web: barra de búsqueda, botón de redactar, el mensaje abierto o la lista | como `mail-desktop` | como `mail-desktop` |
| `chat-workspace` | un chat de equipo: barra lateral, canales, conversación | `app`, `team`, `channel`, `channels`, `messages` (lista de `from`, `time`, `text`, `me`) | `message:N`, `link:N` |
| `messenger` | una aplicación de mensajería del móvil: cabecera con el contacto, burbujas con sus marcas de leído | `contact`, `status`, `messages` | `message:N`, `link:N` |
| `phone` | un móvil: una llamada entrante, una llamada o mensajes de texto | `caller`, `number`, `state` (`incoming`, `call`, `sms`), `time`, `messages` | `caller`, `number`, `message:N`, `link:N` |
| `browser` | un navegador: pestaña, barra de direcciones con su estado de seguridad, la página | `url`, `title`, `secure` (`false` muestra «No es seguro»), `body` | `url`, `lock`, `link:N` |

Una zona con `target` convierte esa parte de la pantalla en lo que se pulsa (por ejemplo la dirección del remitente de un
correo sospechoso, o un enlace: `link:1` es el primer enlace del mensaje o de la página), en lugar de un `area` de un fondo.
Los enlaces nunca salen del curso. En las pieles de chat (`chat-workspace`, `messenger`, `phone`) los `messages` de cada
escena se van sumando a lo largo del camino, como en la aplicación real: cada escena escribe solo sus mensajes nuevos. En
una `conversation` con una de ellas, el intercambio aparece dentro de la aplicación.

```yaml
skin: mail-desktop
screen:
  inbox:
    - {from: Finanzas, subject: "URGENTE: factura pendiente", time: "9:14", unread: true}
  message:
    from: Finanzas
    address: finanzas@acme-pagos.example
    subject: "URGENTE: factura pendiente"
    body: |
      Aprueba la factura 2024-118 **antes de las 12:00** desde este [enlace seguro](https://acme-pagos.example/factura).
scenes:
  start:
    text: Este correo está arriba del todo en tu bandeja. ¿Qué te llama la atención?
    hotspots:
      - {label: La dirección del remitente, target: address, goto: detectado, score: 2}
      - {label: El enlace, target: "link:1", goto: pulsado, score: -2}
```

#### Pieles del proyecto

Un proyecto puede añadir sus propias pieles (un gestor de incidencias, una herramienta interna, una caja registradora) sin
tocar coursekit: dos ficheros en `components/skins/`, con el nombre de la piel (minúsculas, números y `-`, distinto de las
de serie).

```yaml
# components/skins/ticket-desk.yaml
screen: [queue, ticket]               # las claves que admite su `screen`
targets: [requester, priority, "ticket:"]   # las partes a las que puede apuntar una zona ("parte:" cuenta desde 1)
chat: false                           # true: los mensajes de las escenas se acumulan, como en las pieles de chat
```

```js
// components/skins/ticket-desk.js: se registra antes de que arranque el reproductor
window.coursekitSkins = window.coursekitSkins || {};
window.coursekitSkins["ticket-desk"] = {
  chat: false,
  draw(screen, ui, messages, h) {           // h: el, icon, numberLinks, avatar, chatLines (las ayudas de las pieles de serie)
    const app = h.el("div", { class: "ck-td" });
    app.appendChild(h.el("p", { "data-target": "requester" }, screen.ticket.requester));
    return app;
  },
};
```

`coursekit verify` comprueba el `screen` y los `target` de las simulaciones con el YAML, e informa de un fichero mal
declarado o sin su `.js`; las skills le dicen al redactor qué pieles tiene el proyecto. El `.js` entra en el reproductor
del backend html y en el paquete EMBED de cada simulación en creator; sus estilos, en `components/*.css`.

### Bloques adaptativos

El contenido puede cambiar según lo que el alumno decidió en una simulación anterior:

```markdown
:::if call.risk >= 3
Le diste tu contraseña al «técnico». Veamos qué palancas usó.
:::elif call.kind == "mixed"
No se la diste, pero dudaste. Veamos qué te hizo dudar.
:::else
No caíste, pero mucha gente sí. Veamos por qué.
:::
```

El alumno ve la primera rama cuya condición se cumple (`:::if` y después cada `:::elif`, hasta 10); si ninguna se cumple,
o las simulaciones que lee aún no han llegado a un final, la rama `:::else`, que es obligatoria: es la versión para todos
los demás y la que muestra creator mientras no pueda adaptar contenido. Una condición lee, de cada simulación anterior de
la misma unidad, sus variables (`id.variable`) y su resultado: `id.grade` (0–100), `id.score`, `id.maxScore`, `id.ending`
(el id de su escena final) e `id.kind` (`"good"`, `"mixed"` o `"bad"`). Los textos van entre comillas dobles (dentro,
`\"` y `\\`) y solo se comparan con `==` y `!=`. No hay conversiones entre tipos: `+`, `-`, `<`, `<=`, `>`, `>=` toman
números; `==` y `!=`, dos valores del mismo tipo; `!`, `&&` y `||`, booleanos; y una condición da verdadero o falso
(`call.risk` sola no lo es; `call.risk > 0`, sí). Las comparaciones no se encadenan (`1 < call.risk < 3` es un error), y
`==` y `!=` agrupan después que `<` y el resto. Esos cinco nombres están reservados: ninguna variable del `state` de una simulación puede
llamarse así. Cada unidad es su propio paquete, con su propio estado guardado, así que un bloque no puede leer lo que se
decidió en otra unidad. Las ramas pueden contener cualquier contenido y directivas; cuentan las palabras de la rama
`:::else`.

`verify` comprueba los tipos de cada condición con los valores iniciales del `state` y mantiene los bloques dentro de los límites de creator: como mucho 10 ramas con condición, 500 caracteres por
condición y 8 simulaciones distintas por bloque; ningún bloque dentro de otro; una condición no puede leer una simulación
que esté dentro del bloque, y una simulación dentro de una rama no puede ser evaluable; nunca en una prueba ni en su banco
de preguntas.

En una unidad con prueba, la nota es la de la prueba: una simulación evaluable (`scored: true`) puesta en `content.md` no
cuenta para ella, y `verify` avisa. Las simulaciones evaluables van en `assessment.md`; en el contenido sirven para
practicar.

## `coursekit sync` y `coursekit outline`

### `coursekit sync CODE [--check]`

Lee `design/matrix.json` y reescribe las `units` de `course.yaml`: título, horas, objetivos (renombrados `U1.1`, `U1.2`… por orden de aparición), apartados (`kind`, `title`, `hours`, `min_words`, objetivos, subapartados) y actividades. Después, por cada unidad que no tenga `content.md`, escribe el esqueleto de `content.md` y de `assessment.md` en el idioma del contenido.

- El contenido existente nunca se sobrescribe. `content.md` se regenera solo mientras siga siendo el esqueleto intacto de un diseño anterior, y `assessment.md` se escribe solo cuando falta o sigue siendo la plantilla en blanco. Si los encabezados de `content.md` difieren del diseño, `sync` avisa y los actualizas a mano.
- Los campos de progreso (`content_id`, `status`, `written_with`, `reviewed_with`, `reviewed_parts`, `review`, `links`) se conservan, emparejados por el identificador de la unidad en la plataforma.
- `--check` solo informa de lo que se sincronizaría y no escribe nada.
- Avisa cuando un apartado no tiene horas, cuando las horas de la unidad no coinciden con las de sus apartados, cuando las unidades no suman las horas del curso, o cuando el primer o el último apartado no es una introducción o un resumen estando activados `intro_section` o `summary_section` (el título debe cumplir `introducci[oó]n` y `resumen|s[ií]ntesis|conclusi[oó]n`; en inglés `introduction` y `summary|wrap-up|conclusion`).
- Palabras mínimas de un apartado: `ceil(horas × 10)` páginas × 500 palabras (1 hora = 5.000 palabras; 0,2 h = 1.000; 0,6 h = 3.000).

`coursekit approve design` ejecuta `sync` por sí mismo cuando firmas. Si editas `matrix.json` después de la firma, `verify` se niega a ejecutarse hasta que el diseño se apruebe de nuevo.

### `coursekit outline CODE [--section U.S]`

Un mapa compacto para agentes y personas: cada unidad con su estado y sus objetivos, y cada apartado con sus objetivos, sus palabras mínimas y cuánto está escrito. `--section 1.2` imprime solo el texto del apartado 2 de la unidad 1 (sin comentarios), para comprobar qué dice una unidad anterior sin leerla entera. Un valor erróneo (`x`) termina con código 2; un apartado sin escribir imprime `apartado 1.2: sin escribir`.

```text
U1 Contraseñas que protegen · 1 h · pending
  U1.1 (aplicar): Crear contraseñas robustas
  1.2 Qué hace fuerte a una contraseña [U1.1, U1.2] · mín. 3.000 · 3.200 palabras escritas
```

## `coursekit verify`

```bash
coursekit verify PWD              # todas las unidades
coursekit verify PWD --unit 1     # una unidad
coursekit verify PWD --no-update  # no mueve el estado de la unidad ni del curso
```

El código de salida es 1 si alguna unidad tiene errores; los avisos nunca hacen fallar. Antes, el diseño debe estar aprobado y sin cambios; si no, el comando se detiene con `PWD: el diseño instruccional aún no está aprobado (coursekit approve design PWD)` o `design/matrix.json cambió después de la aprobación: hay que aprobar el diseño de nuevo`.

### Reglas y cifras reales

Las cifras son los valores por defecto del paquete (`src/coursekit/defaults/rules.yaml`). Un proyecto las cambia en `config/rules.yaml` o en `project.yaml › rules`, y un curso en `course.yaml › rules` (consulta [04-configuration.md](04-configuration.md)).

| Comprobación | Regla | Por defecto | Gravedad |
|---|---|---|---|
| Apartados | Los números de apartado de `content.md` coinciden con los del diseño | — | error |
| Título del apartado | Mismo título que el diseño | — | aviso |
| Palabras mínimas | `ceil(horas × pages_per_hour)` páginas de `words_per_page` palabras por apartado | 10 páginas/hora, 500 palabras/página (5.000 palabras por hora) | error |
| Margen de palabras | Margen recomendado sobre el mínimo (`word_margin`) | 5 % | aviso |
| Etiqueta de objetivo | Cada apartado `content` tiene al menos una etiqueta; cada objetivo de la unidad está etiquetado en algún sitio | — | error |
| Mínimo de interactivas | Directivas interactivas distintas por apartado `content`: `max(min_interactive_per_content_section, ceil(horas × interactive_per_hour))` | 4 por hora, al menos 1 (0,6 h exige 3) | error |
| Recursos multimedia | Al menos `ceil(horas de la unidad × placeholders_per_hour)` en la unidad | 2,5 por hora (1 h exige 3) | error |
| Tipos de recurso | Al menos `min(min_placeholder_types, recursos exigidos)` tipos distintos | 4 (1 h exige 3) | error |
| Forma del recurso | Tipo conocido (una palabra del idioma del curso) y los cuatro campos presentes | 11 tipos | error |
| Apoyo visual | La introducción y el resumen llevan un recurso visual; un apartado de contenido lleva uno o un `<!-- SIN IMAGEN: motivo -->` | `visual_sections: [intro, summary]`, `visual_decision: true` | error |
| Cantidad y mezcla de visuales | Un apartado de contenido lleva un visual por cada `visual_per_words` palabras; una unidad lleva `photos_per_unit` fotografías o capturas, y no más de `visual_mix_max` de sus visuales son infografías o esquemas | `visual_per_words: 1500`, `photos_per_unit: 1`, `visual_mix_max: 0.6` | aviso |
| Fotografías a lo largo del texto | Una unidad lleva más o menos una fotografía o captura por cada `photo_per_words` palabras de sus apartados de contenido; y cuando tiene tres o más, no todas abren su apartado | `photo_per_words: 1000` | aviso |
| Textos alternativos | Cada recurso de la unidad ya hecho tiene un texto alternativo de `media › checks › alt_max_chars` caracteres como mucho | 150 | aviso |
| Directivas | Nombre conocido, cerrada y sin anidar | — | error |
| Objetivo de la pregunta | Toda directiva de pregunta lleva la clave de objetivo (`objetivo:` / `objective:`) | — | aviso |
| Errores típicos | Cada error de `design/misconceptions.yaml` de los objetivos de la unidad está en un distractor (`‹id›`) o una decisión (`error:`); cada id existe; ninguna opción correcta lleva uno | — | error (un distractor o una decisión que resta puntos sin él: aviso) |
| Banco de preguntas | `questions_per_objective` × número de objetivos distintos evaluados por una actividad cuyo instrumento es `cuestionario` (el valor del campo de instrumento del diseño, sea cual sea el idioma del curso) | 5 por objetivo | aviso |
| Tipo de actividad | Cada actividad de aprendizaje del diseño se escribe, en su sección (o en el apartado de actividades), con una directiva de su tipo (`directives › activity_types`) | ver [`directives`](04-configuration.md#directives-directivas-y-bricks-de-creator) | aviso |
| Situaciones nuevas en el test | Ninguna pregunta del banco comparte `bank_practice_overlap` o más de sus palabras con una pregunta de práctica de `content.md` | 0,5 | aviso |
| Consecuencia de un error | En una simulación, una decisión con `error` no lleva directa a un final `good` ni va donde una decisión correcta de su escena sin puntos, cambios de estado ni retroalimentación | — | aviso |
| Reflexión | El apartado de resumen (o el último, si no lo hay) tiene al menos `reflections_per_unit` `:::reflection` | 1 | aviso |
| Tarjetas largas | Una tarjeta de `:::flashcard-gallery` o `:::flashcards` cuyo reverso pasa de `content.card_max_words`: no cabe, y un glosario con definiciones largas va como `:::accordion` | 35 palabras | aviso |
| Listas | En `content.md`, fuera de las directivas, una lista numerada de dos o más elementos: es un proceso, que se maqueta como `:::carousel` (una diapositiva por paso). Y una lista de viñetas de dos o más elementos en la que cada uno tiene un título y una descripción (`**Título.** texto`, o un título corto acabado en punto o dos puntos y una descripción más larga): se maqueta como `:::tabs` con dos elementos y como `:::accordion` con más | — | aviso |
| Tramos de prosa | Por apartado, cada tramo de prosa de más de `content.chunk_max_words` palabras sin un encabezado, una directiva, un medio, un destacado, una lista ni una tabla; no en un curso importado | 250 palabras | aviso |
| Párrafos largos | Por apartado, cada párrafo de prosa de más de `content.paragraph_max_words` palabras; no en un curso importado | 70 palabras | aviso |
| Legibilidad | Por apartado, la proporción de frases de más de `readability.long_sentence_words` palabras y el índice de legibilidad del idioma (Szigriszt-Pazos en español, Flesch en inglés), según el público `readability.audience`; un apartado con menos de `readability.min_sentences` frases de prosa no se mide | público general: 30 palabras, como mucho un 20 % largas, índice 55 | aviso |
| Lenguaje inclusivo | `rules › inclusive_language`: con `neutral`, las palabras de `lang/<código>.yaml › inclusive` que nombran a las personas en masculino genérico (un aviso por palabra, con sus líneas y la alternativa neutra) y las formas con barra o arroba; con `split`, las barras. Quedan fuera el código, los comentarios y las direcciones | `neutral` | aviso |
| Lenguaje capacitista | `rules › ableist_language: warn`: las expresiones de `lang/<código>.yaml › ableist` que usan una discapacidad o una parte del cuerpo como metáfora o nombran mal a las personas con discapacidad, cada una con sus líneas y una alternativa | `warn` | aviso |
| Preguntas de un banco | Con `delivery › assessment › format` `aiken`, `gift`, `moodle-xml` o `qti`, cada directiva de pregunta de `assessment.md` es de un tipo que el formato admite (aiken: `single-choice`; gift y moodle-xml: además `multi-select`, `true-false`, `match`, `sorting-groups`, `short-answer`, `fill-in-the-blank`; moodle-xml y qti: también `sorting`), y en gift un `fill-in-the-blank` tiene un solo hueco. Mira [Dónde van las evaluaciones](08-assembly.md#dónde-van-las-evaluaciones) | `platform`: no se comprueba | error |
| Retroalimentación posicional | En las directivas de `directives › shuffled_options`, una línea de retroalimentación que nombra una opción por su posición o su letra («la respuesta correcta es la tercera», «las dos primeras», «la opción b», «todas las anteriores»): la plataforma puede barajar las opciones y señalaría otra. Un ordinal solo cuenta junto a una palabra como respuesta, correcta u opción, así que «la primera vez» pasa | `single-choice`, `multi-select`, `true-false`, `match`, `sorting`, `sorting-groups`, `order-words` | error |
| Crucetas | Cada punto de un `labelled-graphic` tiene `posición` (aviso), su ficha está en el mismo apartado (aviso), y las crucetas dibujadas en una imagen producida son las que dice el contenido (`coursekit media anchors`) | — | error (un punto sin posición: aviso) |
| Símbolos | Ningún emoji ni pictograma fuera de `allowed_symbols` | `★ ✔ ✘ · — ‹ ›` | error |
| Montaje | El Markdown se convierte en bricks (mismo análisis que `assemble plan`). Con el backend html informa además de una directiva que no sabe dibujar | — | error |
| Ficheros | Existen `content.md` y `assessment.md` | — | error |

Notas: el mínimo de interactivas cuenta nombres de directiva **distintos**, así que repetir `tabs` tres veces cuenta una; `note`, `highlight`, `quote` y las directivas de pregunta no cuentan. Solo los apartados `content` necesitan etiquetas y directivas interactivas; los apartados `intro`, `summary` y `activities` solo necesitan sus palabras. Las preguntas se cuentan en `content.md` (formativas) y en `assessment.md` (banco); solo el banco se compara con el número esperado, y solo como total: `verify` no comprueba cómo se reparten las preguntas entre los objetivos ni el valor de su `objetivo:`.

La comprobación de símbolos lee `content.md` y `assessment.md` enteros, con comentarios y bloques de código incluidos. Rechaza los emojis y los bloques de símbolos U+2300–23FF, U+2600–27BF y U+2B00–2BFF, así que una marca de verificación como U+2713 o un signo de advertencia como U+26A0 falla: usa `✔` o `✘`. Las flechas no se ven afectadas.

### Cómo leer los mensajes

```text
[FALLO] PWD · U1 — Contraseñas que protegen
  palabras 0/5.000 · recursos multimedia 0 (0 tipos) · preguntas formativas 0 · preguntas del banco 0
  ERROR   content.md › Apartado 1: 0 palabras < mínimo 1.000
  ERROR   content.md › Apartado 2: 0 palabras < mínimo 3.000
  ERROR   content.md › Apartado 2: falta la etiqueta de objetivo *[Objetivo UN.M — …]*
  ERROR   content.md › Apartado 2: 0 directivas interactivas distintas < 3
  ERROR   content.md › Apartado 3: 0 palabras < mínimo 1.000
  ERROR   content.md: el objetivo U1.1 no está etiquetado en ningún apartado de contenido
  ERROR   content.md: el objetivo U1.2 no está etiquetado en ningún apartado de contenido
  ERROR   content.md: 0 recursos multimedia < 3
  ERROR   content.md: 0 tipos de recurso multimedia < 3
  AVISO   assessment.md: 0 preguntas en el banco, se esperaban 5 (5 por objetivo evaluado con cuestionario)
```

Esta es la salida para el esqueleto intacto del ejemplo completo de más abajo.

La cabecera dice `[OK]` o `[FALLO]`. La segunda línea da las palabras (escritas/mínimo), los recursos multimedia (y sus tipos distintos), las preguntas formativas y las del banco. Después va una línea por hallazgo: `ERROR` hace fallar la unidad, `AVISO` no. Un hallazgo sobre un apartado lleva la etiqueta `content.md › Apartado N`; los de sintaxis llevan `fichero:línea`.

| Mensaje | Qué hacer |
|---|---|
| `Apartado N: X palabras < mínimo Y` | Escribe más; los recursos multimedia, las etiquetas, los comentarios y las líneas `:::` no cuentan |
| `Apartado N: X palabras, por debajo del margen recomendado del 5 %` | Apunta algo por encima del mínimo (aviso) |
| `Apartado N: falta la etiqueta de objetivo *[Objetivo UN.M — …]*` | Añade la línea de etiqueta al final del apartado |
| `el objetivo U1.1 no está etiquetado en ningún apartado de contenido` | Cubre ese objetivo en un apartado `content` y etiquétalo |
| `Apartado N: X directivas interactivas distintas < Y` | Añade directivas de otros tipos |
| `X recursos multimedia < Y` · `X tipos de recurso multimedia < Y` | Añade recursos o varía su tipo |
| `tipo de recurso multimedia desconocido o no permitido 'Image' (usa: Imagen, Vídeo, …)` | Usa una de las palabras que indica el mensaje, que son las del idioma del curso (en un curso en español `Imagen`, no `Image`) |
| `al recurso multimedia le faltan campos: …` | Añade las líneas `> **Campo:** …` que faltan |
| `directiva desconocida ':::nombre'` (`usa: …`) | Usa una directiva del registro; la pista nombra el equivalente |
| `directiva anidada dentro de ':::tabs'` · `la directiva ':::tabs' no está cerrada` | Una directiva cada vez; ciérrala con `:::` |
| `pregunta sin 'objetivo:'` | Añade `objetivo: U1.1` como primera línea de la pregunta |
| `ensamblado: U1-S2: la clave 'question:' es del idioma «en»; en este curso se usan: …` | Una clave del otro idioma: escribe la del idioma del curso (`pregunta:`) |
| `emoji o pictograma no permitido (U+…)` | Quítalo, o usa uno de los símbolos permitidos |
| `los apartados [1, 2] no coinciden con el diseño [1, 2, 3]` | Recupera el encabezado `## Apartado N` que falta o sobra |
| `el título 'X' difiere del diseño 'Y'` | Aviso: alinea el encabezado con el diseño |
| `ensamblado: …` | El Markdown no se convierte (por ejemplo `:::single-choice necesita exactamente una opción correcta`); corrígelo en el `.md` |
| `falta …/content.md` · `falta assessment.md` | Ejecuta `coursekit sync` o crea el fichero |

### Qué hace `verify` con el estado de la unidad

Si no pasas `--no-update`, `verify` también mueve la unidad. Una unidad sin errores pasa a `verified`; la excepción es un proyecto con `review.ai: skip` (consulta [04-configuration.md](04-configuration.md)), donde pasa directamente a `reviewed` (`review.kind: skipped`) y tu firma es la revisión. Una unidad con errores vuelve a `writing` si estaba en `verified` o más allá, o si estaba en `pending` y ya tiene palabras; una unidad `pending` sin palabras sigue en `pending`. Imprime una línea como `estado: unidad pending -> verified · curso design_approved -> ai_review`. Los estados se explican en [02-workflow.md](02-workflow.md).

### Qué cambió desde la revisión con IA

Cuando la revisión con IA es obligatoria, `coursekit reviewed` guarda una huella de cada parte de la unidad en `course.yaml › units[N].reviewed_parts`: cada apartado de `content.md` (`section 2`) y cada actividad de `assessment.md` (`activity 1.1`), desde su encabezado `##` hasta el siguiente, comentarios incluidos. El texto anterior al primer encabezado `##` (la cabecera de la unidad, el título de `assessment.md`) no pertenece a ninguna parte. Una parte cuenta como cambiada cuando su texto difiere de cualquier modo, aunque sea un espacio o un comentario `VERIFICAR`, o cuando se añade o se elimina.

| Tras una edición, `verify` encuentra | La unidad pasa a |
|---|---|
| Errores | `writing` |
| Unidad `reviewed`, sin errores, una parte cambiada | `verified`, con `cambió tras la revisión con IA: section 2 (coursekit review: revisión parcial)`; el siguiente `coursekit review` cubre solo esas partes |
| Unidad `approved`, sin errores, una parte cambiada | `verified`; la aprobación anterior queda en el historial y firmas de nuevo |
| Unidad `approved`, sin errores, un fichero cambiado pero ninguna parte (por ejemplo la cabecera de la unidad) | `reviewed` |
| Cualquier unidad que pasa con `review.ai: skip` | `reviewed` |

## Ejemplo completo

Un curso de una hora sobre contraseñas seguras (código `PWD`, cliente ACME) cuyo diseño se ha exportado a `courses/PWD/design/matrix.json` y está firmado.

```bash
coursekit new "Contraseñas seguras" 1 --code PWD
# el agente de diseño guarda design/matrix.json; una persona lo firma:
coursekit sync PWD
```

```text
1 unidad, 3 apartados, 5.000 palabras mínimas · sincronizado en course.yaml
  escrito: content/unit-01/content.md
```

El agente redactor rellena `content/unit-01/content.md`. El apartado 2 (0,6 h) necesita al menos 3.000 palabras, 3 directivas interactivas distintas y las dos etiquetas de objetivo; la unidad necesita 3 recursos multimedia de 3 tipos distintos y un banco de 5 preguntas por cada objetivo evaluado por el test de la unidad (5 aquí, porque el test del diseño evalúa un objetivo; 10 si evaluara los dos). El fragmento siguiente muestra solo una parte de lo que cuenta `verify`:

```markdown
## Apartado 2 — Qué hace fuerte a una contraseña *(mín. 3.000 palabras)*

La longitud importa más que la complejidad. Una frase de paso larga es más fácil de recordar y mucho más difícil de adivinar…

:::tabs
#### Longitud
Cada carácter adicional multiplica el trabajo de un ataque por adivinación.
#### Unicidad
No reutilices nunca una contraseña.
:::

> **[RECURSO MULTIMEDIA — Infografía]**
> **Título:** Anatomía de una contraseña robusta
> **Descripción:** Diagrama de longitud, variedad y unicidad.
> **Cómo se elabora:** SVG con los tokens del tema.
> **Especificaciones:** 1280 px de ancho, texto alternativo.

*[Objetivo U1.1 — Crear]*
*[Objetivo U1.2 — Identificar]*
```

```bash
coursekit verify PWD --unit 1
```

```text
[OK] PWD · U1 — Contraseñas que protegen
  palabras 5.947/5.000 · recursos multimedia 3 (3 tipos) · preguntas formativas 1 · preguntas del banco 5
```

La unidad queda en `verified`. Después vienen la revisión con IA y la firma (consulta [02-workflow.md](02-workflow.md)) y, luego, la multimedia ([07-media.md](07-media.md)).

Siguiente: [07-media.md](07-media.md)
