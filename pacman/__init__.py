"""Pac-Man game package.

Layers (a layer may only import the ones listed after it):
ui -> game -> maze, config, highscore -> shared.

Every layer may import ``shared``; ``shared`` imports nothing else.
"""
