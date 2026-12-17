# Organización del equipo

Cómo organizamos el trabajo entre los dos: quién planeó hacer qué, las
herramientas que usamos, cómo tomamos las decisiones, cómo gestionamos las
issues y los bugs, y los problemas que encontramos por el camino.

## Miembros

| Nombre | Login | Foco previsto |
|---|---|---|
| José | jose-car | Herramientas, configuración, adaptador del laberinto y `Board`, reglas del juego, IA de los fantasmas, sprites |
| Abel | amolina | Backend de pygame, bucle del juego y escenas, entrada de teclado, HUD, menús, highscores, empaquetado |

El reparto sigue las capas de la arquitectura: José empezó por abajo
(configuración, laberinto, reglas) y Abel por arriba (ventana, pantallas,
empaquetado). La lista de tareas de cada milestone, con el responsable
previsto de cada issue, está en [roadmap.md](roadmap.md#tareas-por-milestone).

El reparto fue un **punto de partida, no una propiedad**. Quien estuviera
libre cogía la siguiente issue de **Ready**, se la asignaba y la movía a
**In progress**. Así nadie esperaba al otro, y nunca trabajaban dos personas
en la misma issue a la vez.

Dos cosas lo hicieron posible:

- **Primero los contratos.** En M0 escribimos las interfaces entre las capas
  (`Renderer`, `MazeProvider`, la sesión de juego y sus eventos) como
  protocolos de Python (D-012). Después de eso, cada capa se podía construir
  y probar por separado, con dobles de prueba en lugar de las demás.
- **Cada cambio se explica.** La defensa incluye un recode, así que cada
  pull request dice qué cambia y por qué, y los dos podemos seguirlo.

## Herramientas

| Herramienta | Para qué la usamos |
|---|---|
| GitHub Issues | Una issue por tarea, escrita a partir de una plantilla (feature, bug o tarea) con criterios de aceptación |
| Labels | `type:` (feature, bug, task), `area:` (config, maze, game, ai, ui, highscore, packaging, docs), `priority:` y `owner:` |
| Milestones | Seis etapas del proyecto, de M0 a M5 ([roadmap.md](roadmap.md)) |
| GitHub Projects | Tablero Kanban: Backlog → Ready → In progress → In review → Done |
| GitHub Actions | Lint (`flake8`, `mypy`) y tests (`pytest`) en cada pull request |
| Git hooks | `commit-msg` comprueba el formato del commit; `pre-push` bloquea los push a `main` |
| Makefile y uv | Los mismos comandos para los dos: `make install`, `run`, `lint`, `test`, `build` |
| Claude Code | Reglas compartidas en `CLAUDE.md` y comandos para el flujo de trabajo (ver el README, *Recursos*) |

## Flujo de trabajo

Una issue → una rama → una pull request.

1. Coger una issue de **Ready** y crear su rama:
   `<tipo>/<issue>-<descripcion-corta>`, por ejemplo
   `feat/12-config-loader`.
2. Hacer commits con Conventional Commits y la capa como scope:
   `feat(maze): add board validation`.
3. Abrir una pull request con la plantilla. Cierra su issue
   (`Closes #12`) y explica qué cambia y por qué.
4. El CI tiene que estar en verde antes de mergear.
5. Mergear con **Squash and merge**: cada issue se convierte en un commit en
   `main`.

`main` solo cambia a través de pull requests. El repositorio es privado en
GitHub Free, que no permite forzar la protección de ramas, así que un hook
`pre-push` bloquea los push directos (D-005).

## Cómo se tomaban las decisiones

- Las **decisiones pequeñas** (un nombre, la forma de una función) se tomaban
  en la conversación de la pull request.
- Las **decisiones de diseño o de proceso** se escribían en
  [decisions.md](decisions.md): el contexto, las opciones que valoramos, la
  que elegimos y por qué. Una entrada empieza como *Propuesta* y pasa a
  *Aceptada* cuando los dos estamos de acuerdo. Cuando una decisión posterior
  reemplaza a una anterior, la antigua se queda y dice cuál la reemplaza.
- Lo que nos necesitaba a los dos se hablaba en una llamada, y después se
  dejaba por escrito en la issue, en la pull request o en `decisions.md`.

## Cómo se gestionaban las issues y los bugs

- El **trabajo nuevo** que aparecía durante una tarea se convertía en una
  issue nueva en **Backlog**, en vez de agrandar la pull request en curso.
  Ejemplos: la curva de dificultad (#58) y las celdas del laberinto más
  grandes (#74).
- Un **bug** se convertía en una issue con la label `type:bug`, una
  descripción del problema y sus criterios de aceptación. Se arreglaba en su
  propia rama `fix/`, con tests del comportamiento corregido. Ejemplo: #64,
  todas las partidas mostraban los mismos laberintos.

## Calidad

- Tests automáticos para todas las capas con `pytest`: reglas, configuración,
  laberinto, highscores, y las pantallas con un renderer falso.
- `flake8` y `mypy` limpios, comprobados por el CI en cada pull request.
- Antes de mergear un cambio en las pantallas, ejecutábamos el juego y lo
  comprobábamos.
- El paquete se genera con `make build` y se ejecuta desde su zip. La prueba
  temprana (#8) también se ejecutó en un entorno limpio, sin Python.

## Bloqueos y conflictos

| Fecha | Qué pasó | Cómo se resolvió |
|---|---|---|
| 2026-11-11 | GitHub Free no permite proteger `main` en un repositorio privado | Un hook `pre-push` que bloquea los push directos, y pull requests para todo (D-005) |
| 2026-11-12 | MLX era la primera opción, pero hacía arriesgado el empaquetado para itch.io | pygame, limitado a funciones que tienen equivalente en MLX, detrás del puerto `Renderer` para que MLX pueda volver con un solo archivo nuevo (D-009) |
| 2026-11-17 | El generador de laberintos asignado falla con tamaños diminutos, no dibuja el patrón "42" por debajo de 14x10, resiembra el `random` global e imprime en la terminal | Un adaptador que comprueba cada laberinto y reintenta con la siguiente semilla, tamaños mínimos de laberinto en la config, nuestros propios objetos `random.Random`, y la salida del generador enviada al log (D-004, D-018) |
| 2026-12-04 | Todas las partidas mostraban los mismos laberintos a partir del primer nivel | Semillas aleatorias a partir del nivel 1, cada una escrita en el log para poder repetir un laberinto (#64, D-036) |
| 2026-12-10 | MLX no puede medir el ancho de un texto, así que no se podía centrar con exactitud | Un ancho aproximado por carácter, medido sobre la fuente que usamos (D-039) |
| 2026-12-10 | Las celdas del laberinto se agrandaron (#74) mientras el pulido visual de los menús (#70) estaba abierto: las dos ramas tenían conflictos | Se mergeó `main` en la rama del pulido, se resolvieron los conflictos entre los dos y se redimensionaron sus imágenes al nuevo tamaño de celda antes del merge |
| 2026-12-10 | Tras el cambio de tamaño, el juego se paraba en el menú porque faltaba una imagen | El juego mostró un error claro en vez de un traceback. Se restauró la imagen; los tests de sprites comprueban que existen todas las imágenes que usa el juego |
