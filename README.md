# PFDA2305 Final Project Fall 2026 Created by Calvin Van

## Project Title: Python Python Game

### Video URL
https://youtu.be/e5FnbHt_Y20

### Github URL 
https://github.com/CalvinVan/PFDA2305_Final_Project


### Project Description
The repository contains a pygame-ce made game that recreates the game of Snake. The game brings in new featuers such as allowing the player to configure the game in ways like setting the theme from predetermined options, predetermined target goals to reach to beat the game rather than having to fill in the entire map, a highscore page that shows the quickest times done by previous plays, and setting the snake speed!

### What is in the repo?
All of the code can be found in project.py. It contains the player controlled python class implementation, the spawned targets class implementation, helper functions to setup the game and retrieve assets, and the main function that hosts the typical game loop. In addition to project.py, the assets directory contains the assets brought in to serve as the background and target sprites for the game themes.

### Design Considerations
As of now, the game has hard coded configurations / possible settings in arrays. However, they are easy to expand on since it is stored in either arrays / dictionaries so adding your very own theme / speed / target goals is very easy. You can easily find them in project.py because they are stored as constants in typical coding format (all caps).

### Future Areas of Improvement
If there was something I could change about the code, it would be better modularization / developing better helper functions to implement the UI. There is a lot of repeat declaration for the arrow buttons and could have certainly used a loop to initialize the buttons rather than writing it over and over again for each pair needed for the selectors. The other thing is that I would've liked to implement a more uniquing looking snake depending on the theme alongside the borders being more pixelated rather than just a blue wall.

If I were to add more to the game, adding in music for the game and sfx + vfx for the game would have been a nice touch to make the game play loop feel more exciting and more rewarding when a player successfully consumes a target.
