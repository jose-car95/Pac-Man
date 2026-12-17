# Decisiones

ADRs ligeros (Architecture Decision Records): una entrada por decisión, con
su contexto, las opciones valoradas y por qué elegimos una.
Estado: **Propuesta** (esperando a los dos) o **Aceptada**.

---

## D-001 — Librería gráfica: MLX

- **Estado:** Reemplazada por D-009 (2026-11-12)
- **Contexto:** El subject permite MLX "o similar", donde cada función usada
  debe tener un equivalente en MLX.
- **Opciones:** MLX (binding oficial de 42 para Python) / pygame limitado a
  funciones con equivalente en MLX.
- **Decisión:** MLX. No deja dudas sobre el cumplimiento en la evaluación y ya
  la usamos en A-Maze-ing. Todo el dibujo pasa por un puerto `Renderer`, así
  que cambiar de librería solo significa escribir un adaptador nuevo en
  `pacman/ui/backend/`.
- **Consecuencias:** Build solo para Linux; el riesgo de empaquetado (R-01 en
  [roadmap.md](roadmap.md#riesgos)) se trata con una prueba temprana.

## D-002 — Arquitectura: capas con puertos y adaptadores en los bordes

- **Estado:** Aceptada (2026-11-11)
- **Contexto:** Juego pequeño, dos desarrolladores, la lógica debe poder
  probarse sin ventana, y dos dependencias externas que no controlamos.
- **Opciones:** Capas simples / arquitectura hexagonal completa / capas con
  puertos solo en los límites externos.
- **Decisión:** Capas `ui → game → maze, config, highscore`, con puertos y
  adaptadores solo para la librería gráfica (`Renderer`) y el generador de
  laberintos (`MazeProvider`). La hexagonal completa se descartó por ser
  sobreingeniería para este tamaño.
- **Consecuencias:** `game/` nunca importa `ui/`; solo los adaptadores
  importan la librería gráfica y `mazegenerator`.

## D-003 — Se alcanza el límite de tiempo de un nivel

- **Estado:** Aceptada (2026-11-11)
- **Opciones:** Game over / reiniciar el nivel / perder una vida y reiniciar.
- **Decisión:** El jugador pierde una vida y el nivel se reinicia.
- **Por qué:** Penaliza sin terminar la partida de golpe, y reutiliza el flujo
  de vida perdida que ya existe.

## D-004 — Integración del generador de laberintos asignado

- **Estado:** Aceptada (2026-11-12)
- **Contexto:** El generador falla por debajo de 2 celdas y no dibuja el
  patrón "42" por debajo de 14x10.
- **Opciones (tamaño):** mínimo 10x10 (algunos niveles sin "42" y un aviso en
  consola) / mínimo 14x10.
- **Opciones (semilla de los niveles aleatorios):** pasar `seed=0` y que el
  generador elija una (semilla desconocida) / sacar la semilla nosotros y
  pasársela.
- **Decisión:**
  - Tamaño mínimo de nivel **14x10**: los valores menores se recortan a ese y
    se registra un aviso. El "42" siempre se dibuja. El tamaño máximo se
    decide en M3, cuando se sepa el tamaño de celda en píxeles.
  - El jugador empieza en la celda abierta más cercana al centro.
  - El nivel 1 usa la semilla configurada; los siguientes usan una semilla
    **sacada por nosotros** (>= 1), que se muestra en el log, para poder
    reproducir cualquier laberinto.
  - Nuestro código nunca usa el módulo global `random`.
  - Después de generar, validar el laberinto; reintentar con otra semilla unas
    pocas veces y, si no, fallar con un mensaje limpio.

## D-005 — Proteger `main` sin protección de ramas

- **Estado:** Aceptada (2026-11-11)
- **Contexto:** Repositorio privado en GitHub Free: no hay protección de
  ramas, ni rulesets, ni code owners.
- **Decisión:** Protección por convención y herramientas locales: hook
  `pre-push` que bloquea `main`, Claude Code configurado para no hacer push a
  `main`, CI en cada PR, merge solo con el CI en verde y squash merge. Sin
  `CODEOWNERS`.
- **Consecuencias:** En una emergencia todavía se puede forzar un push
  (`--no-verify`); la disciplina es compartida.

## D-006 — Kanban y milestones, sin sprints

- **Estado:** Aceptada (2026-11-11)
- **Contexto:** Sin fecha límite.
- **Decisión:** Tablero Kanban (Backlog, Ready, In progress, In review, Done)
  y seis milestones; el plan y las fechas reales están en
  [roadmap.md](roadmap.md).

## D-007 — Herramientas: uv y wheels incluidos en el repo

- **Estado:** Aceptada (2026-11-11)
- **Decisión:** `uv` gestiona el entorno virtual y el archivo de bloqueo.
  `mazegenerator` y `mlx` se incluyen como wheels en `vendor/`.
  `make install` instala `mazegenerator` y pygame; `mlx` es un extra opcional
  desde D-009. El wheel de MLX se renombró a su tag declarado
  (`py3-none-any`) porque el nombre de archivo de 42 no es un nombre de wheel
  válido (ver `vendor/README.md`).

## D-008 — Atribución a la IA

- **Estado:** Aceptada (2026-11-11)
- **Decisión:** Sin líneas de atribución a la IA en commits, PRs ni issues
  (desactivado en `.claude/settings.json`, rechazado por el hook
  `commit-msg`). El uso de la IA se documenta en la sección
  *Resources* del README, como pide el subject.

## D-009 — Librería gráfica: pygame dentro de los límites de MLX

- **Estado:** Aceptada (2026-11-12). Reemplaza a D-001.
- **Contexto:** El equipo prefiere pygame: es más fácil de aprender y
  depurar, se instala con pip/uv y PyInstaller lo soporta bien para el build
  de itch.io. El subject solo permite funciones con equivalente en MLX.
- **Decisión:** Usar pygame, restringido a las funciones listadas en la
  sección del README *Graphics Library and MLX Equivalence*, que también
  lista lo prohibido (sonido, `pygame.draw`, `pygame.transform`,
  `pygame.time`, fuentes TTF...). Solo `pacman/ui/backend/` importa pygame.
- **Cómo volver atrás:** todo el dibujo pasa por el puerto `Renderer`. Basta
  con escribir `mlx_backend.py` con los mismos métodos y ejecutar
  `uv sync --extra mlx`; el wheel de MLX se queda en `vendor/`.
- **Consecuencias:** Menos riesgo en el empaquetado (R-01), más riesgo de usar
  una función prohibida (R-04, ver [roadmap.md](roadmap.md#riesgos)),
  cubierto por la tabla, el checklist de revisión y los tests automáticos.

## D-010 — Formato de la documentación

- **Estado:** Aceptada (2026-11-12)
- **Contexto:** Quienes evalúan leen el repositorio en GitHub; nos gustaría
  poder navegar la documentación también en Obsidian, sin configurarlo.
- **Decisión:** Solo Markdown estándar: enlaces normales `[texto](archivo.md)`,
  bloques de código Mermaid para los diagramas, imágenes con enlaces
  relativos. Nada de sintaxis exclusiva de Obsidian (`[[wikilinks]]`,
  callouts, resaltados). Git ignora la carpeta `.obsidian/`.

## D-011 — Capa compartida para tipos comunes y errores base

- **Estado:** Aceptada (2026-11-12)
- **Contexto:** Todas las capas necesitan `Position`, `Direction` y la
  excepción base, pero una capa no puede importar las que están por encima
  (D-002).
- **Opciones:** Ponerlos en `maze/` (la capa más baja) / un único archivo
  `pacman/types.py` / un paquete `pacman/shared/`.
- **Decisión:** Un paquete `pacman/shared/` con `types.py` (`Position`,
  `Direction`) y `errors.py` (`PacmanError`, la base de `ConfigError`,
  `MazeProviderError` y `HighscoreError`). Todas las capas pueden importarlo;
  él no importa nada del resto del proyecto.
- **Consecuencias:** La regla de dependencias pasa a ser
  `ui → game → maze, config, highscore → shared`. El paquete deja sitio para
  más código común sin que `maze/` sea dueño de tipos que se usan en todas
  partes.

## D-012 — Contratos entre capas como Protocols

- **Estado:** Aceptada (2026-11-12)
- **Contexto:** Las capas deben poder probarse con dobles y la librería
  gráfica debe poder sustituirse (D-009).
- **Decisión:** Los contratos son clases `typing.Protocol`: `Board` y
  `MazeProvider` (`pacman/maze/contracts.py`), `GameSession`
  (`pacman/game/contracts.py`) y `Renderer`
  (`pacman/ui/backend/renderer.py`). Los eventos son dataclasses congeladas
  agrupadas en la unión `GameEvent` (`pacman/game/events.py`). Las celdas de
  la cuadrícula son `Position(row, col)`; `Board` usa `rows` y `cols`. Los
  nombres de `Renderer` son neutros, no copiados de pygame ni de MLX, y usan
  la esquina superior izquierda para `(x, y)`. El juego usa su propio enum
  `Key`, nunca constantes de la librería.
- **Consecuencias:** El `Board` real de la capa del laberinto necesita otro
  nombre (no se llama `Board`). `Renderer` no importa pygame; solo lo hacen
  los adaptadores. El significado de `(x, y)` en `draw_text` habrá que
  comprobarlo contra MLX si alguna vez escribimos ese adaptador.

## D-013 — Formato del archivo de config: JSON con líneas de comentario `#`

- **Estado:** Aceptada (2026-11-17)
- **Contexto:** El subject pide JSON "con comentarios": las líneas que empiezan
  por `#` deben ignorarse y otros estilos (C, C++) son opcionales. El JSON
  estándar no tiene comentarios, así que el archivo no se puede leer
  directamente con `json.load`.
- **Opciones:** Solo líneas `#` / también `//` y `/* */`.
- **Decisión:** Un comentario es una línea cuyo primer carácter que no es un
  espacio es `#`. Antes de parsear, cada línea de comentario se reemplaza por
  una línea vacía, para que los números de línea de los errores de JSON
  coincidan con el archivo. No se admiten comentarios después de un valor en
  la misma línea. Si el archivo no existe, no se puede leer, no es UTF-8, no
  es JSON válido o no es un objeto JSON, el juego no puede adivinar lo que
  quiere el jugador: imprime un mensaje claro y sale con código 1. Los
  problemas con valores concretos los trata D-014.
- **Consecuencias:** Simple y predecible. `//` no se admite porque también
  puede aparecer dentro de un texto (una URL) y distinguir los dos casos
  necesita un tokenizador de verdad. VS Code marca `config.json` como JSON
  inválido, así que `.vscode/settings.json` desactiva el validador de JSON.

## D-014 — Validación de la config: valores por defecto, recorte y rangos

- **Estado:** Aceptada (2026-11-17)
- **Contexto:** El subject dice que con valores ausentes o inválidos el juego
  debe recortar a valores seguros, registrar un mensaje claro y continuar, y
  que las claves desconocidas se ignoran. La configuración se cambiará durante
  la defensa.
- **Opciones (fuera de rango):** mover el valor al límite más cercano /
  reemplazarlo por el valor por defecto.
- **Decisión:**
  - Clave ausente o tipo incorrecto: el valor por defecto. Un booleano no es
    un entero.
  - Fuera de rango: el límite más cercano, salvo `seed`, que vuelve a su valor
    por defecto (el generador trata el 0 como "aleatoria", así que una semilla
    menor que 1 no se puede mover a un límite sin sorprender al jugador).
  - Rangos: `lives`, `points_per_*` de 1 a 1000; `level_max_time` de 10 a 1000
    segundos; `seed` de 1 a 1000000; `width` del nivel de 14 a 40 y `height`
    de 10 a 22 (mínimo de D-004).
  - Niveles: primero van los niveles del archivo y los niveles por defecto
    rellenan las posiciones que faltan hasta 10. Se usan como máximo 100. Un
    nivel erróneo, o un `width` o `height` erróneo, se reemplaza por el valor
    del nivel por defecto en la misma posición.
  - `highscore_filename` debe ser un nombre de archivo simple (sin `/`, `\`,
    `.` ni `..`), para que el juego no pueda escribir fuera de su carpeta.
  - El archivo usa `width` y `height`, como el subject; la capa del laberinto
    los convierte en filas y columnas (D-012).
- **Consecuencias:** Unos límites redondos mantienen las reglas cortas. Los
  enteros de Python no se desbordan, así que los límites de 1000 son para
  tener valores sensatos y para el HUD, no por seguridad. El tamaño máximo
  40x22 es provisional: cabe con celdas de 32 píxeles en una pantalla de
  1366x768 dejando sitio para un HUD, y se revisa en M3 cuando se sepa el
  tamaño de celda (D-004). Los valores por defecto se escriben una sola vez,
  en `GameConfig`.

## D-015 — Logging para los avisos de la config

- **Estado:** Aceptada (2026-11-17)
- **Contexto:** El subject dice "registrar un mensaje claro" pero no con qué
  herramienta.
- **Opciones:** `print` a la salida de error / devolver una lista de avisos
  desde la validación / el módulo estándar `logging`.
- **Decisión:** Usar `logging`. Cada módulo que informa de algo tiene su
  propio `logger = logging.getLogger(__name__)`; `pac-man.py` lo configura una
  vez, en nivel `WARNING`, imprimiendo `LEVEL: message` en la salida de error.
  Un mensaje nombra la clave, el valor recibido (acortado) y el valor usado en
  su lugar.
- **Consecuencias:** Dónde y cómo se muestran los mensajes se decide en un
  solo sitio, y los tests los leen con `caplog`. Cada clave ausente registra
  un aviso, así que un archivo casi vacío imprime varias líneas; las claves
  ausentes se pueden pasar a `INFO` si resulta demasiado ruidoso. Las capas
  del laberinto y de highscores usan el mismo logger.

## D-016 — `pacgum` como clave opcional de la config

- **Estado:** Aceptada (2026-11-17), abierta a revisión según el feedback de
  la defensa.
- **Contexto:** El subject incluye `pacgum : 42` entre las claves sugeridas
  (los nombres son orientativos), pero las secciones VI.1 y VI.4 solo dicen
  que los pacgums van "en la mayoría de los pasillos", sin una cantidad. No
  está claro qué debería significar la clave, y la configuración puede cambiar
  durante la defensa.
- **Opciones:** Ignorarla como una clave desconocida / admitirla como clave
  opcional.
- **Decisión:** `pacgum` es opcional y significa cuántos pacgums colocar en
  cada laberinto (de 1 a 1000). Cuando no está definida, hay un pacgum en cada
  pasillo. Un valor de tipo incorrecto se descarta con un aviso; un valor
  fuera de rango se recorta. La validación la lee; la colocación de los
  pacgums (issue #11) la usa.
- **Consecuencias:** Es nuestra lectura del subject, no algo que diga. Si
  resulta ser errónea, solo cambia la regla de colocación. El `config.json`
  por defecto no la define.

## D-017 — `GridBoard`: nuestro propio modelo, validado al construirlo

- **Estado:** Aceptada (2026-11-17)
- **Contexto:** El juego necesita un laberinto al que poder preguntar
  (`Board`) sin depender de la forma del generador externo, que debe quedarse
  sin tocar en `vendor/` y puede reinstalarse en la peer review.
- **Opciones:** Usar directamente el objeto del generador / envolverlo en un
  adaptador fino / construir nuestro propio `GridBoard` a partir de sus bits
  de paredes.
- **Decisión:** `GridBoard` (`pacman/maze/board.py`) se construye a partir de
  una cuadrícula de bits de paredes (N=1, E=2, S=4, O=8; 15 es una celda
  cerrada, que no se puede pisar). Guarda una copia inmutable de la cuadrícula
  y la comprueba al construirse, lanzando `MazeProviderError`: forma y valores
  válidos, esquinas abiertas, celdas vecinas de acuerdo sobre la pared que hay
  entre ellas, y todas las celdas pisables alcanzables desde la celda inicial
  (BFS). La celda inicial es la celda pisable más cercana al centro (distancia
  al cuadrado); los empates se rompen por la fila más baja y después por la
  columna más baja, así el mismo laberinto siempre da la misma celda.
- **Consecuencias:** Hoy el generador garantiza la mayoría de estas
  comprobaciones (ver `maze-generator-notes.md`), así que son una red de
  seguridad ante un cambio del generador, no parte del flujo normal. El
  adaptador de la issue #7 solo traduce los errores del generador y comprueba
  que el tamaño es el pedido; el modelo comprueba la forma del propio
  laberinto.

## D-018 — Adaptador del laberinto: reintentar con la siguiente semilla, salida del generador al log

- **Estado:** Aceptada (2026-11-17)
- **Contexto:** `mazegenerator` no tiene tipos, no documenta qué lanza,
  imprime avisos con `print` y puede devolver un laberinto que no tiene el
  tamaño que pedimos (una petición de 1x1 da 2x2). Su resultado nunca debe
  llegar al juego sin comprobarse.
- **Opciones:** Fallar al primer problema / reintentar con una semilla
  aleatoria / reintentar con la siguiente semilla.
- **Decisión:** `MazeGeneratorProvider` (`pacman/maze/provider.py`) es el
  único módulo que importa `mazegenerator`. Lo llama con `size=(cols, rows)`,
  captura lo que imprime con `redirect_stdout` y lo envía al logger como
  avisos. Cualquier excepción se convierte en `MazeProviderError` (la original
  se conserva como causa). La cuadrícula la comprueba `GridBoard` (D-017) y el
  adaptador solo comprueba que el tamaño es el pedido. Si falla, reintenta con
  `seed + 1`, `seed + 2`, hasta 3 intentos (argumento `attempts`), y entonces
  lanza `MazeProviderError`.
- **Consecuencias:** La misma primera semilla siempre da el mismo laberinto
  final, incluso tras un reintento, así que un nivel es reproducible. Con el
  generador actual no se esperan reintentos (en nuestras pruebas siempre dio
  laberintos válidos); nos protegen de una versión distinta en la peer review.
  El adaptador captura la `Exception` genérica a propósito, porque el paquete
  no documenta sus errores.

## D-019 — Empaquetado: un ejecutable de PyInstaller para Linux en itch.io

- **Estado:** Aceptada (2026-11-18)
- **Contexto:** El subject pide un build gratuito y privado en una plataforma
  pública y el script de empaquetado en el repositorio. El desarrollo y la
  evaluación son en Linux (los ordenadores de la escuela).
- **Opciones:** Un ejecutable de PyInstaller por sistema / solo Linux / un
  build web con `pygbag`.
- **Decisión:** Solo Linux, con PyInstaller en modo `--onefile`, publicado en
  itch.io como un zip con el ejecutable y un `README.txt`. Windows y la
  versión web se quedan fuera: PyInstaller no puede compilar para otro
  sistema, y `pygbag` necesita `pygame-ce` y cambia el bucle principal.
- **Consecuencias:** Una prueba temprana (#8) demostró que funciona: un
  ejecutable que corre sin Python, subido a itch.io y vuelto a ejecutar. El
  build real y su subida son las issues #25 y #26, y hay que probarlos en un
  ordenador de la escuela. Si cambia el sistema objetivo, el build se repite
  en el sistema nuevo; el código no cambia.

## D-020 — `GridMover`: un único movimiento de celda a celda para todas las entidades

- **Estado:** Aceptada (2026-11-18)
- **Contexto:** El jugador (#10) y los fantasmas (#20) se mueven por los
  pasillos de la misma forma, y la UI necesita saber cuánto ha avanzado una
  entidad entre dos celdas para dibujarla con suavidad.
- **Opciones:** Movimiento libre en píxeles con colisiones / un movimiento
  escrito dentro del jugador / un componente reutilizable que va de celda en
  celda.
- **Decisión:** `GridMover` (`pacman/game/movement.py`) guarda la última
  celda, la dirección y un `progress` desde 0 hasta menos de 1 hacia la
  siguiente celda. Avanza `speed` celdas por segundo y pregunta al `Board`
  (`can_move`) antes de cada paso, así que no puede atravesar una pared. La
  dirección pedida se recuerda hasta que se puede tomar, y la dirección
  contraria hace dar media vuelta al momento, conservando la posición
  (`progress` pasa a ser `1 - progress`). `update` devuelve, en orden, las
  celdas por cuyo centro se ha pasado.
- **Consecuencias:** Comer pacgums (#11) y las colisiones (#12) funcionan con
  las celdas que devuelve `update`. Un frame largo cruza varias celdas sin
  saltarse ninguna. `GameSnapshot` todavía no lleva la dirección ni el
  progreso: se ampliará en #13, cuando la sesión lo construya. La velocidad es
  un parámetro y su valor lo elige la sesión.

## D-021 — Pacgums, puntuación y modo asustado como piezas separadas

- **Estado:** Aceptada (2026-11-19)
- **Contexto:** La issue #11 necesita los puntos del laberinto, la puntuación
  y el tiempo que los fantasmas son comestibles. El subject dice que un nivel
  se gana cuando se comen todos los pacgums, y que un super-pacgum hace
  comestibles a los fantasmas durante "poco tiempo" sin decir cuánto.
- **Opciones:** Una clase grande que lo haga todo / piezas pequeñas que la
  sesión de juego conecta.
- **Decisión:** Tres piezas pequeñas en `game/`. `PacgumField` coloca los
  pacgums en todas las celdas pisables salvo las cuatro esquinas y la celda
  inicial (o en `pacgum` de ellas, elegidas con el `random.Random` que recibe,
  en un orden fijo para que una semilla dé siempre las mismas celdas), pone
  los super-pacgums en las esquinas y devuelve el evento de lo que encuentra
  `eat`. El nivel se supera cuando no queda ningún pacgum; los super-pacgums
  no hacen falta. `Score` suma los puntos de un evento según la config y
  rechaza puntos negativos, así que la puntuación no puede bajar.
  `FrightenedTimer` descuenta `frightened_time`; comerse otro super-pacgum lo
  reinicia en vez de sumar tiempo. `frightened_time` es una clave nueva de la
  config: 8 segundos por defecto, de 1 a 60, recortada como los demás
  valores.
- **Consecuencias:** Las piezas se prueban por separado y no se conocen entre
  sí. La sesión (#13) las conecta: las celdas alcanzadas por `GridMover` van a
  `eat`, los eventos van a `Score`, y un `SuperPacgumEaten` arranca el
  temporizador. Los fantasmas (#20) solo leen `active`. El rango de
  `frightened_time` es provisional y puede cambiar después de jugar.

## D-022 — Colisiones por posición exacta, fantasmas vistos a través de un protocolo

- **Estado:** Aceptada (2026-11-20)
- **Contexto:** La issue #12 necesita saber cuándo se encuentran el jugador y
  un fantasma, qué le pasa a cada uno y cuándo se acaba la partida. Comparar
  celdas no basta: el jugador y un fantasma que caminan uno hacia el otro en
  un pasillo pueden intercambiar celdas entre dos frames sin llegar a
  compartir ninguna. Los fantasmas (#20) todavía no existen.
- **Opciones:** Solo la misma celda / la misma celda o celdas intercambiadas /
  la distancia entre las posiciones exactas.
- **Decisión:** `GridMover.point` da la posición exacta (`Point`, con
  decimales) y `GridMover.place` pone la entidad en una celda, parada y sin
  dirección pedida. `check_collisions` (`game/collisions.py`) dice que dos
  entidades se tocan cuando su distancia es menor que `COLLISION_RADIUS` (0,5
  celdas, un parámetro). Lee los fantasmas a través del protocolo `GhostBody`
  (`point`, `cell`, `edible`), así se prueba con un fantasma falso y #20 solo
  tiene que seguir el protocolo. Los fantasmas se comprueban en orden: un
  fantasma comestible da un `GhostEaten`, y la comprobación se detiene en el
  primer fantasma que no es comestible, porque el jugador vuelve a empezar de
  todas formas. `Lives` devuelve `LifeLost` y, si no quedan vidas, `GameOver`
  detrás. Perder una vida cuando no queda ninguna lanza `ValueError`.
- **Consecuencias:** La sesión (#13) llama a `check_collisions` después de
  cada movimiento, usa `place` para mandar al jugador a la celda inicial y
  `Score` para los puntos de `GhostEaten`. Un frame muy largo podría hacer que
  una entidad atravesara a otra sin ninguna comprobación en medio, así que la
  sesión debe limitar `dt`. Que los fantasmas vuelvan a su celda inicial
  después de ser comidos lo trata #20.

## D-023 — La sesión de juego y dónde viven los contratos

- **Estado:** Aceptada (2026-11-23)
- **Contexto:** La issue #13 une las piezas del juego: movimiento, pacgums,
  puntuación, modo asustado, colisiones, vidas, reloj del nivel, pausa y
  niveles. Los fantasmas (#20) todavía no existen. Además, `GhostBody` estaba
  en `collisions.py`, pero la sesión también lo necesita.
- **Opciones:** Esperar a los fantasmas antes de escribir la sesión / escribir
  la sesión ya y leer los fantasmas a través de `GhostBody`. Para el
  protocolo: dejarlo junto a las colisiones / moverlo a `game/contracts.py`.
- **Decisión:**
  - `Session` (`game/session.py`) sigue `GameSession`. Su `update` hace, en
    orden: mover al jugador y comer lo que alcanza, avanzar el temporizador
    del modo asustado, comprobar las colisiones, y después solo una de estas:
    un golpe de fantasma (perder una vida, jugador de vuelta a la celda
    inicial), el nivel está superado (`LevelWon`, y luego el siguiente nivel o
    `Victory`), o baja el reloj del nivel (al llegar a 0 el jugador pierde una
    vida y el nivel vuelve a empezar con la misma semilla). Si un fantasma
    golpea al jugador en el mismo instante en que se come el último pacgum,
    gana el golpe.
  - La puntuación se aplica a todos los eventos del update al final.
  - El nivel 1 usa la semilla de la config. Los siguientes usan una semilla
    sacada de un `random.Random(config.seed)` de la sesión, de 1 en adelante
    (para el generador 0 significa "elige tú", D-004), así una partida se
    puede reproducir.
  - `update` recorta `dt` a `MAX_DT` (0,05 s). Con el jugador a 6 celdas por
    segundo, dos entidades que caminan una hacia la otra se acercan como mucho
    0,6 celdas por update, menos que la zona de colisión de 1,0 celdas de
    ancho, así que siempre cae una comprobación dentro. En general, la suma de
    las dos velocidades por `MAX_DT` debe quedar por debajo del doble del
    radio de colisión; los fantasmas (#20) deben respetarlo. Esto es exacto
    para entidades que se encuentran de frente en un pasillo. En un cruce en
    ángulo recto, un paso casi justo al radio podría caer entre dos
    comprobaciones, lo que no se nota en pantalla.
  - El contrato crece: `GameSnapshot` tiene `player_direction`,
    `player_progress` y `paused`, y `GameSession` tiene `pause` y `resume`
    (dos llamadas, para que pausar dos veces no reanude).
  - Los protocolos de una capa viven en su `contracts.py`. Un protocolo puede
    empezar junto al único módulo que lo usa; cuando un segundo módulo lo
    necesita, se mueve a `contracts.py`. `GhostBody` se movió allí.
- **Consecuencias:** La sesión se puede jugar y probar sin fantasmas y sin
  ventana. #20 tiene que mover los fantasmas en `update` y decidir cómo leen
  `Session.frightened`, que es público por esa razón. El snapshot todavía da
  los fantasmas solo como celdas: #17 y #20 necesitarán su posición exacta y
  si son comestibles. `PLAYER_SPEED` (6 celdas por segundo) es un valor
  inicial que se ajustará cuando se pueda jugar.

## D-024 — Fantasmas: estados, movimiento y estrategia de persecución

- **Estado:** Aceptada (2026-11-23)
- **Contexto:** La issue #20 necesita los fantasmas que describe el subject: se
  mueven por los pasillos, persiguen al jugador, huyen cuando se les puede
  comer y vuelven a su esquina después de ser comidos. La sesión (#13) ya los
  lee a través de `GhostBody`, y las personalidades de los cuatro fantasmas
  llegan en #21.
- **Opciones:** Fantasmas que se mueven en píxeles / fantasmas que se mueven
  con `GridMover`, como el jugador. Para el objetivo: cada fantasma decide por
  su cuenta / una estrategia que solo dice a dónde ir.
- **Decisión:**
  - `Ghost` (`game/ghosts.py`) se mueve con un `GridMover`, como el jugador.
    Sus estados son `GhostState`: `CHASING`, `EDIBLE` y `EATEN`. Sus `edible`
    e `in_play` se leen del estado, así que cumple `GhostBody`.
  - Un fantasma decide su camino con una celda de antelación y mantiene la
    decisión hasta que llega. Nunca vuelve atrás, salvo en un callejón sin
    salida. Entre los mejores caminos, el empate se decide con su propio
    `random.Random`, nunca con el módulo global. Perseguir minimiza la
    distancia al cuadrado hasta el objetivo, y huir maximiza la distancia al
    jugador.
  - El modo cambia cuando el modo asustado empieza o termina. Un fantasma que
    vuelve después de ser comido no es comestible hasta el siguiente
    super-pacgum.
  - `eat()` manda al fantasma a su esquina al momento, fuera de juego, durante
    `ghost_respawn_time` segundos (clave de la config, 5 segundos por
    defecto). `reset()` devuelve todos los fantasmas a su esquina cuando se
    pierde una vida.
  - El objetivo viene de una `ChaseStrategy` (`game/contracts.py`). La
    primera, `DirectChase` (`game/ai/direct.py`), va a por el jugador. #21
    añade una estrategia por fantasma, sin cambiar `Ghost`.
  - `check_collisions` se salta los fantasmas que no están en juego, así un
    fantasma que espera en su esquina no puede quitar una vida.
  - La sesión crea cuatro fantasmas por nivel, uno en cada esquina del
    laberinto, y los mueve en `update` después del jugador. El snapshot da
    cada fantasma como `GhostView`: posición exacta y estado.
  - Velocidades: 5 celdas por segundo persiguiendo y 3 celdas por segundo
    comestible, como valores iniciales. Junto a las 6 celdas por segundo del
    jugador, la regla de D-023 se sigue cumpliendo:
    `(6 + 5) × MAX_DT = 0,55 < 1,0`.
- **Consecuencias:** Los fantasmas se prueban solos y en un laberinto real de
  15×15 (ninguna pared atravesada, giros solo en callejones sin salida). Los
  tests de la sesión usan un tablero falso con esquinas selladas donde los
  fantasmas se quedan quietos, y un pasillo donde alcanzan al jugador. La
  persecución es la más simple posible: los fantasmas pueden acabar todos en
  el mismo camino. Eso se mejora en #21. Las velocidades todavía no se han
  probado en una partida real.

## D-025 — Una estrategia de persecución por fantasma

- **Estado:** Aceptada (2026-11-24)
- **Contexto:** La issue #21 da a cada fantasma su propia forma de perseguir al
  jugador, como hacía el juego arcade (Blinky, Pinky, Inky y Clyde). El
  subject deja el comportamiento abierto ("basado en distancia, aleatorio,
  etc."), y solo pide estrategias intercambiables. Un objetivo puede quedar
  fuera del laberinto, y una estrategia (Inky) necesita la posición de otro
  fantasma.
- **Opciones:** Una estrategia para todos los fantasmas / una por fantasma,
  todas detrás del mismo contrato. Para Inky: un objetivo aleatorio / un
  objetivo determinista a partir de la posición de Blinky. Para objetivos
  fuera del laberinto: dejarlos / moverlos al borde.
- **Decisión:**
  - `ChaseStrategy` (`game/contracts.py`) solo responde a "¿a dónde quiero
    ir?". `Ghost` sigue buscando el camino. Las estrategias están en
    `game/ai/`:
    - Blinky, arriba a la izquierda: `DirectChase`, la celda del jugador.
    - Pinky, arriba a la derecha: `AmbushChase`, cuatro celdas por delante del
      jugador en su dirección (la celda del jugador si está parado).
    - Clyde, abajo a la izquierda: `ShyChase`, el jugador mientras está a más
      de 8 celdas, y su propia esquina cuando está más cerca.
    - Inky, abajo a la derecha: `UnpredictableChase`, la celda de Blinky
      reflejada respecto a un punto dos celdas por delante del jugador. Es
      determinista, como en el arcade, así que se prueba sin semilla
      aleatoria.
  - Las estrategias que apuntan fuera del laberinto mueven el objetivo a la
    celda del borde más cercana. Inky lee a Blinky en el índice 0 de los
    fantasmas, que es la esquina superior izquierda, así que el orden de las
    esquinas forma parte de la regla.
  - La estrategia solo elige el objetivo. Cuando un fantasma es comestible
    huye del jugador, como se decidió en D-024, así que entonces no se usa
    ninguna estrategia.
  - El bug del arcade en la emboscada de Pinky (el objetivo también se
    desplazaba arriba y a la izquierda) no se copia: el subject no lo pide.
- **Consecuencias:** Cada estrategia es una clase pequeña con sus propios
  tests. La sesión da a cada fantasma su estrategia en el orden de las
  esquinas. Cambiar una personalidad significa cambiar una clase, no `Ghost`.
  Los cuatro fantasmas todavía pueden acabar juntos cuando el jugador se queda
  quieto, y las velocidades aún no se han probado en una partida real.

## D-026 — Dejar abierto el camino a una versión de navegador, sin construirla

- **Estado:** Aceptada (2026-11-24)
- **Contexto:** Una versión de navegador del juego (con `pygbag`) es posible
  pero opcional. Necesita un bucle principal asíncrono, `pygame-ce` y otro
  sitio donde guardar los highscores. El subject pide primero un juego
  completo, y el proyecto se presenta en Linux (D-019). Los builds de Windows
  son un extra para el final.
- **Opciones:** Construir ya la versión web / dejarla fuera / dejarla posible y
  construirla al final. Pasarse ya a `pygame-ce` / quedarse con `pygame` hasta
  que empiece el trabajo web.
- **Decisión:**
  - La versión web es el último paso, después de completar el subject. Los
    builds de Windows vienen después de decidir lo de la web, y se hacen en
    una máquina con Windows.
  - Hasta entonces, mantener estas decisiones baratas para que la versión web
    no obligue a reescribir:
    - `game/` no lee el tiempo real ni archivos. El tiempo solo llega como
      `dt`.
    - El bucle del juego vive en un solo sitio en `ui/`, así más tarde puede
      volverse asíncrono (un `await` por frame).
    - Los highscores van detrás de una interfaz, con un archivo JSON en
      escritorio. Ningún otro código escribe `highscores.json` directamente.
    - La config se carga en un solo sitio, así un build de navegador puede
      proporcionarla sin `sys.argv`.
  - Quedarse con `pygame`, no `pygame-ce`, hasta que empiece el trabajo web.
    El cambio entonces es pequeño: cambiar la dependencia en `pyproject.toml`,
    regenerar el lock, ejecutar los tests. No instalar los dos, porque
    comparten el módulo `pygame`.
  - Almacenamiento en el navegador, cuando haga falta: localStorage o
    IndexedDB detrás de la misma interfaz de highscores. SQLite en el
    navegador es posible, pero necesita almacenamiento persistente por debajo,
    que es más trabajo del que necesita un top 10.
- **Consecuencias:** El build de escritorio sigue siendo simple por ahora. La
  versión web se puede añadir como un segundo punto de entrada y un segundo
  adaptador de almacenamiento. Los dos necesitarán su propia decisión cuando
  llegue el momento.

## D-027 — Estructura de la UI: escenas, factoría y un único puente con la ventana

- **Estado:** Aceptada (2026-11-25)
- **Contexto:** La issue #15 añadió el bucle del juego y las escenas. La
  primera versión tenía los contratos de las escenas, una pantalla de error y
  la máquina de estados en un módulo (`scenes/base.py`), y la factoría de
  pantallas junto con tres pantallas (`scenes/screens.py`). Las siguientes
  issues (#16, #17, #18, #23) se construyen sobre esta capa y las comparten
  dos desarrolladores.
- **Opciones:** Mantener los dos módulos / un módulo por función, siguiendo la
  regla de D-023 para los contratos.
- **Decisión:**
  - `scenes/contracts.py` contiene los protocolos (`Scene`, `Navigator`,
    `SceneFactory`). Las escenas concretas solo dependen de estos protocolos y
    de `scenes/text.py`.
  - `scenes/manager.py` es la máquina de estados. Cualquier error de una
    escena se registra en una línea, con el traceback solo en el nivel
    `DEBUG`, y se muestra en `ErrorScene` (`scenes/error.py`) antes de que el
    juego se cierre.
  - Una pantalla por módulo: `menu.py`, `message.py`, `playing.py`,
    `pause.py`. El hueco provisional de introducir el nombre se quita hasta
    #23.
  - `scenes/factory.py` (`GameSceneFactory`) es el único módulo de escenas que
    conoce las pantallas concretas y `Session`. Las pantallas se construyen
    cuando hacen falta, no antes, para que el menú y los highscores puedan
    leer datos actualizados al mostrarse.
  - `scenes/text.py` escribe líneas de texto una debajo de otra, para que las
    pantallas no repitan posiciones en píxeles.
  - La pantalla de pausa pausa la sesión al abrirse y la reanuda cuando el
    jugador vuelve: toda la pausa está en una clase.
  - `GameLoop` recibe los tres callbacks del renderer (frame, tecla, salir).
    `app.py` solo construye las piezas y las conecta.
  - `backend/__init__.py` oculta el mensaje de bienvenida de pygame antes de
    que ningún módulo importe pygame, y `BackendError` vive en
    `backend/errors.py`.
- **Consecuencias:** Cada pantalla se puede reescribir en su propio archivo sin
  tocar las demás. Una pantalla nueva significa un módulo nuevo y un método en
  la factoría. Previsto a continuación: una vista que dibuje un `GameSnapshot`
  para #17, y mover el mapeo de teclas de `PlayingScene` a `ui/input.py` en
  #16.

## D-028 — Tipos de valor y funciones auxiliares de la capa del juego en su propio sitio

- **Estado:** Aceptada (2026-11-25)
- **Contexto:** Una revisión del proyecto después de D-027 encontró que
  `game/contracts.py` importaba `GhostState` de `ghosts.py` y `Point` de
  `movement.py`, así que los contratos dependían de implementaciones y
  `ghosts.py` no podía importar su propio contrato sin un ciclo de imports.
  `squared_distance` vivía en `ghosts.py` pero la usaba una estrategia, el
  mismo recorte al borde estaba escrito dos veces, la sesión conocía las
  cuatro personalidades, y `Session.frightened` seguía siendo público aunque
  solo lo usaban los tests.
- **Opciones:** Dejarlo como está / mover cada pieza junto a lo que es.
- **Decisión:**
  - `Point` se mueve a `shared/types.py`, junto a `Position`: es el mismo tipo
    de valor y lo usan `game` y `ui`.
  - `GhostState` se mueve a `game/contracts.py`, porque forma parte de lo que
    la UI ve de un fantasma (`GhostView`). Los contratos ahora dependen solo
    de `shared`, `events` y `maze.contracts`.
  - `game/geometry.py` contiene `squared_distance` y `clamp_to_board`. Los
    fantasmas y las estrategias lo usan en vez de usarse entre sí.
  - `game/ai/roster.py` devuelve la estrategia de cada fantasma en el orden de
    las esquinas, con la regla de D-025 escrita al lado. La sesión solo
    importa el roster.
  - El temporizador del modo asustado de la sesión es privado. La UI lee el
    estado de cada fantasma en `GhostView`; si alguna vez necesita el tiempo
    que queda, se añade a `GameSnapshot`. Esto cierra el punto abierto de
    D-023.
- **Consecuencias:** No cambia ningún comportamiento. Ahora un test comprueba
  que comerse un super-pacgum arranca el modo asustado en la sesión, cosa que
  antes no se probaba.

## D-029 — Sprites: celdas de 24 píxeles y una imagen por variante

- **Estado:** Aceptada (2026-11-25)
- **Contexto:** Issue #19. El renderer solo puede dibujar imágenes y texto, y
  `pygame.transform` no está permitido (MLX no tiene equivalente), así que una
  imagen no se puede escalar, rotar ni recolorear mientras el juego se
  ejecuta. D-014 dejó pendiente comprobar el tamaño máximo de nivel cuando se
  supiera el tamaño de celda.
- **Opciones:** Celdas de 24 o 32 píxeles. Sprites dibujados a mano, en Adobe
  Illustrator o con nuestro propio script. Una fuente bitmap o la fuente por
  defecto.
- **Decisión:**
  - Una celda mide **24x24 píxeles**, y todos los sprites tienen ese tamaño.
    El nivel más grande (40x22) ocupa 960x528 píxeles, así que cabe en una
    ventana de unos 1000x600 con sitio para el HUD. El tamaño de la ventana
    cambia en #17.
  - Un tile de pared por cada combinación de paredes (`wall_00` a `wall_15`,
    los bits de `Wall`). La celda cerrada va rellena, para que se vea el "42".
  - Una imagen por dirección y por color: jugador (4 direcciones, 3 frames de
    boca), 4 fantasmas (4 direcciones), fantasma comestible, ojos, pacgum y
    super-pacgum. 48 archivos en `assets/sprites/`.
  - El juego usa el conjunto hecho con Adobe Illustrator. El archivo editable
    es `docs/Imagenes_pacman/pacman_sprites.ai`.
  - Un segundo conjunto dibujado por `tools/generate_sprites.py` se guarda en
    `docs/sprites/png_script/` como referencia. El juego no lo usa.
  - El texto usa la fuente por defecto del backend. Al final se puede
    considerar una fuente bitmap propia.
- **Consecuencias:** Los tests comprueban aquello de lo que depende el código:
  los 48 nombres, su tamaño y transparencia, y las líneas de cada tile de
  pared, así los sprites se pueden editar y volver a exportar con seguridad.
  `GhostView` no dice hacia dónde mira un fantasma: #17 tiene que añadirlo
  para elegir su imagen.
- **Actualización (2026-12-10), celdas más grandes:** ahora una celda mide
  **36x36 píxeles** (#74), así que el nivel más grande ocupa 1440x792 píxeles.
  Con el fondo, los paneles, las pantallas completas y la sombra de D-041,
  `assets/sprites/` tiene 59 imágenes.

## D-030 — Dibujar el juego: vistas que solo leen el snapshot

- **Estado:** Aceptada (2026-11-26)
- **Contexto:** La issue #17 dibuja el laberinto, las entidades y el HUD. El
  renderer solo dibuja imágenes y texto. `Board` no da las paredes de una
  celda, y `GhostView` no decía hacia dónde mira un fantasma. En el nivel más
  grande un frame dibuja unas 1.800 imágenes.
- **Opciones:** Dibujar dentro de las escenas / vistas separadas. Añadir las
  paredes al contrato `Board` / averiguarlas con `can_move`. Adivinar hacia
  dónde mira un fantasma por su movimiento / añadirlo a `GhostView`. Dejar las
  imágenes como las carga pygame / convertirlas una vez con
  `convert_alpha()`.
- **Decisión:**
  - `ui/views/` contiene las piezas que solo dibujan: `game_view.py` dibuja un
    `GameSnapshot`, `hud.py` la línea sobre el laberinto, `sprite_names.py`
    elige cada imagen, `sprites.py` carga cada imagen una vez, y `text.py`
    (movido desde `scenes/`) escribe líneas. Las escenas usan las vistas,
    nunca al revés.
  - `ui/layout.py` contiene los tamaños: celdas de 24 px y una ventana de
    1000x640, con una franja de 96 px sobre el laberinto centrado. (D-029
    decía unos 1000x600; dos líneas de texto necesitan una ventana más alta.)
  - El tile de pared de una celda sale de `can_move` en las cuatro
    direcciones, así el contrato `Board` no cambia. Los tiles se averiguan una
    vez por laberinto.
  - `GhostView` tiene `facing`, la última dirección del fantasma, que nunca
    está vacía. La vista recuerda hacia dónde miró el jugador por última vez.
  - El color de un fantasma sale de su posición en el snapshot, que sigue el
    orden de las esquinas (D-025).
  - La línea de la pausa va en la franja sobre el laberinto: ningún texto tapa
    el laberinto.
  - `Surface.convert_alpha()` está permitido, solo al cargar una imagen.
    Equivale a lo que hace `mlx_png_file_to_image`, y baja el nivel más grande
    de 29,7 a 4,3 ms por frame. El README explica por qué.
  - El test de límites también rechaza los métodos de imágenes y fuentes que
    no están en la tabla del README, como `set_alpha`.
- **Consecuencias:** El juego se puede ver y jugar. Las velocidades y el
  tiempo de nivel ya se pueden probar con el juego delante; se ajustan en una
  issue posterior.
- **Actualización (2026-12-10), celdas más grandes:** ahora `ui/layout.py`
  tiene celdas de 36 px y una ventana de 1480x900. La franja sobre el
  laberinto sigue siendo de 96 px (#74).

## D-031 — Curva de dificultad y tiempo de nivel

- **Estado:** Aceptada (2026-11-26)
- **Contexto:** Issue #58. Después de jugar, el juego era demasiado rápido y
  difícil: no se podía superar el nivel 1.
- **Opciones:** Un módulo de dificultad aparte / una función en `ghosts.py`.
  Jugador a 5,0, 4,5 o 4,0 celdas por segundo. Un tiempo de nivel que crezca
  con el nivel / un único tiempo en el archivo de config. Mantener los tamaños
  de laberinto / hacer más pequeños los primeros niveles.
- **Decisión:**
  - El jugador se mueve a 4,0 celdas por segundo en todos los niveles.
  - Los fantasmas que persiguen van de 2,5 celdas por segundo en el nivel 1 a
    3,5 en el nivel 10, subiendo lo mismo en cada nivel, y luego se quedan en
    3,5. Los comestibles van a 2,0.
  - La regla es una función privada de `ghosts.py`: solo la usan los
    fantasmas. La sesión le da a cada fantasma el número de su nivel.
  - Un nivel dura 240 segundos por defecto. El tiempo es un único valor del
    archivo de config. Con el jugador a 4,0, un recorrido estimado del nivel
    más grande tarda unos 194 s de media y 205 s en el peor caso (30
    laberintos, yendo siempre a la celda sin recoger más cercana, sin
    fantasmas).
  - Los primeros seis niveles por defecto son más pequeños: el nivel 1 pasa de
    15x15 a 15x11. Los cuatro últimos no cambian. Los tamaños son impares.
  - La dificultad viene del tamaño del laberinto, la velocidad de los
    fantasmas y las vidas, que no se recuperan.
- **Consecuencias:** El jugador es más rápido que los fantasmas en todos los 10
  niveles por defecto. Las velocidades son constantes del código, no claves de
  la config. Los tests calculan sus tiempos a partir de las velocidades, así
  que los valores se pueden ajustar. La regla de D-023 se sigue cumpliendo:
  (4,0 + 3,5) × 0,05 es menor que 1.

## D-032 — Teclado: el backend informa de teclas en bruto, las escenas les dan significado

- **Estado:** Aceptada (2026-11-30)
- **Contexto:** La issue #16 añade WASD para mover al jugador. Hasta ahora el
  backend solo conocía las flechas, ENTER, ESC y BACKSPACE. La issue #23
  necesitará esas mismas letras como texto, para escribir el nombre del
  jugador.
- **Opciones:**
  - El backend convierte `K_w` en `Key.UP`: cuatro líneas, pero la pantalla del
    nombre nunca podría distinguir la W de la flecha arriba.
  - El backend informa de `Key.W`, `Key.A`, `Key.S` y `Key.D` como teclas
    propias, y la escena de juego las convierte en direcciones.
  - Añadir ya todo el alfabeto, los números y una propiedad `Key.char`.
- **Decisión:**
  - El backend solo traduce códigos de pygame a miembros de `Key`. Nunca
    decide qué significa una tecla. `Key.W`, `Key.A`, `Key.S` y `Key.D` son
    miembros nuevos, cada uno con su propio valor (`"w"`, `"a"`...), así que
    no son alias de las flechas.
  - Cada escena da significado a las teclas. `DIRECTIONS` en `playing.py`
    convierte tanto las flechas como WASD en una `Direction`.
  - Solo se añaden las teclas que usa el juego (YAGNI). El resto de letras,
    los números y el espacio llegan con #23.
  - Nombres nuevos de pygame: `K_w`, `K_a`, `K_s`, `K_d`. MLX tiene los mismos
    keysyms, así que se actualizan la tabla del README y la lista de permitidas
    del test de límites.
- **Consecuencias:** Cambiar las teclas de movimiento solo toca `DIRECTIONS`.
  Un test comprueba que las letras no son alias de las flechas. El módulo
  `ui/input.py` previsto en D-027 todavía no se crea: una parte posterior de
  #16 decide dónde vive el mapeo de teclas de todas las pantallas.

## D-033 — Mapeo de teclas de todas las pantallas en `ui/input.py`, un conjunto por uso

- **Estado:** Aceptada (2026-11-30)
- **Contexto:** La issue #16 pide el mapeo de teclas en un solo sitio. Cada
  escena tenía sus propias teclas (`DIRECTIONS` en `playing.py`,
  `if key is Key.ESCAPE` en `pause.py`, `menu.py` y `message.py`), y ESC
  significa una cosa distinta en cada pantalla: pausar, reanudar, salir. D-027
  preveía `ui/input.py`; D-032 dejó su forma abierta.
- **Opciones:**
  - Conjuntos de teclas con nombre, uno por uso (`PAUSE_KEYS`,
    `RESUME_KEYS`...).
  - Acciones genéricas (`UP`, `CONFIRM`, `BACK`...) y una tabla de tecla a
    acción; cada escena interpreta la acción.
  - Dejar las teclas en cada escena y solo documentarlas en el README.
- **Decisión:**
  - `pacman/ui/input.py` contiene `DIRECTIONS` y un `frozenset` de teclas por
    cada cosa que un jugador puede hacer en una pantalla. Las escenas solo
    preguntan `key in PAUSE_KEYS` y nunca nombran un miembro de `Key`.
  - Un conjunto por uso, aunque hoy dos usos compartan una tecla (ESC pausa la
    partida y la reanuda), así cada uno puede cambiar por separado.
  - Conjuntos incluso para una sola tecla, así todas las escenas preguntan
    igual y una segunda tecla es un elemento más.
  - ESC sigue siendo la tecla de pausa: no se añade ninguna tecla nueva.
  - No se eligieron las acciones genéricas: con una sola acción `BACK`,
    cambiar la tecla de pausa cambiaría también cómo se sale del menú.
- **Consecuencias:** Cambiar una tecla del juego es una línea de `input.py`
  (más el miembro de `Key` y su código de pygame si la tecla es nueva). Un
  test falla si una escena nombra un miembro de `Key`. Siguiente paso en #16:
  el menú de pausa con las dos opciones que pide el subject (*Resume*, *Return
  to the main menu*), elegidas con las flechas o W/S y ENTER; ESC sigue
  reanudando. El menú principal se queda en #18 y las pantallas finales en
  #23.
- **Actualización (2026-12-01), menú de pausa:** `LEAVE_GAME_KEYS`
  desaparece: ahora ENTER en la pausa elige la opción seleccionada. Se
  reemplaza por `MENU_UP_KEYS` (↑, W), `MENU_DOWN_KEYS` (↓, S) y `CHOOSE_KEYS`
  (ENTER); la selección da la vuelta. Todo el menú se dibuja en una línea del
  HUD (`PAUSED   > Resume     Main menu`), porque el HUD solo tiene sitio para
  dos líneas y no se puede escribir texto sobre el laberinto (el laberinto más
  ancho empieza en x = 20). Más adelante es posible una lista centrada sobre el
  tablero, con fondo liso, pero cambia tests existentes, así que primero se
  acuerda.

## D-034 — Menús en una caja lisa sobre el tablero, el HUD para las instrucciones

- **Estado:** Aceptada (2026-12-01). La caja de tiles `menu_box` se
  reemplazó después por los paneles de D-041; el resto sigue valiendo.
- **Contexto:** En #16 el menú de pausa iba en una línea del HUD, porque el HUD
  solo tiene sitio para dos líneas y no se podía escribir texto sobre el
  laberinto. #18 añade un menú principal con cuatro opciones y una pantalla de
  instrucciones, y un menú se lee mejor como lista vertical. El puerto
  `Renderer` no tiene forma de rellenar un rectángulo, y `pygame.draw` y
  `pygame.transform` no tienen equivalente en MLX.
- **Opciones (dónde):** dejar los menús en el HUD / una lista vertical en la
  columna derecha del HUD / una caja centrada sobre el tablero / una ventana
  más alta con un HUD más grande.
- **Opciones (fondo liso):** un PNG del tamaño exacto de cada caja / un tile de
  24x24 repetido en cuadrícula / un método nuevo de `Renderer` que cree una
  imagen lisa en memoria (permitido: `mlx_new_image` + rellenarla).
- **Decisión:**
  - Los menús interactivos (ahora el de pausa, después el principal) se
    dibujan en una caja centrada en la ventana, sobre el tablero, con un fondo
    liso gris oscuro. El HUD se reserva para la línea de puntuación y las
    instrucciones del juego.
  - El fondo es el tile `menu_box` (24x24, `(32, 32, 32)`) repetido en
    cuadrícula por `pacman/ui/views/menu_box.py`. No necesita cambiar el puerto
    `Renderer` y sirve para cualquier tamaño; dibujar de 36 a 64 tiles tarda
    unos 0,1 ms de los 16,7 ms de un frame.
  - La caja mide 10 tiles de ancho (fijo: el renderer no puede medir texto) y
    el alto que necesiten sus líneas, redondeado hacia arriba a tiles enteros.
  - El aspecto de la caja depende solo de su imagen, así que se puede retocar
    después (un borde, una sombra) con más tiles, sin cambiar las escenas.
- **Consecuencias:** El test que mantenía el texto de la pausa sobre el
  laberinto ahora comprueba que cada texto está en el HUD o dentro de la caja,
  y que la caja está por debajo del HUD y dentro de la ventana. Una línea más
  larga que la caja se saldría por el borde derecho: el ancho se cambia a mano
  si un menú lo necesita.

## D-035 — Highscores: reglas de la tabla y un archivo que nunca para el juego

- **Estado:** Aceptada (2026-12-04)
- **Contexto:** El subject pide un top 10 persistente con nombres de como mucho
  10 caracteres "solo alfanuméricos y espacios" y puntuaciones no negativas,
  robusto ante errores de archivo. No dice qué pasa en un empate, si un nombre
  puede estar vacío o repetirse, qué caracteres cuentan como alfanuméricos, ni
  qué hacer con un archivo ausente o roto. D-026 pide que los highscores estén
  "detrás de una interfaz".
- **Opciones (reglas):** en un empate, por encima la puntuación más antigua o
  la más nueva / permitir nombres vacíos o no / letras ASCII o Unicode / una
  fila por partida o una por jugador (o pedir otro nombre).
- **Opciones (errores):** lanzar `HighscoreError` / registrar un aviso y seguir
  con una tabla vacía.
- **Decisión:**
  - En un empate, la puntuación más antigua queda por encima: la ordenación es
    estable y la puntuación nueva se añade al final. Un empate con la décima
    puntuación no entra.
  - Un nombre tiene de 1 a 10 letras ASCII, números o espacios, y no solo
    espacios. No se usa `str.isalnum()`: acepta letras como `Á`.
  - El mismo nombre puede aparecer varias veces: la tabla guarda las 10
    mejores partidas, no los 10 mejores jugadores.
  - El archivo es una lista JSON de filas `{"name", "points"}`, guardada en la
    carpeta desde la que se ejecuta el juego. Un archivo ausente es una tabla
    vacía sin mensaje; un archivo que no se puede leer o no es una lista es
    una tabla vacía y un aviso; una fila errónea se descarta con un aviso; un
    guardado que falla es un aviso. No se lanza nada, así que
    `HighscoreError` no se usa.
  - La tabla se carga una vez en `pacman/ui/app.py` y se le da a la factoría de
    escenas.
  - D-026 se cumple sin un `Protocol`: `pacman/highscore/store.py` es el único
    módulo que lee o escribe el archivo. Un segundo almacenamiento (navegador)
    añadiría la interfaz entonces.
- **Consecuencias:** Un archivo roto solo se reemplaza en el siguiente
  guardado, así que todavía se puede arreglar a mano. La comprobación que
  rechaza `True` como entero también está en `pacman/config/validator.py`; se
  mueve a `shared/` si hace falta una tercera copia.

## D-036 — Laberintos aleatorios a partir del primer nivel, y sus semillas en el log

- **Estado:** Aceptada (2026-12-09)
- **Contexto:** Issue #64. El subject pide una semilla fija en el primer nivel
  y un laberinto generado al azar en cada nivel siguiente. D-004 decía que las
  semillas de los siguientes niveles las sacaríamos nosotros y se mostrarían en
  el log, y D-023 las sacaba de un `random.Random(config.seed)`. Así que, con
  una misma config, los niveles 2 a 10 eran iguales en todas las partidas, y no
  se registraba nada. Además las semillas llegaban hasta 2**31, pero la config
  solo acepta de 1 a 1.000.000, así que una semilla no se podía volver a
  escribir en la config.
- **Opciones:**
  - Mantener las semillas reproducibles a partir de la config y cambiar el
    README.
  - Sacar las semillas de un `random.Random()` sin semilla: distintas en cada
    partida, y sigue siendo una instancia nuestra.
  - Lo mismo, pero con semillas hasta 2**31 como antes.
- **Decisión:**
  - El nivel 1 usa el `seed` de la config.
  - Las semillas de los siguientes niveles salen de `level_seeds`, un
    `random.Random()` sin semilla. Lo crea `Session`, y un test puede darle el
    suyo. `self._rng`, sembrado desde la config, se mantiene para los pacgums y
    los fantasmas.
  - Las semillas se sacan de 1 a 999.999, así cualquiera se puede escribir como
    `seed` en la config.
  - Cada nivel escribe `level N: maze seed S, size WxH` en el log en nivel
    `INFO`, también cuando se reinicia porque se acabó el tiempo. `pac-man.py`
    pone el logger `pacman` en `INFO` para que el mensaje se muestre.
  - El tamaño va en el mensaje porque un laberinto depende de su semilla y de
    su tamaño. Para volver a jugarlo: escribir la semilla en `seed` y el tamaño
    como primer elemento de `levels`.
- **Consecuencias:** Dos partidas con la misma config se diferencian a partir
  del nivel 2. Solo se puede repetir el laberinto, no el movimiento de los
  fantasmas. Un nivel reiniciado por el reloj conserva su laberinto. Esto
  reemplaza la forma de sacar las semillas de los siguientes niveles de D-004 y
  D-023. El test de `Session` que comparaba dos ejecuciones ahora da la misma
  fuente de semillas.

## D-037 — Pantallas finales: el jugador siempre escribe un nombre, leído de códigos de tecla

- **Estado:** Aceptada (2026-12-09)
- **Contexto:** Issue #23. Después de game over o victoria, el subject pide la
  puntuación final y una forma de introducir el nombre del jugador para los
  highscores. El backend solo da teclas en bruto (D-032), y cada función de
  pygame que usamos necesita un equivalente en MLX. El `event.unicode` de
  pygame no tiene ninguno: MLX solo informa de un código de tecla (un keysym de
  X11).
- **Opciones:**
  - Elegir las letras con las flechas, una a una, como en los arcades
    antiguos.
  - Escribir con el teclado, leyendo `event.unicode`.
  - Escribir con el teclado, leyendo solo el código de tecla.
- **Decisión:**
  - El nombre se pide siempre, aunque la puntuación no entre en el top 10:
    `add_score` ya la descarta, y la regla es más simple. `qualifies` se
    elimina de `ranking.py`.
  - `Key` recibe SPACE, de la A a la Z y de N0 a N9, y se marca `@unique` para
    que dos teclas nunca puedan ser el mismo miembro por error. El adaptador de
    pygame convierte `ord(character)` en `Key(character)`: las letras, los
    números y el espacio tienen su valor ASCII como código de tecla en pygame y
    en X11, así que un adaptador de MLX puede usar la misma tabla.
  - `NameEntryScene` muestra el título, la puntuación y el nombre con un cursor
    `_`. Las letras se escriben en mayúsculas, hasta 10 caracteres. BACKSPACE
    borra, ENTER guarda si `is_valid_name` acepta el nombre (sin los espacios
    del final), ESC vuelve al menú sin guardar.
  - `SceneFactory.save_score` añade la puntuación, escribe el archivo con
    `save_scores` y devuelve la pantalla de highscores.
- **Consecuencias:** Las teclas WASD son letras en esta pantalla, no
  movimientos. Solo se pueden escribir letras ASCII, números y espacio, como ya
  exigía `is_valid_name`. Guardar con cheats activados se deja para #24.

## D-038 — Modo cheat: siempre activo, teclas numéricas, y sin highscore tras hacer trampas

- **Estado:** Aceptada (2026-12-10)
- **Contexto:** Issue #24. El subject pide un modo cheat que ayude a quien
  evalúa a probar fácilmente todas las funcionalidades del juego, y sugiere
  invencibilidad, saltar nivel, congelar fantasmas, vidas extra y un jugador
  más rápido. D-037 dejó para esta issue qué hacer con la puntuación tras usar
  cheats.
- **Opciones:**
  - Activar antes los cheats con una tecla o un ajuste / siempre disponibles.
  - Letras / las teclas numéricas, que ninguna pantalla del juego usa.
  - Guardar la puntuación de una partida con cheats / no guardarla / guardarla
    solo si el cheat no fue saltar nivel.
  - La partida con cheats la marca el juego / la pantalla.
- **Decisión:**
  - Los cheats están siempre disponibles, sin ajuste ni paso previo. Quien
    evalúa pulsa la tecla.
  - Teclas numéricas `1` a `6`: invencible, saltar nivel, congelar, vida extra,
    rápido y atravesar paredes (un sexto, para llegar a cualquier pacgum).
    `Key` ya tenía los números (D-037); la tecla de cada cheat está en
    `CHEAT_KEYS` en `ui/input.py`. Son números en la pantalla del nombre, y
    cheats durante una partida.
  - `GameSession.use_cheat(cheat)` es la única puerta de entrada. Invencible,
    congelar, rápido y atravesar paredes se activan y desactivan; saltar nivel
    y conseguir una vida ocurren una vez. El nivel se salta en el siguiente
    update, así sus eventos (`LevelWon`, `Victory`) salen de `update` como
    cualquier otro.
  - Invencible solo evita perder una vida por un fantasma. El reloj sigue
    costando una, y los fantasmas comestibles se pueden seguir comiendo. Los
    fantasmas congelados todavía pueden golpear al jugador.
  - El snapshot tiene `cheats` (lo que está activo) y `cheated` (se usó un
    cheat, aunque ahora esté apagado). Una partida con `cheated` no se guarda
    en los highscores: la pantalla final muestra el título y la puntuación, sin
    nombre y con una nota. Quien evalúa puede seguir viendo *Victory* con la
    tecla `2` en cada nivel, y probar los highscores perdiendo una partida sin
    cheats, o borrando el archivo.
  - El HUD escribe los cheats activos, o `CHEATS USED` si no hay ninguno activo
    pero se usó alguno. La pantalla *Instructions* construye su lista de cheats
    a partir de `CHEAT_KEYS`.
  - Atravesar paredes es `GridMover.through_walls`: el paso se permite a
    cualquier celda pisable junto a la actual. El jugador nunca sale del
    laberinto y nunca se detiene dentro de una pared, porque siempre va del
    centro de una celda al centro de la siguiente.
  - Con el jugador rápido, la regla de D-023 se sigue cumpliendo:
    (4,0 * 1,5 + 3,5) * 0,05 es menor que 1.
- **Consecuencias:** El ranking no se puede llenar con partidas con trampas. La
  pantalla *Instructions* perdió su título "CONTROLS" para hacer sitio a los
  cheats (en la ventana caben 14 líneas). `SceneFactory.finished` tiene un
  tercer parámetro, `cheated`. El `README.txt` del paquete lista los cheats.

## D-039 — Texto centrado con un ancho aproximado

- **Estado:** Aceptada (2026-12-10)
- **Contexto:** La issue #70 centra los títulos y el texto de los menús y de
  las pantallas de texto. Centrar necesita el ancho de un texto. pygame puede
  medirlo (`Font.size`), pero esa función no está en la tabla de funciones con
  equivalente en MLX, y MiniLibX no tiene forma de medir un texto.
- **Opciones:** añadir `text_width` al puerto `Renderer` (`Font.size` en
  pygame; en MLX, número de caracteres por el ancho de su fuente de ancho fijo)
  / adivinar el ancho a partir del número de caracteres.
- **Decisión:**
  - El ancho se adivina: `len(text) * CHARACTER_WIDTH`, con
    `CHARACTER_WIDTH = 11` en `pacman/ui/views/text.py`. Medido sobre la fuente
    por defecto a tamaño 24, una letra mayúscula ocupa 10,7 px de media; en los
    títulos reales el error es de 9 px como mucho, así que un título centrado
    se desvía 4 o 5 px.
  - `centered_x(text, left, width)` centra una línea.
    `block_x(lines, left, width)` centra un bloque según su línea más larga, y
    todas las líneas del bloque empiezan ahí, así una lista mantiene recto el
    borde izquierdo.
  - Los títulos se centran solos. Las opciones del menú, las filas de
    highscores y las instrucciones se centran como un bloque. Las líneas de
    ayuda (las teclas de una pantalla) van abajo a la izquierda, con
    `draw_help`.
- **Consecuencias:** No cambia el puerto `Renderer` y no hay nada que discutir
  para MLX, donde la fuente tiene ancho fijo y la estimación sería exacta. Si
  cambia la fuente, solo cambia `CHARACTER_WIDTH`.

## D-040 — Fondo espacial, barra del HUD y un panel de 9 piezas para los menús

- **Estado:** Reemplazada por D-041 (2026-12-10)
- **Contexto:** La issue #70 pule el aspecto antes de subir el build a itch.io
  (#26). Los menús eran una caja gris lisa sobre una ventana negra. Las
  imágenes no se pueden escalar en ejecución (`pygame.transform` no tiene
  equivalente en MLX), y las cajas cambian de tamaño: la pantalla del nombre
  añade una línea para su error, y los menús tienen 3 o 5 líneas.
- **Opciones (panel):** un dibujo por pantalla / un tile de 24x24 repetido
  (como en D-034) / 9 piezas de 24x24: esquinas, bordes y centro.
- **Decisión:**
  - `assets/sprites/menu_background.png` (1000 x 640) se dibuja en (0, 0)
    detrás del menú principal y de la partida, así la pausa también lo muestra.
    `assets/sprites/hud_background.png` (1000 x 96) se dibuja encima, detrás
    del texto del HUD. Los dos los dibuja `pacman/ui/views/background.py`.
  - La caja del menú (menú principal, pausa, introducir nombre) se construye
    con 9 piezas, de `panel_top_left` a `panel_bottom_right` y `panel_center`,
    cada una de una celda (24 x 24). `panel_tile` en
    `pacman/ui/views/sprite_names.py` nombra la pieza de cada tile, así la caja
    puede tener cualquier tamaño en tiles enteros.
  - El arte es totalmente opaco salvo fuera de las esquinas redondeadas: aún no
    se ha comprobado que MiniLibX mezcle el alfa parcial.
  - El arte sigue un contrato escrito (tamaños, formato, zonas seguras para el
    texto). `tests/test_sprites.py` comprueba cada tamaño contra
    `pacman/ui/layout.py`, así una exportación errónea hace fallar
    `make test`.
- **Consecuencias:** `menu_box.png` desaparece. Si cambia el tamaño de celda o
  la ventana, las piezas del panel y los fondos se tienen que volver a exportar
  con el tamaño nuevo. La pantalla del nombre, las instrucciones y los
  highscores mantienen un fondo negro por ahora.

## D-041 — Un solo fondo, paneles enteros y una sombra para el laberinto

- **Estado:** Aceptada (2026-12-10). Reemplaza a D-040.
- **Contexto:** Con las celdas a 36 píxeles, el arte de D-040 tenía un
  rectángulo oscuro en medio del fondo que asomaba detrás del laberinto, la
  barra del HUD parecía pegada encima, y el laberinto no tenía relleno propio,
  así que las estrellas se podían confundir con pacgums. Queríamos menos
  imágenes y menos código.
- **Opciones (menús):** las 9 piezas de D-040 / una imagen entera para cada uno
  de dos tamaños.
- **Opciones (sombra del laberinto):** ninguna / una imagen por tamaño de
  laberinto, que no puede cubrir los tamaños que puede pedir una config /
  piezas de una celda a lo largo de los lados derecho e inferior.
- **Decisión:**
  - Una imagen opaca, `background.png`, del tamaño de la ventana, con la franja
    oscura del HUD como un degradado dentro de ella. `GameLoop` la dibuja al
    principio de cada frame, así ninguna escena tiene que hacerlo.
  - Los tiles de pared son opacos, con un relleno azul marino oscuro: son el
    suelo del laberinto, sin código extra.
  - Dos imágenes de panel con borde y sombra: `panel_small` para los menús y
    `panel_large` para las instrucciones. `draw_menu_box` centra el panel en la
    ventana y el texto dentro de él.
  - VICTORY, GAME OVER y los highscores son una imagen cada uno, del tamaño de
    la ventana (`screen_*.png`), con el título dibujado y un marco donde va el
    texto.
  - La sombra del laberinto son cinco imágenes de una celda, que dibuja
    `GameView` antes de las paredes.
- **Consecuencias:** Esto reemplaza la barra del HUD y el panel de 9 piezas de
  D-040, y la caja de tiles de D-034. `hud_background.png`, las nueve piezas
  `panel_*` y `panel_tile` desaparecen. Un panel tiene tamaño fijo: una
  pantalla de texto más larga necesita una imagen más grande. Los tiles de
  pared ya no se pueden distinguir por la transparencia, así que el test
  comprueba sus colores.
