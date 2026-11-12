# CLAUDE.md — Reglas de trabajo con el agente

Proyecto **Pac-Man** de 42 (Python 3.10+, pygame). Equipo de 2 personas, las dos
trabajando con Claude Code: **José** (GitHub `jose-car95`) y **Abel**
(GitHub `AbelM98`). El dueño sugerido de cada issue va en la label
`owner:jose` / `owner:abel`. Este archivo es compartido: cualquier cambio de
reglas se hace por PR y lo aprueban los dos.

## Idioma

- Con los desarrolladores: **español**.
- Código, docstrings, comentarios, commits, PRs, issues y README: **inglés**.

## Restricciones del subject (no negociables)

- Librería gráfica: **pygame**, pero solo con funciones que tengan
  **equivalente en MLX**. La lista exacta de lo permitido y lo prohibido está
  en el README (*Graphics Library and MLX Equivalence*): nada de audio,
  `pygame.draw`, `pygame.transform`, `pygame.time`, fuentes TTF... Si se
  necesita algo que no está en la tabla, se discute antes de usarlo.
- **No escribimos generador de laberintos.** Usamos `vendor/mazegenerator-*`
  tal cual, sin modificarlo. Se adapta nuestro código a su interfaz.
- **Nunca un traceback.** Errores de config, archivos, generador o
  highscores se manejan con mensajes claros. Config inválida: valor por
  defecto + log + continuar. Claves desconocidas: se ignoran.
- Lanzamiento: `python3 pac-man.py config.json` (exactamente 1 argumento).
- Type hints en todo, `flake8` y `mypy` limpios (`make lint`).
- Docstrings PEP 257 en **estilo Google** en todas las funciones y clases.
- Context managers para archivos y recursos.

## Arquitectura

Arquitectura en capas con puertos y adaptadores solo en los bordes.

```
pac-man.py            entrypoint: argv, try/except global, exit codes
pacman/
  ui/                 render, input, HUD, escenas (máquina de estados)
    backend/          puerto Renderer + adaptador pygame (MLX opcional)
    scenes/           menu, playing, pause, game over, victory, name entry
  game/               reglas: entidades, movimiento, scoring, niveles, cheats
    ai/               estrategias de los fantasmas
  maze/               adaptador del generador externo + modelo Board
  config/             carga JSON con comentarios, validación, defaults
  highscore/          top 10 persistente
  shared/             tipos comunes (Position, Direction) y PacmanError
tests/                pytest
assets/               sprites y fuentes propios o con licencia libre
docs/project-management/
```

**Regla de dependencias:** `ui → game → maze, config, highscore → shared`.
Todas las capas pueden importar `shared/`; `shared/` no importa nada del
resto del proyecto (D-011).
- `game/` nunca importa nada de `ui/`. Debe poder testearse sin ventana.
- Solo `pacman/ui/backend/` importa `pygame` (o `mlx`).
- Solo `pacman/maze/` importa `mazegenerator`.
- Nunca usar el módulo global `random`: el generador lo resiembra. Usar
  siempre instancias propias de `random.Random`.

Antes de tocar el generador, leer `docs/maze-generator-notes.md`.
Para cambiar de librería gráfica solo se escribe otro adaptador en
`pacman/ui/backend/` con los mismos métodos de `Renderer` (ver D-009).
Las decisiones de diseño se registran en
`docs/project-management/decisions.md`.

## Estándares de código

- Claude **escribe los docstrings** de toda función o clase que cree o
  modifique (estilo Google: resumen, `Args:`, `Returns:`, `Raises:`).
- Funciones auxiliares con nombre en lugar de lambdas.
- Excepciones propias por capa (`ConfigError`, `MazeProviderError`...)
  en lugar de excepciones genéricas.
- Tests de pytest para toda lógica nueva de `game/`, `maze/`, `config/` y
  `highscore/`.
- Cambios pequeños y fáciles de revisar.

## Documentación

- Todo en Markdown estándar que se vea bien en GitHub **y** se pueda abrir
  en Obsidian sin configurar nada (D-010).
- Enlaces normales `[texto](ruta/archivo.md)`. Nunca `[[wikilinks]]` ni
  sintaxis propia de Obsidian (callouts `> [!note]`, `==resaltado==`).
- Diagramas con bloques ```` ```mermaid ````, que GitHub y Obsidian dibujan.
- Imágenes en `docs/` con enlace relativo `![texto](img/archivo.png)`.

## Comandos

| Comando | Qué hace |
|---|---|
| `make install` | Crea `.venv` con uv, instala dependencias y activa los git hooks |
| `make run` | Ejecuta el juego con `config.json` (`make run CONFIG=otro.json`) |
| `make debug` | Ejecuta con `pdb` |
| `make lint` | `flake8 .` + `mypy .` con los flags del subject |
| `make lint-strict` | `flake8 .` + `mypy . --strict` |
| `make test` | `pytest` |
| `make clean` / `make fclean` | Limpia cachés / también `.venv` |

## Flujo de trabajo (lo automatiza Claude)

Una issue → una rama → una PR. Comandos disponibles en `.claude/commands/`:

| Comando | Qué hace |
|---|---|
| `/start-issue <n>` | Actualiza `main`, crea la rama de la issue y se la asigna al dev |
| `/commit` | `make lint` + `make test`, y commit con Conventional Commits |
| `/pr` | Push de la rama y abre la PR con la plantilla |
| `/sync` | Rebase de la rama sobre `main` actualizado |
| `/after-merge` | Vuelve a `main`, actualiza y borra la rama local |
| `/review <n>` | Revisa la PR del compañero contra el checklist |

### Convenciones

- **Ramas:** `<tipo>/<issue>-<descripcion-corta>`, p. ej.
  `feat/12-config-loader`, `fix/31-ghost-wall-clip`.
- **Tipos:** `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `ci`.
- **Commits:** Conventional Commits con scope por capa:
  `feat(maze): add board validation`. Imperativo, inglés, ≤ 72 caracteres
  en la primera línea.
- **PR:** el título sigue el mismo formato (será el commit en `main` al hacer
  squash). El cuerpo usa la plantilla e incluye `Closes #<n>`.
- **Merge:** solo *squash merge*, solo con CI en verde y, cuando estemos los
  dos, con la aprobación del otro.

### Lo que Claude NUNCA hace

- Push a `main` ni commits directos en `main`.
- `git push --force` (si hace falta tras un rebase en la rama propia, usar
  `--force-with-lease` y avisar antes).
- Mergear o aprobar PRs: eso lo decide siempre una persona.
- Saltarse los hooks con `--no-verify`.
- Commitear `.venv/`, cachés, builds, `highscores.json` o secretos.
- Modificar `vendor/`.

### Sin atribución a la IA

No añadir ninguna atribución a la IA en commits, PRs, issues ni
documentación: nada de `Co-Authored-By: Claude`, "Generated with Claude
Code" ni enlaces de sesión. La configuración ya lo desactiva
(`.claude/settings.json`) y el hook `commit-msg` lo rechaza. El uso de la IA
se documentará solo en la sección *Resources* del README, al final del
proyecto.

## Cómo trabaja Claude con nosotros

- El subject exige que entendamos todo el código (habrá recode en la
  defensa). Claude explica **qué** cambia y **por qué** en cada paso, y
  propone en vez de escribir módulos enteros de golpe.
- Si una tarea toca varias capas o una decisión de diseño, Claude propone
  primero el enfoque y espera confirmación.
- Si una decisión es relevante, Claude propone añadirla a `decisions.md`.
