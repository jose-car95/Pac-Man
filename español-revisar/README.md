*Este proyecto ha sido creado como parte del currículo de 42 por jose-car, amolina.*

# Pac-Man

## Descripción

Una recreación en Python del clásico juego arcade Pac-Man: laberintos
generados proceduralmente, cuatro fantasmas con su propio comportamiento, al
menos diez niveles, puntuación, un top 10 persistente y una interfaz gráfica
hecha con pygame, restringida a funciones que tienen un equivalente en MLX.

El objetivo del juego es comerse todos los pacgums de un laberinto antes de
que se acabe el tiempo, sin que te atrapen los fantasmas, y hacerlo en todos
los niveles:

- Un pacgum y un super-pacgum dan puntos. Un super-pacgum, en cada una de las
  cuatro esquinas, además hace que los fantasmas se puedan comer durante unos
  segundos, y comerse uno da más puntos.
- Un fantasma que no es comestible quita una vida cuando toca al jugador, que
  vuelve a empezar en el centro del laberinto.
- Cuando se acaba el tiempo de un nivel, el jugador pierde una vida y el
  nivel vuelve a empezar.
- Superar el último nivel es *Victory*; perder la última vida es *Game over*.
  En ambos casos el jugador puede guardar un nombre y una puntuación en el
  top 10.

## Instrucciones

