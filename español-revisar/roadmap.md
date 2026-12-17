# Roadmap

Trabajamos con un tablero Kanban en GitHub Projects (Backlog → Ready → In
progress → In review → Done) y seis milestones, sin sprints
(decisión D-006). No había fecha límite externa, así que no se planificaron
fechas de fin: lo que planificamos fue el **orden** de los milestones y el
**reparto de las tareas**. Esta página muestra ese plan, lo que pasó de
verdad y los riesgos que vigilamos.

## Cronología

El proyecto empezó el 2026-11-11. Cada barra va desde la primera hasta la
última issue cerrada del milestone.

```mermaid
gantt
    title Milestones (fechas reales)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    M0 Arranque                         :done, m0, 2026-11-11, 2026-11-12
    M1 Config y laberinto               :done, m1, 2026-11-12, 2026-11-18
    M2 Lógica del juego                 :done, m2, 2026-11-18, 2026-11-23
    M4 Fantasmas, highscores, cheats    :done, m4, 2026-11-23, 2026-12-09
    M3 Renderizado y escenas            :done, m3, 2026-11-24, 2026-12-10
    M5 Empaquetado y documentación      :active, m5, 2026-12-09, 2026-12-12
```

| Milestone | Objetivo | Orden previsto | Terminado | Notas |
|---|---|---|---|---|
| M0 Arranque | Repositorio, herramientas, contratos entre capas | 1 | 2026-11-12 | |
| M1 Config y laberinto | Cargador de config, adaptador del laberinto, Board, tests | 2 | 2026-11-18 | La prueba de empaquetado se hizo aquí, como estaba previsto, para probar pronto la parte más arriesgada |
| M2 Lógica del juego | Reglas jugables sin gráficos, con todos los tests | 3 | 2026-11-23 | |
| M3 Renderizado y escenas | Backend de pygame, bucle del juego, menús, HUD, pausa | 4 | 2026-12-10 | El trabajo principal se terminó el 2026-12-02; el pulido visual (#70) vino después |
| M4 Fantasmas, highscores, cheats | IA de los fantasmas, top 10 persistente, modo cheat | 5 | 2026-12-09 | Los fantasmas se hicieron antes que M3: solo necesitan la capa del juego |
| M5 Empaquetado y documentación | Build con PyInstaller en itch.io, README, documentación del proyecto | 6 | abierto | |

**Plan frente a realidad.** El orden cambió una vez: M3 y M4 se hicieron a la
vez. Como los contratos entre las capas se escribieron primero (M0), la IA de
los fantasmas se pudo construir y probar sin ningún gráfico mientras se
hacían las pantallas.

## Tareas por milestone

Todas las issues se crearon el 2026-11-12, al principio del proyecto, y cada
una recibió la label `owner:jose` u `owner:abel` con su **responsable
previsto**: el reparto inicial del trabajo, por capas (ver
[team.md](team.md)). Las issues añadidas después recibieron su responsable al
crearse.

### M0 Arranque

| Issue | Tarea | Responsable inicial | Cerrada |
|---|---|---|---|
| #2 | Simplificar la plantilla de PR y terminar el script de configuración de GitHub | José | 2026-11-12 |
| #3 | Definir los contratos entre las capas | José | 2026-11-12 |
| #30 | Aceptar la decisión D-004 y nombrar a los responsables de las tareas | José | 2026-11-12 |
| #32 | Cambiar la librería gráfica a pygame | José | 2026-11-12 |
| #35 | Añadir los PDF del subject y los ajustes de VS Code | José | 2026-11-12 |

### M1 Config y laberinto

| Issue | Tarea | Responsable inicial | Cerrada |
|---|---|---|---|
| #4 | Cargar el archivo de config JSON con comentarios | José | 2026-11-13 |
| #5 | Validar los valores con valores por defecto y recorte a los límites | José | 2026-11-17 |
| #6 | Modelo Board | José | 2026-11-17 |
| #7 | Adaptador para el paquete mazegenerator asignado | José | 2026-11-17 |
| #8 | Prueba de empaquetado: ventana vacía de pygame en itch.io | Abel | 2026-11-18 |
| #9 | Ejecutar el workflow de CI en cada pull request | José | 2026-11-17 |
| #40 | Registrar las decisiones de config (D-013 a D-016) | José | 2026-11-17 |

### M2 Lógica del juego

| Issue | Tarea | Responsable inicial | Cerrada |
|---|---|---|---|
| #10 | Movimiento del jugador | José | 2026-11-18 |
| #11 | Pacgums, super-pacgums y puntuación | José | 2026-11-19 |
| #12 | Vidas y colisiones | José | 2026-11-20 |
| #13 | Sesión de juego y flujo de niveles | José | 2026-11-23 |

### M3 Renderizado y escenas

| Issue | Tarea | Responsable inicial | Cerrada |
|---|---|---|---|
| #14 | Adaptador del renderer de pygame | Abel | 2026-11-24 |
| #15 | Bucle del juego y gestor de escenas | Abel | 2026-11-25 |
| #16 | Entrada de teclado | Abel | 2026-12-01 |
| #17 | Dibujar el laberinto, las entidades y el HUD | Abel | 2026-11-26 |
| #18 | Menú principal, instrucciones y pantalla de pausa | Abel | 2026-12-02 |
| #19 | Sprites y fuentes | José | 2026-11-25 |
| #70 | Pulido visual de los menús | Abel | 2026-12-10 |

### M4 Fantasmas, highscores, cheats

| Issue | Tarea | Responsable inicial | Cerrada |
|---|---|---|---|
| #20 | Estados y movimiento de los fantasmas | José | 2026-11-23 |
| #21 | Una estrategia de persecución por fantasma | José | 2026-11-23 |
| #22 | Top 10 persistente | Abel | 2026-12-04 |
| #23 | Pantallas de game over, victoria, nombre y highscores | Abel | 2026-12-09 |
| #24 | Modo cheat | José | 2026-12-09 |

### M5 Empaquetado y documentación

| Issue | Tarea | Responsable inicial | Cerrada |
|---|---|---|---|
| #25 | Spec de PyInstaller y script de build | Abel | 2026-12-09 |
| #26 | Publicar el juego en itch.io | Abel | 2026-12-11 |
| #27 | Completar el README | Los dos | 2026-12-10 |
| #28 | Evidencias de la gestión del proyecto | Los dos | abierta |
| #79 | Limpiar referencias y simplificar antes de la defensa | Abel | abierta |

### Añadidas durante el proyecto

| Issue | Tarea | Responsable inicial | Cerrada |
|---|---|---|---|
| #54 | Mover los tipos de valor y las funciones auxiliares a su sitio | José | 2026-11-25 |
| #58 | Curva de dificultad y tiempo por nivel | José | 2026-11-26 |
| #60 | Cambiar el estilo de los sprites del juego | José | 2026-11-30 |
| #64 | Laberintos aleatorios a partir del primer nivel | José | 2026-12-09 |
| #74 | Celdas del laberinto más grandes | José | 2026-12-10 |

## Riesgos

Los riesgos que identificamos al principio y lo que pasó con ellos.
Probabilidad e impacto: Bajo / Medio / Alto.

| ID | Riesgo | Prob. | Impacto | Mitigación | Resultado |
|---|---|---|---|---|---|
| R-01 | Falla el empaquetado con PyInstaller para itch.io | Bajo | Alto | Prueba temprana en M1: una ventana vacía de pygame empaquetada y subida a itch.io (#8) | La prueba funcionó el 2026-11-18; el build real (#25) y su subida (#26) siguieron la misma receta. Instalado desde itch.io (app de itch y zip del navegador) arranca y se juega en un Linux de desarrollo (2026-12-11); falta comprobarlo en los ordenadores de la escuela |
| R-02 | El generador de laberintos asignado se comporta mal (tamaños diminutos, patrón "42", `random` global) | Alto | Medio | Un adaptador que valida cada laberinto y reintenta con la siguiente semilla (D-004, D-018); nuestro código nunca usa el `random` global | Controlado: el juego nunca recibe un laberinto inválido |
| R-03 | Una versión nueva del generador cambia su interfaz | Bajo | Medio | Solo un módulo lo importa; sus tests fallan enseguida si la interfaz cambia | No ocurrió |
| R-04 | Usar una función de pygame sin equivalente en MLX | Medio | Alto | Tabla de funciones permitidas en el README; solo `pacman/ui/backend/` importa pygame; checklist de revisión; tests | Controlado: las imágenes se preparan antes del juego, nunca se escalan mientras se ejecuta |
| R-05 | Al jugador le llega un traceback durante la defensa | Medio | Alto | Errores propios por capa, un `try/except` global en el punto de entrada y una pantalla de error | Controlado, con tests para configs y archivos erróneos |
| R-06 | Uno de los dos no sabe explicar parte del código (recode) | Medio | Alto | Cada cambio explicado en su pull request; docstrings en todas partes | En curso hasta la defensa |
| R-07 | Sprites o fuentes con copyright en una plataforma pública | Bajo | Medio | Sprites propios y la fuente por defecto de pygame | Controlado |
