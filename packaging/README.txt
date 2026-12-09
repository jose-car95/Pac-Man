PAC-MAN
=======

A Pac-Man game made with Python and pygame for the 42 school.
Linux only. No Python install is needed: everything is inside pac-man.


HOW TO RUN
----------

Unzip it in a new folder, open a terminal there and type:

    ./pac-man config.json

If it says "Permission denied", the zip lost the execution permission.
Give it back once with:

    chmod +x pac-man

The game always needs exactly one argument: a configuration file.
Errors and warnings are printed in the terminal.


CONTROLS
--------

Main menu      Up/Down or W/S    select an option
               ENTER             choose it
               ESC               quit
Game           Arrows or WASD    move Pac-Man
               ESC               pause
               1 2 3 4 5 6       cheats (see CHEAT MODE below)
Pause          Up/Down or W/S    Resume or Main menu
               ENTER             choose it
               ESC               resume
Game over /    Letters, digits,  type your name (up to 10 characters)
Victory        SPACE
               BACKSPACE         delete the last character
               ENTER             save the name and show the highscores
               ESC               back to the menu without saving
Highscores /   ENTER             back to the menu
Instructions


CHEAT MODE
----------

For testing the game. The keys work during a game:

    1  invincible: ghosts cannot take a life (press again to turn it off)
    2  skip level: clears the level at once
    3  freeze: ghosts do not move (press again to turn it off)
    4  extra life: one more life each time
    5  fast: the player moves faster (press again to turn it off)
    6  through walls: the player ignores the walls (press again to turn
       it off)

The top of the window shows the cheats that are on. A game that used any
cheat is not saved in the highscores, but its end screen is shown.


GOAL
----

Eat every pacgum of the maze to go to the next level. Ghosts take a life
when they touch you, and so does the clock when the level time runs out
(the level starts again). A super-pacgum makes the ghosts edible for a few
seconds. Clear every level before you run out of lives.


CONFIGURATION (config.json)
---------------------------

Edit config.json with any text editor. Lines starting with # are comments.
A missing or wrong value is replaced by its default and a warning is
printed; the game still starts.

highscore_filename        file of the highscores    default highscores.json
lives                     1 to 1000                 default 3
points_per_pacgum         1 to 1000                 default 10
points_per_super_pacgum   1 to 1000                 default 50
points_per_ghost          1 to 1000                 default 200
seed                      1 to 1000000              default 42
                          (maze of the first level; the next ones are
                          random and their seed is printed in the terminal)
level_max_time            seconds, 10 to 1000       default 240
frightened_time           seconds, 1 to 60          default 8
ghost_respawn_time        seconds, 1 to 60          default 5
pacgum                    pacgums per maze, 1 to 1000 (optional)
levels                    list of {"width": 14-40, "height": 10-22}

The highscores (top 10) are saved in highscores.json, in the folder the
game is run from.