Requisitos: Linux, Python 3.10+, [uv](https://docs.astral.sh/uv/).

```bash
make install            # crea .venv e instala las dependencias
make run                # python3 pac-man.py config.json
make run CONFIG=my.json # cualquier otro archivo de config
```

Otros targets: `make debug`, `make lint`, `make lint-strict`, `make test`,
`make clean`, `make fclean`.

### Build

`make build` reconstruye el juego desde cero como un único ejecutable de
Linux con PyInstaller, siguiendo el spec que está en la raíz, `pac-man.spec`.
Deja `dist/pac-man-linux.zip` con el ejecutable, el `config.json` por defecto
y `packaging/README.txt` (cómo ejecutarlo, controles y opciones).
Descomprímelo y ejecuta `./pac-man config.json`; no hace falta Python.

### Controles

| Pantalla | Teclas | Acción |
|---|---|---|
| Menú principal | ↑ ↓ o W S | Seleccionar *Start Game*, *View Highscores*, *Instructions* o *Exit* |
| Menú principal | ENTER | Elegir la opción seleccionada |
| Menú principal | ESC | Salir al momento |
| Partida | Flechas o W A S D | Mover a Pac-Man |
| Partida | ESC | Pausa |
| Partida | 1 2 3 4 5 6 | Usar un cheat, ver *Modo cheat* más abajo |
| Pausa | ↑ ↓ o W S | Seleccionar *Resume* o *Main menu* |
| Pausa | ENTER | Elegir la opción seleccionada |
| Pausa | ESC | Reanudar al momento |
| Game over / Victory | Letras, números, ESPACIO | Escribir un nombre (en mayúsculas, hasta 10 caracteres) |
| Game over / Victory | BACKSPACE | Borrar el último carácter |
| Game over / Victory | ENTER | Guardar el nombre (un nombre vacío muestra un mensaje) |
| Game over / Victory | ESC | Volver al menú principal sin guardar |
| Game over / Victory con cheats | ENTER | Volver al menú principal: no se pide nombre |
| Highscores / Instructions | ENTER | Volver al menú principal |

Todas las teclas se declaran en un solo sitio, `pacman/ui/input.py`: cambiar
una tecla es una línea allí.

### Modo cheat

Los cheats están hechos para la peer review: permiten a quien evalúa ver
todas las funcionalidades sin jugar todos los niveles. Están siempre
disponibles, y la pantalla *Instructions* los lista. Las teclas funcionan
durante una partida, y no hacen nada en las demás pantallas.

| Tecla | Cheat | Efecto |
|---|---|---|
| 1 | Invencible | Los fantasmas que no son comestibles no pueden quitar vidas. Los comestibles se pueden seguir comiendo. Quedarse sin tiempo sigue costando una vida. Pulsar otra vez para desactivarlo |
| 2 | Saltar nivel | El nivel se supera al momento. En el último nivel es *Victory* |
| 3 | Congelar | Los fantasmas no se mueven. Todavía pueden golpear al jugador. Pulsar otra vez para desactivarlo |
| 4 | Vida extra | Una vida más cada vez que se pulsa la tecla |
| 5 | Rápido | El jugador se mueve 1,5 veces más rápido. Pulsar otra vez para desactivarlo |
| 6 | Atravesar paredes | El jugador ignora las paredes del laberinto, pero no puede salir de él. Pulsar otra vez para desactivarlo |

El HUD escribe `CHEATS:` y los nombres de los que están activos. En cuanto se
usa cualquier cheat, `CHEATS USED` se queda en el HUD durante el resto de la
partida, y la puntuación de esa partida **no** se guarda en los highscores.
La pantalla final sigue mostrando el título y la puntuación, así que quien
evalúa puede ver *Victory* pulsando `2` en cada nivel. Para comprobar los
highscores, hay que perder una partida sin cheats, o borrar el archivo de
highscores.

## Fantasmas

Cuatro fantasmas empiezan en las cuatro esquinas del laberinto. Cada uno
tiene su propia forma de perseguir al jugador.

| Fantasma | Esquina | Estrategia |
|---|---|---|
| Blinky | arriba a la izquierda | Persigue al jugador directamente |
| Pinky | arriba a la derecha | Embosca: apunta cuatro celdas por delante del jugador |
| Clyde | abajo a la izquierda | Tímido: persigue desde lejos, y va a su esquina cuando está a menos de 8 celdas |
| Inky | abajo a la derecha | Impredecible: refleja la posición de Blinky respecto a un punto dos celdas por delante del jugador |

Un objetivo que cae fuera del laberinto se mueve a la celda del borde más
cercana.

El juego se hace más difícil nivel a nivel: los laberintos crecen, los
fantasmas persiguen más rápido hasta el nivel 10, y las vidas no se
recuperan.

Cuando se come un super-pacgum, los fantasmas se pueden comer durante
`frightened_time` segundos. Huyen del jugador, más despacio. Un fantasma
comido vuelve a su esquina y espera `ghost_respawn_time` segundos antes de
volver a perseguir. Los fantasmas nunca atraviesan paredes, y solo dan media
vuelta en los callejones sin salida.

## Configuración

El juego se arranca con un archivo JSON: `python3 pac-man.py config.json`.

**Comentarios.** Una línea cuyo primer carácter que no es un espacio es `#`
es un comentario y se ignora. No se admiten comentarios al final de una línea
con datos.

**Los valores erróneos nunca paran el juego.** Una clave que falta, un valor
de tipo incorrecto o un valor fuera de rango se reemplaza y se imprime un
`WARNING` en la salida de error. Las claves que el juego no conoce se
ignoran. Si el archivo no existe, no se puede leer o no es JSON válido, el
juego imprime un error y sale con código 1.

### Claves

| Clave | Tipo | Por defecto | Rango válido | Fuera de rango |
|---|---|---|---|---|
| `highscore_filename` | texto | `highscores.json` | un nombre de archivo, sin carpetas | valor por defecto |
| `lives` | entero | 3 | 1 a 1000 | límite más cercano |
| `points_per_pacgum` | entero | 10 | 1 a 1000 | límite más cercano |
| `points_per_super_pacgum` | entero | 50 | 1 a 1000 | límite más cercano |
| `points_per_ghost` | entero | 200 | 1 a 1000 | límite más cercano |
| `seed` | entero | 42 | 1 a 1000000 | valor por defecto |
| `level_max_time` | entero (segundos) | 240 | 10 a 1000 | límite más cercano |
| `frightened_time` | entero (segundos) | 8 | 1 a 60 | límite más cercano |
| `ghost_respawn_time` | entero (segundos) | 5 | 1 a 60 | límite más cercano |
| `pacgum` | entero, opcional | sin definir | 1 a 1000 | límite más cercano |
| `levels` | lista de objetos | 10 niveles | ver abajo | ver abajo |

`seed` es la semilla del laberinto del primer nivel, así que ese nivel es
siempre igual. Los siguientes niveles usan una semilla aleatoria, distinta en
cada partida. Cada nivel escribe su semilla y su tamaño en el log, en la
salida de error. Para volver a jugar un laberinto, escribe su semilla en
`seed` y su tamaño como primer elemento de `levels`. Solo el laberinto es el
mismo, no lo que hacen los fantasmas.
`frightened_time` es cuánto tiempo siguen siendo comestibles los fantasmas
después de que el jugador se coma un super-pacgum.
`ghost_respawn_time` es cuánto espera un fantasma comido antes de volver en
su esquina.
`pacgum` es el número de pacgums que se colocan en cada laberinto. Cuando no
está definido, hay un pacgum en cada pasillo.

### Niveles

Cada elemento de `levels` tiene un `width` y un `height` (en celdas).

| Clave | Rango válido |
|---|---|
| `width` | 14 a 40 |
| `height` | 10 a 22 |

- El juego siempre tiene al menos 10 niveles: si el archivo tiene menos, los
  niveles por defecto rellenan las posiciones que faltan. Se usan como máximo
  100 niveles.
- Un nivel que no es un objeto, o un `width` o `height` erróneo, se reemplaza
  por el valor del nivel por defecto en la misma posición.
- En los avisos, los niveles se numeran desde 0, como su posición en la
  lista: `levels[0]` es el primer nivel.

Los niveles por defecto son 15x11, 15x13, 17x13, 17x15, 19x15, 21x17, 23x19,
23x21, 25x21 y 27x21.

## Highscore

El juego guarda las 10 mejores partidas en un archivo JSON. Su nombre es
`highscore_filename` en la config (`highscores.json` por defecto), y se
guarda en la carpeta desde la que se ejecuta el juego. La tabla se carga una
vez, al arrancar el juego, y *View Highscores* en el menú principal la
muestra. Se guarda al final de una partida, salvo que la partida haya usado
cheats.

Elegimos un archivo JSON porque no necesita ninguna dependencia extra, se
puede leer y arreglar a mano, y es más que suficiente para 10 filas.

El archivo es una lista de filas, la mejor primero, y se puede leer a mano:

```json
[
  {"name": "ANA", "points": 300},
  {"name": "ABEL", "points": 200}
]
```

Reglas:

| Regla | Por qué |
|---|---|
| Un nombre tiene de 1 a 10 caracteres: letras ASCII, números y espacios, y no solo espacios | El subject pide "alphanumeric and spaces only"; el `isalnum()` de Python también aceptaría letras como `Á` |
| Los puntos son números enteros, 0 o más | La puntuación nunca baja; `true` y `1.5` se rechazan aunque Python trate `True` como un entero |
| Solo se guardan las 10 mejores, la mejor primero | El subject pide un top 10 |
| En un empate, la puntuación más antigua queda por encima | Nadie pierde un puesto frente a una puntuación que solo es igual |
| El mismo nombre puede aparecer más de una vez | Cada fila es una partida, no un jugador |

El juego nunca se para por culpa de este archivo:

| Caso | Qué pasa |
|---|---|
| Todavía no hay archivo | Tabla vacía, sin mensaje: es normal antes de la primera partida |
| El archivo no se puede leer, no es JSON o no es una lista | Tabla vacía y un aviso |
| Una fila es errónea | Esa fila se descarta con un aviso; las demás se conservan |
| Más de 10 filas, o desordenadas | La tabla se vuelve a ordenar y se recorta a 10 |
| El archivo no se puede escribir | Un aviso, y el juego sigue |

Un archivo roto no se reemplaza al arrancar el juego, así que todavía se
puede arreglar a mano; se reemplaza la próxima vez que se guarda una
puntuación.

El código está dividido en dos: `pacman/highscore/ranking.py` tiene las
reglas (funciones puras, probadas sin archivos) y
`pacman/highscore/store.py` es el único módulo que lee o escribe el archivo.

## Generación de laberintos

Los laberintos vienen del paquete de A-Maze-ing que nos asignaron,
`mazegenerator` 2.1.0. Su wheel está en `vendor/`, se instala con
`make install` y se usa sin ningún cambio. Solo un módulo del juego lo
importa, `pacman/maze/provider.py`, así que una versión nueva del paquete
solo afectaría a ese archivo.

### Cómo se llama

```python
generator = MazeGenerator(size=(cols, rows), perfect=False, seed=seed)
walls = generator.maze  # list[list[int]], indexado walls[fila][columna]
```

- `size` es (ancho, alto), sacado del nivel de la config.
- `perfect=False` pide un laberinto con bucles, para que el jugador tenga más
  de una forma de escapar de un fantasma.
- `seed` es el `seed` de la config en el primer nivel y uno aleatorio en los
  siguientes (ver *Configuración*).

### Cómo se convierte el resultado

Cada número de la cuadrícula dice qué lados de una celda tienen pared, un bit
por lado: 1 norte, 2 este, 4 sur y 8 oeste. No se puede entrar en una celda
con las cuatro paredes (15); esas celdas dibujan el "42" en medio del
laberinto.

`GridBoard` (`pacman/maze/board.py`) convierte la cuadrícula en un tablero de
solo lectura que responde a las únicas preguntas que tiene el juego: qué
celdas se pueden pisar, si un paso es posible, dónde están las esquinas y
dónde empieza el jugador. El resto del juego nunca ve los bits de las paredes
tal como los da el generador.

Sobre ese tablero, el juego coloca los super-pacgums y los fantasmas en las
cuatro esquinas, al jugador en la celda abierta más cercana al centro (el
propio centro puede formar parte del "42"), y los pacgums en los pasillos.

### Qué se comprueba

No nos fiamos del resultado a ciegas. Un laberinto solo se acepta si:

- tiene el tamaño que se pidió, y sus valores van de 0 a 15;
- dos celdas vecinas están de acuerdo sobre la pared que hay entre ellas;
- las cuatro esquinas están abiertas;
- se puede llegar a todas las celdas abiertas desde la celda inicial.

Si el generador lanza una excepción o falla una de estas comprobaciones, el
juego vuelve a intentarlo con la siguiente semilla (`seed + 1`), hasta 3
veces. Después muestra una pantalla de error, nunca un traceback.

### Dos rarezas del paquete

- Imprime sus avisos con `print`. La salida se captura y se envía al log.
- Resiembra el módulo global `random`. El juego nunca usa ese módulo: siempre
  crea sus propios objetos `random.Random`.

## Librería gráfica y equivalencia con MLX

El subject permite MLX "o una librería similar", donde **cada función usada
debe tener un equivalente en MLX**. Usamos **pygame** y nos limitamos a las
funciones de abajo. Solo el adaptador de renderizado en `pacman/ui/backend/`
importa pygame, así que esta lista es el conjunto completo de llamadas
gráficas del juego.

### Permitido: funciones de pygame y su equivalente en MLX

| MLX (binding de Python) | Equivalente en pygame que usamos | Notas |
|---|---|---|
| `mlx_init` / `mlx_release` | `pygame.init()` / `pygame.quit()` | Arrancar y parar la librería |
| `mlx_new_window` | `pygame.display.set_mode((w, h))` + `pygame.display.set_caption(title)` | MLX recibe el título en la misma llamada |
| `mlx_destroy_window` | `pygame.display.quit()` | |
| `mlx_clear_window` | `screen.fill((0, 0, 0))` | Solo para limpiar la ventana a negro |
| `mlx_pixel_put` | `Surface.set_at((x, y), color)` | |
| `mlx_new_image` / `mlx_destroy_image` | `pygame.Surface((w, h))` / soltar la referencia | Imagen fuera de pantalla |
| `mlx_get_data_addr` | `Surface.set_at(...)`, `Surface.fill(color)` sobre una imagen fuera de pantalla | Escribir píxeles en el buffer de una imagen |
| `mlx_put_image_to_window` | `screen.blit(image, (x, y))` | Dibujar una imagen en una posición |
| `mlx_png_file_to_image` / `mlx_xpm_file_to_image` | `pygame.image.load(path)` | Solo archivos PNG |
| `mlx_png_file_to_image` (la imagen que devuelve está en el formato de imagen de MLX) | `Surface.convert_alpha()` justo después de `load` | Solo al cargar, ver abajo |
| `mlx_string_put` | `pygame.font.Font(None, SIZE).render(text, False, color)` + `blit` | Una fuente incorporada, un tamaño fijo, sin antialiasing |
| `mlx_key_hook` / `mlx_hook` (KeyPress, KeyRelease) | `pygame.event.get()` → `KEYDOWN`, `KEYUP` | |
| Códigos de tecla de `mlx_key_hook` (keysyms) | `pygame.K_UP`, `pygame.K_DOWN`, `pygame.K_LEFT`, `pygame.K_RIGHT`, `pygame.K_RETURN`, `pygame.K_KP_ENTER`, `pygame.K_ESCAPE`, `pygame.K_BACKSPACE`; letras, números y espacio por su código, `ord("a")` … `ord("z")`, `ord("0")` … `ord("9")`, `ord(" ")` | Solo las teclas que usa el juego. El código de una letra, un número o el espacio es su código ASCII en pygame y en los keysyms X11 de MLX. `event.unicode` no se usa: MLX no tiene equivalente |
| Objetos de evento que devuelve el bucle | `pygame.event.Event` | Tipo de los eventos leídos con `event.get` |
| `mlx_hook` (DestroyNotify, la cruz de la ventana) | `pygame.event.get()` → `QUIT` | |
| `mlx_loop_hook` + `mlx_loop` / `mlx_loop_exit` | Nuestro propio bucle `while` que llama a la función del frame / salir del bucle | |
| `mlx_do_sync` / `mlx_sync` | `pygame.display.flip()` | Mostrar el frame terminado |
| `mlx_get_screen_size` | `pygame.display.Info()` (`current_w`, `current_h`) | Se lee antes de abrir la ventana |
| `mlx_do_key_autorepeatoff` / `on` | `pygame.key.set_repeat()` / `set_repeat(delay, interval)` | |
| `mlx_mouse_hide` / `mlx_mouse_show` | `pygame.mouse.set_visible(False / True)` | |

#### Por qué `Surface.convert_alpha()` está permitido

No es una función de dibujo. Es la segunda mitad de cargar una imagen, y
`mlx_png_file_to_image` hace las dos mitades en una sola llamada.

- **En MiniLibX, un PNG cargado ya es una imagen lista para la ventana.**
  `mlx_png_file_to_image` no devuelve los bytes del archivo: crea una imagen
  de MLX, igual que `mlx_new_image`, la rellena con el dibujo y conserva su
  transparencia (página man de `mlx_new_image`). Las imágenes de MLX usan el
  formato de píxel que indica `mlx_get_data_addr`, `B8G8R8A8` o `A8R8G8B8`
  según el servidor gráfico (`mlx.h`).
- **pygame lo hace en dos pasos.** `pygame.image.load` mantiene el orden de
  canales del archivo (R, G, B, A). `convert_alpha()` lo pasa al orden de
  canales de la ventana (B, G, R, A en nuestra máquina) y conserva el alfa de
  cada píxel. Por tanto, `load` seguido de `convert_alpha()` es el
  equivalente de `mlx_png_file_to_image`.
- **El dibujo no cambia.** Comparamos las 59 imágenes del juego antes y
  después de la conversión: ningún píxel es distinto. Nada se escala, rota,
  mezcla ni cambia de color, y no se añade transparencia: solo se usa la que
  está guardada en el archivo PNG.
- **Por qué lo necesitamos.** Sin ello, pygame convierte cada imagen otra vez
  cada vez que se dibuja. En el nivel más grande (40x22, unas 1.800 imágenes
  por frame) un frame tardaba 29,7 ms, demasiado lento para 60 frames por
  segundo. Convertir una sola vez, al cargar la imagen, lo bajó a 4,3 ms
  (medido con el driver de vídeo dummy de SDL).

Se usa en un único sitio, `load_image` en
`pacman/ui/backend/pygame_backend.py`, una vez por imagen. Esto no permite
`Surface.set_alpha` ni los flags de mezcla, que cambian cómo se mezcla una
imagen con lo que tiene detrás y siguen prohibidos.

### No permitido: funciones de pygame sin equivalente en MLX

| Función de pygame | Por qué no | Qué hacemos en su lugar |
|---|---|---|
| `pygame.mixer` (sonido, música) | MLX no tiene audio | El juego no tiene sonido |
| `pygame.draw` (líneas, rectángulos, círculos…) | MLX solo dibuja píxeles sueltos | Sprites (imágenes), o píxeles escritos en una imagen |
| `pygame.transform` (escalar, rotar, voltear) | MLX no transforma imágenes | Un archivo de sprite por dirección y tamaño, preparado de antemano |
| `pygame.font.SysFont`, archivos TTF, varios tamaños de fuente | `mlx_string_put` tiene una fuente y un tamaño | La fuente por defecto en un solo tamaño, o una fuente bitmap hecha de imágenes |
| `Surface.set_alpha`, flags de mezcla | MLX no mezcla | Solo la transparencia guardada en los archivos PNG |
| `pygame.sprite`, `pygame.mask`, colisiones con `pygame.Rect` | No forman parte de MLX | Nuestro propio código: movimiento y colisiones sobre la cuadrícula del laberinto |
| `pygame.time` (`Clock`, `wait`, temporizadores) | MLX no tiene temporizador | `time.monotonic()` / `time.sleep()` de la librería estándar de Python |
| `pygame.joystick`, `pygame.camera`, `pygame.scrap`… | No forman parte de MLX | Solo teclado |

### Volver a MLX

Todo el dibujo pasa por la interfaz `Renderer`. Pasarse a MLX significa
escribir `pacman/ui/backend/mlx_backend.py` con los mismos métodos e
instalarlo con `uv sync --extra mlx`; el resto del juego no cambia.

## Implementación

Python 3.10+ con pygame. El código tiene type hints en todas partes,
docstrings en estilo Google, y pasa `flake8` y `mypy`.

**Bucle del juego.** Las reglas siempre avanzan en pasos de 1/60 de segundo
(`pacman/ui/game_loop.py`). El tiempo de cada frame se acumula y se gasta en
pasos completos, y después la pantalla se dibuja una vez, así la velocidad
del juego no depende de lo rápido que dibuje el ordenador. Un frame muy largo
se recorta, para que nadie salte a través de una pared o de un fantasma
después de que la ventana se congele.

**Movimiento.** El jugador y los fantasmas se mueven por la cuadrícula del
laberinto, del centro de una celda al centro de la siguiente (`GridMover`).
Una dirección pedida un poco antes de una esquina se recuerda y se toma en la
siguiente apertura, y pedir la dirección contraria da media vuelta al
momento. Las paredes se comprueban en la cuadrícula, no en los píxeles.

**Fantasmas.** Cada vez que un fantasma empieza un paso, elige la celda
vecina que está más cerca de su objetivo, sin dar media vuelta salvo que esté
en un callejón sin salida. Lo único que cambia entre los cuatro fantasmas es
el objetivo, que da una *estrategia de persecución* propia (ver
*Fantasmas*). Mientras es comestible, el fantasma elige en cambio la celda
más alejada del jugador.

**Colisiones.** El jugador y un fantasma se tocan cuando sus centros están a
menos de media celda.

**Entre las reglas y la pantalla.** La pantalla nunca cambia el estado del
juego por su cuenta. Envía la dirección a `Session.update`, que devuelve
*eventos* (pacgum comido, vida perdida, nivel superado...), y dibuja un
*snapshot*, una copia de solo lectura del estado. Por eso todas las reglas se
pueden probar sin abrir una ventana.

**Pantallas.** Cada pantalla (menú, partida, pausa, introducir nombre,
mensaje, error) es una *escena*, y una pequeña máquina de estados
(`SceneManager`) guarda la actual.

**Errores.** Cada capa lanza su propia excepción, todas hijas de
`PacmanError`. El punto de entrada las imprime en una línea. Un error
inesperado dentro de una pantalla se registra en el log y se muestra en una
pantalla de error.

**Tests.** `make test` ejecuta la batería de pytest. La librería gráfica se
sustituye por un renderer falso, y algunos tests comprueban la propia
arquitectura: por ejemplo, fallan si pygame se importa fuera de su adaptador
o si se usa una función sin equivalente en MLX. GitHub Actions ejecuta el
lint y los tests en cada pull request.

## Arquitectura general del software

Una arquitectura en capas. Cada capa solo importa las que están por debajo:

```mermaid
flowchart TD
    main["pac-man.py<br/>punto de entrada"] --> ui
    ui["ui<br/>pantallas, dibujo, teclado"] --> game
    game["game<br/>reglas, fantasmas, puntuación"] --> maze
    ui --> config
    ui --> highscore
    ui --> maze
    game --> config["config<br/>cargar y validar"]
    maze["maze<br/>tablero y adaptador del generador"] --> shared
    highscore["highscore<br/>top 10 y su archivo"] --> shared
    config --> shared["shared<br/>Position, Direction, PacmanError"]
```

| Paquete | Contenido | Clases y módulos principales |
|---|---|---|
| `pacman/ui/` | Todo lo que el jugador ve y teclea | `GameLoop`, `SceneManager`, las escenas, `GameView`, `Renderer` |
| `pacman/game/` | Las reglas, sin gráficos | `Session`, `GridMover`, `Ghost`, `PacgumField`, `Lives`, `Score` |
| `pacman/game/ai/` | Cómo persigue cada fantasma | `DirectChase`, `AmbushChase`, `ShyChase`, `UnpredictableChase` |
| `pacman/maze/` | El laberinto de un nivel | `GridBoard`, `MazeGeneratorProvider` |
| `pacman/config/` | Los ajustes | `load_config`, `build_config`, `GameConfig` |
| `pacman/highscore/` | Las mejores puntuaciones | `ranking.py` (reglas), `store.py` (archivo) |
| `pacman/shared/` | Tipos que usan todas las capas | `Position`, `Direction`, `PacmanError` |

### Clases principales

Las dos librerías externas, pygame y el generador de laberintos, están detrás
de una interfaz (un `Protocol` de Python): el juego depende de la interfaz, y
una clase, el *adaptador*, la implementa con la librería.

```mermaid
classDiagram
    class Renderer {
        <<interface>>
    }
    class MazeProvider {
        <<interface>>
    }
    class Board {
        <<interface>>
    }
    class Scene {
        <<interface>>
    }
    class ChaseStrategy {
        <<interface>>
    }

    Renderer <|.. PygameRenderer
    MazeProvider <|.. MazeGeneratorProvider
    Board <|.. GridBoard
    MazeProvider ..> Board : construye

    GameLoop --> SceneManager
    GameLoop --> Renderer
    SceneManager --> Scene : actual
    Scene <|.. MenuScene
    Scene <|.. PlayingScene
    Scene <|.. PauseScene
    Scene <|.. NameEntryScene
    Scene <|.. MessageScene
    Scene <|.. ErrorScene

    PlayingScene --> Session
    PlayingScene --> GameView
    GameView ..> Renderer : dibuja con

    Session --> MazeProvider
    Session --> Board
    Session *-- "1" GridMover : jugador
    Session *-- "4" Ghost
    Session *-- PacgumField
    Session *-- Score
    Session *-- Lives
    Session *-- FrightenedTimer
    Session --> "4" ChaseStrategy
    Ghost *-- GridMover

    ChaseStrategy <|.. DirectChase
    ChaseStrategy <|.. AmbushChase
    ChaseStrategy <|.. ShyChase
    ChaseStrategy <|.. UnpredictableChase
```

## Gestión del proyecto

Somos dos personas y trabajamos con un tablero Kanban en GitHub Projects,
agrupando el trabajo en seis milestones: preparación, config y laberinto,
reglas del juego, gráficos y pantallas, fantasmas con highscores y cheats, y
empaquetado con documentación.

- **Una issue, una rama, una pull request.** Todos los cambios entran en
  `main` a través de una pull request, que solo se mergea cuando pasan el
  lint y los tests.
- **Primero los contratos.** Las interfaces entre las capas se escribieron
  antes que el código, para que cada uno pudiera trabajar en una parte
  distinta a la vez.
- **Decisiones por escrito.** Las decisiones de diseño se registran con las
  opciones que valoramos y el motivo de la que tomamos.
- **Reparto previsto.** Al principio repartimos el trabajo por capas.
  *jose-car*: herramientas, config, adaptador del laberinto, reglas del
  juego, fantasmas, sprites y modo cheat. *amolina*: backend de pygame, bucle
  del juego y escenas, entrada de teclado, HUD, menús, highscores, pantallas
  finales y empaquetado. Quien estaba libre cogía la siguiente tarea.

El roadmap (con el análisis de riesgos), la organización del equipo y las
decisiones están en [`docs/project-management/`](../docs/project-management/).

## Recursos

### Referencias

- [The Pac-Man Dossier](https://pacman.holenet.info/), Jamey Pittman: cómo
  funciona el juego arcade original.
- [Understanding Pac-Man ghost behavior](https://gameinternals.com/understanding-pac-man-ghost-behavior),
  Chad Birch: los objetivos de los cuatro fantasmas.
- [Fix Your Timestep!](https://gafferongames.com/post/fix_your_timestep/),
  Glenn Fiedler: el paso de tiempo fijo del bucle del juego.
- [Game Programming Patterns: State](https://gameprogrammingpatterns.com/state.html),
  Robert Nystrom: la máquina de estados de las pantallas.
- [Documentación de pygame](https://www.pygame.org/docs/).
- [`typing.Protocol` de Python](https://docs.python.org/3/library/typing.html#typing.Protocol):
  las interfaces entre las capas.
- [PEP 257](https://peps.python.org/pep-0257/) y la
  [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html):
  docstrings.
- [PyInstaller](https://pyinstaller.org/en/stable/) y el
  [manifiesto de apps de itch.io](https://itch.io/docs/itch/integrating/manifest.html):
  empaquetado.

### Cómo se ha usado la IA

Los dos trabajamos con **Claude Code** (Anthropic) como asistente de
programación durante todo el proyecto.

| Tarea | Cómo se usó la IA |
|---|---|
| Planificación | Dividir el subject en milestones e issues, y listar riesgos |
| Diseño | Comparar opciones para la arquitectura y las reglas; nosotros elegíamos, y la elección se dejaba por escrito |
| Código | Redactar código en todos los paquetes de `pacman/`, que leíamos, probábamos y cambiábamos antes de mergearlo |
| Tests | Escribir la mayoría de los tests de pytest |
| Revisión | Buscar bugs y reglas del subject incumplidas |
| Documentación | Redactar los docstrings, este README y los documentos de gestión del proyecto |
| Sprites | Manejar Adobe Illustrator para la primera versión del arte (ver abajo) |

Pedíamos al asistente que explicara cada cambio, porque tenemos que ser
capaces de explicar y modificar cualquier parte del código. Todo lo que
produjo pasó por el mismo lint, los mismos tests y las mismas pull requests
que el resto.

### Sprites del juego

Las imágenes de `assets/sprites/` son arte original para este proyecto, hecho
con un agente de IA que manejaba Adobe Illustrator a partir de
especificaciones escritas para este juego, y revisado por el equipo. Después,
el equipo rediseñó a mano el jugador, los fantasmas y los pacgums.

Cada pantalla se dibuja en tres capas: el fondo espacial
(`background.png`), una sombra, y encima el laberinto o un panel con un
relleno azul marino oscuro. Los dos paneles (`panel_small.png`,
`panel_large.png`) tienen la sombra dentro de la imagen; el laberinto cambia
de tamaño con el nivel, así que su sombra se construye con cinco piezas
(`shadow_*.png`). Las sombras son solo la transparencia guardada en los
archivos PNG, y el juego nunca escala una imagen mientras se ejecuta.

Las dos pantallas finales y la de highscores son imágenes completas del
tamaño de la ventana (`screen_*.png`), con el título ya dibujado y un marco
vacío donde el juego escribe su texto.
