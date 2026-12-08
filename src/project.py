"""
This is the main file that will be executed to run the game

Users should be able to launch the game using python ./main.py when in the folder to launch game
"""
import pygame
import random
import json
import os

from collections import deque


#Some notes: It will be easier to think of the game as cells which are groups of pixels for movement reasons 
CELL_SIZE = 40
SPEEDS = {"Slow": 8, "Normal": 10, "Fast": 15}

#Highscore file to pull from json
HIGHSCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscores.json")

#Asset Directory to pull in assets for the game
THEMES = ["Western", "Space", "Jungle"]
ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


class Python:
    """
    So for our python right now we need to consider some things for movement and gameplay
    1. the position of our player on the board using x and y
    2. The size of our python (Later we will need to address length)
    3. the direction of our character. with drawing direcition we have +/- x and +/- y to do n,s,w,e
    4. Just a color of our character that we will draw

        Intuition:
        Kind of like with rain, we can use an array structure to keep track of all the coordinates
        of our python's segements. However, we can utilize a deque to have a better control of the head / tail of the
        python since we can add left and pop right.

        So with this implementation, as the snake moves, we can add components to the left side
        and pop out from the right for older pieces being written off. 

        Some more thoughts.
        If we think of a long python moving in the game, there are only really 2 things
        constantly updating, the head and the tail. So as the snake moves, it essentially needs to keep track of kind of 3 things.
        1. Where will the new head be located.
        2. The tail will need to be popped for every move essentially because the middle is "not moving"
            *which is why the deque is helpful because when we pop out the old tail, we know where the new tail is (at the end of our list)
        3. We will also need to think of when our snake grows. If our snake grows, we add in a new tail which essentially would
        prevent a pop.

    """
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        self.direction = (1,0)
        self.next_direction = (1,0) #variable to q next move. Serves as a check to prevent user from moving in opposite direction into itself.
        self.color = (0, 200, 0)

        self.body = deque([(x,y), (x-1,y), (x-2,y)]) #initialize the body deque which will hold coordinates for all of the python's segments.
        self.growing_num = 0 #so depending on how many targets we are eating before the update happens, we want to keep track of how many we need to add


    """
    What are some functions needed for the game / pygame?
    1. We will need a function to handle moving the character using pygame event handles
    2. We will need a function to draw the character for pygame reasons
    3. We will need a function to modify the x and y using direction and game speed
    """

    def key_movement(self,key):
        #Can use a dictionary to store the key event and the direction associated with it
        directions_map = {
            pygame.K_UP: (0,-1),
            pygame.K_DOWN: (0,1),
            pygame.K_LEFT: (-1,0),
            pygame.K_RIGHT: (1,0)
        }

        #Then we can check if the key press is in the dictionary to then modify the python's direction
        if key in directions_map:
            new_direction = directions_map[key]
            dx, dy = self.direction
            if new_direction != (-dx, -dy):
                self.next_direction = new_direction

    #Function for updating the x and y based on our direction property
    def move(self):
        self.direction = self.next_direction
        dx, dy = self.direction
        self.x += dx
        self.y += dy

        self.body.appendleft((self.x, self.y)) #we need to add in our new head

        #we will then need to pop out the tail unless we have any growing counters we need to address from eating a target
        if self.growing_num > 0:
            self.growing_num -= 1
        else:
            self.body.pop() #if we don't have any additions, we will pop out the tail.

    #Helper function to let python know when we eat a target
    def grow(self):
        self.growing_num += 1


    #Hit condtionals
    def hit_self(self): 
        #Check if there are 2 instances of the same coords, that means we have collided with ourselves
        return self.body.count((self.x, self.y)) > 1
        
    def hit_wall(self, grid_cols, grid_rows):
        return self.x <= 0 or self.x >= grid_cols - 1 or self.y <= 0 or self.y >= grid_rows - 1


    def draw(self, surface):
        #Now we will need to draw for every entry in the body
        for (x,y) in self.body:
            rect = pygame.Rect(x * self.size, y * self.size, self.size, self.size)
            pygame.draw.rect(surface, self.color, rect)

class Target:
    """
    Some notes:
    A target will need an x,y position, size (cell), color, and where it can spawn (if we are using cells that means you can image there are rows and columns)
    
    As for functions, for now we will handle respawn and drawing it 
    """
    def __init__(self, size, cols, rows, sprite=None):
        self.size = size
        self.x = 0 #So for x and y, this will basically be determined by which row and column it is if we imagine the game to be a grid
        self.y = 0
        self.rows = rows
        self.cols = cols
        self.color = (200,0,0)
        self.sprite = sprite #Store the sprite image to render target if there is one

    def respawn(self, player): #here targets will respawn at a random location that is not == to where the player is
        while True:
            x = random.randint(1, self.cols - 2)
            y = random.randint(1, self.rows - 2)
            if (x,y) not in player.body:
                self.x, self.y = x,y
                return
            #so if it is == we will pick a new x and y to position it
    
    def draw(self, surface): #TODO at some point we want to import an asset to use instead of using a rectangle
        if self.sprite:
            surface.blit(self.sprite, (self.x * self.size, self.y * self.size))
        else:
            rect = pygame.Rect(self.x * self.size, self.y * self.size, self.size, self.size)
            pygame.draw.rect(surface, self.color, rect)
    

def new_game(grid_cols, grid_rows, target_sprite=None):
    player = Python(x = grid_cols // 2,
                    y = grid_rows // 2,
                    size = CELL_SIZE)

    #place our first target before looping

    target = Target(CELL_SIZE, grid_cols, grid_rows, target_sprite)
    target.respawn(player)
    return player, target

def draw_walls(surface, grid_cols, grid_rows):
    color = (0, 0, 255)
    width, height = grid_cols * CELL_SIZE, grid_rows * CELL_SIZE
    pygame.draw.rect(surface, color, (0,0,width,CELL_SIZE))
    pygame.draw.rect(surface, color, (0,height-CELL_SIZE,width,CELL_SIZE))
    pygame.draw.rect(surface, color, (0,0,CELL_SIZE, height))
    pygame.draw.rect(surface, color, (width-CELL_SIZE,0,CELL_SIZE,height))

MAX_SCORES = 5

#Function for handling the high scores and adding to it
def add_score(highscores, speed, goal, time):
    scores = highscores[speed][goal]
    scores.append(time)
    scores.sort()
    del scores[MAX_SCORES:]
    save_scores(highscores)

#Load in scores into the goal dictionary based on a json file
def load_scores(speeds, goals):
    highscores = {speed: {goal: [] for goal in goals} for speed in speeds}
    try:
        with open(HIGHSCORE_FILE) as fp:
            scores = json.load(fp)
        for speed, goal_scores in scores.items():
            for key, times in goal_scores.items():
                goal = int(key)
                if goal in highscores:
                    highscores[speed][goal] = times
    except (FileNotFoundError, json.JSONDecodeError):
        pass

    return highscores

#Function to load in the asset / png from the theme
def load_image(path, size):
    try:
        image = pygame.image.load(path)
        image = image.convert_alpha()
        return pygame.transform.scale(image, size)
    except (FileNotFoundError, pygame.error):
        return None

#return a dictionary of the themes where keys values are a dictionary of the background and target assets
def load_themes(screen_size):
    themes = {}
    for name in THEMES:
        folder = os.path.join(ASSET_DIR, name.lower())
        themes[name] = {
            "background": load_image(os.path.join(folder, "background.png"), screen_size),
            "target": load_image(os.path.join(folder, "target.png"), (CELL_SIZE, CELL_SIZE))
        }    

    return themes

def save_scores(highscores):
    with open(HIGHSCORE_FILE, "w") as fp:
        json.dump(highscores, fp)

if __name__ == "__main__":
    #Basic Init for pygame
    pygame.init()
    pygame.display.set_caption("Python Python Game")


    #Screen Setup
    default_res = (800,600)
    center_x = default_res[0]//2
    center_y = default_res[1]//2

    screen = pygame.display.set_mode(default_res)

    #load in theme assets
    theme_assets = load_themes(default_res)

    clock = pygame.time.Clock()

    #Now here we will make screen a grid
    grid_cols = default_res[0] // CELL_SIZE
    grid_rows = default_res[1] // CELL_SIZE

    #Initialize startup screen
    title_font = pygame.font.Font(None, 72)
    button_font = pygame.font.Font(None,40)


    #Create start button
    start_button = pygame.Rect(0, 0, 200, 50)
    start_button.center = (center_x, center_y + 190) #set position of button center pivot

    #Creating game end button
    game_end_button = pygame.Rect(0, 0, 200, 50)
    game_end_button.center = (center_x, center_y + 50)

    #Create Overlay for game end button
    game_end_overlay = pygame.Surface(default_res, pygame.SRCALPHA)
    game_end_overlay.fill((0,0,0,150))

    #Arrows for target select
    goal_left_button = pygame.Rect(0,0,50,50)
    goal_left_button.center = (center_x - 80, 300)
    goal_right_button = pygame.Rect(0,0,50,50)
    goal_right_button.center = (center_x + 80, 300)


    #High Score Button 
    highscore_button = pygame.Rect(0,0,200,50)
    highscore_button.center =  (center_x, center_y + 250)

    #Back Button to leave highscore page
    back_button = pygame.Rect(0,0,200,50)
    back_button.center = (center_x, default_res[1] - 60)

    #Speed setup
    speed_names = list(SPEEDS)
    speed_index = 1
    speed_left_button = pygame.Rect(0,0,50,50)
    speed_left_button.center = (center_x-100, 200)
    speed_right_button = pygame.Rect(0,0,50,50)
    speed_right_button.center = (center_x+100, 200)


    #Theme Button Selector Setup
    theme_index = 0 #like how we have with speed we need an index to know which theme we are on. Using 0 because we start at beginning rather than middle
    theme_left_button = pygame.Rect(0,0,50,50)
    theme_left_button.center = (center_x-100, 400)
    theme_right_button = pygame.Rect(0,0,50,50)
    theme_right_button.center = (center_x+100, 400)



    #now we need a state for start screen and playing essentially
    state = "menu"

    #Setting to none because game loop checks for some player and target where the initalization is moved to a function
    player = None
    target = None

    current_speed = "Normal" #Default speed

    current_goal = 0
    targets_eaten = 0

    current_theme = THEMES[0] #Default Theme

    start_time = 0
    final_time = 0.0


    running = True

    #target goals setup
    target_goals = [3, 10, 15]
    goal_index = 0 #index for which goal target will be used 0 is the first one

    #high scores dictionary
    highscores = load_scores(speed_names, target_goals)


    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # ============= Game States =======================
            #Menu State
            elif state == "menu":
                #logic to start game
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if start_button.collidepoint(event.pos): #so here we check if the click matches the collision of the button
                        current_theme = THEMES[theme_index]
                        player, target = new_game(grid_cols, grid_rows, theme_assets[current_theme]["target"] )
                        current_speed = speed_names[speed_index]
                        current_goal = target_goals[goal_index]
                        targets_eaten = 0
                        start_time = pygame.time.get_ticks()
                        state = "playing"
                    #logic for pressing arrows to increment / decrement target goals
                    elif goal_left_button.collidepoint(event.pos):
                        goal_index = (goal_index - 1) % len(target_goals)
                    elif goal_right_button.collidepoint(event.pos):
                        goal_index = (goal_index + 1) % len(target_goals)
                    elif highscore_button.collidepoint(event.pos):
                        hs_speed_index = speed_index #use the menu's speed type to open that menu type by design for QOL
                        state = "highscores"
                    elif speed_left_button.collidepoint(event.pos):
                        speed_index = (speed_index-1) % len(speed_names)
                    elif speed_right_button.collidepoint(event.pos):
                        speed_index = (speed_index+1) % len(speed_names)
                    elif theme_left_button.collidepoint(event.pos):
                        theme_index = (theme_index-1) % len(THEMES)
                    elif theme_right_button.collidepoint(event.pos):
                        theme_index = (theme_index+1) % len(THEMES)

                    

            #Playing state
            elif state == "playing":
                if event.type == pygame.KEYDOWN: #check for keypress
                    player.key_movement(event.key)

            #Game over / won state 
            elif state in ("game_over", "won"):
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if game_end_button.collidepoint(event.pos):
                        state = "menu"

            #Menu State
            elif state == "highscores":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if back_button.collidepoint(event.pos):
                        state = "menu"
                    elif highscore_left_button.collidepoint(event.pos):
                        highscore_speed_index = (highscore_speed_index - 1) % len(speed_names)
                    elif highscore_right_button.collidepoint(event.pos):
                        highscore_speed_index = (highscore_speed_index + 1) % len(speed_names)


                    
        # ================= UPDATE  SECTION ==============
        #Separating update and drawing since we have another state now and we only want to move our char when playing
        if state == "playing":
                    #Update the player position
                    player.move()
    
                    #check for when a player and target match x and y and need to remove
                    
                    if player.hit_self() or player.hit_wall(grid_cols, grid_rows):
                        state = "game_over"
                    elif (player.x, player.y) == (target.x, target.y):
                        player.grow()
                        targets_eaten += 1
                        #If eating the target meets the goal, change game status
                        if targets_eaten >= current_goal:
                            final_time = (pygame.time.get_ticks() - start_time) / 1000
                            add_score(highscores, current_speed, current_goal, final_time)
                            state = "won"
                        else:
                            target.respawn(player)

        # ================ DRAWING SECTION =========
        screen.fill((0,0,0))

        if state == "menu":
            title = title_font.render("Python Python Game", True, (0,200,0))
            screen.blit(title, title.get_rect(center=(center_x, 90)))

            pygame.draw.rect(screen, (0,180,0), start_button, border_radius=8)

            label = button_font.render("Start Game", True, (255,255,255))
            screen.blit(label, label.get_rect(center=start_button.center))

            goal_label = button_font.render(f"Target Goal", True, (255,255,255))
            screen.blit(goal_label, goal_label.get_rect(center=(center_x, 250)))

            #Arrow buttons Drawn
            #left arrow
            pygame.draw.rect(screen, (0,180,0), goal_left_button, border_radius=8)
            goal_left_arrow = button_font.render("<", True, (255,255,255))
            screen.blit(goal_left_arrow, goal_left_arrow.get_rect(center=goal_left_button.center))

            #right arrow
            pygame.draw.rect(screen, (0,180,0), goal_right_button, border_radius=8)
            goal_right_arrow = button_font.render(">", True, (255,255,255))
            screen.blit(goal_right_arrow, goal_right_arrow.get_rect(center=goal_right_button.center))

            #Number Target Goal
            goal_num = button_font.render(str(target_goals[goal_index]), True, (255,255,255))
            screen.blit(goal_num, goal_num.get_rect(center=(center_x, 300)))

            #Highscores Button and text
            pygame.draw.rect(screen, (0,180,0), highscore_button, border_radius=8)
            highscore_label = button_font.render("Highscores", True, (255,255,255))
            screen.blit(highscore_label, highscore_label.get_rect(center= highscore_button.center))

            #Speed buttons and text
            #Left Button
            pygame.draw.rect(screen, (0,180,0), speed_left_button, border_radius=8)
            speed_left_arrow = button_font.render("<", True, (255,255,255))
            screen.blit(speed_left_arrow, speed_left_arrow.get_rect(center=speed_left_button.center))

            #Right Button
            pygame.draw.rect(screen, (0,180,0), speed_right_button, border_radius=8)
            speed_right_arrow = button_font.render(">", True, (255,255,255))
            screen.blit(speed_right_arrow, speed_right_arrow.get_rect(center=speed_right_button.center))

            #Speed Label
            speed_label = button_font.render("Speed", True, (255,255,255))
            screen.blit(speed_label, speed_label.get_rect(center=(center_x, 150)))
            speed_text = button_font.render(speed_names[speed_index], True, (255,255,255))
            screen.blit(speed_text, speed_text.get_rect(center=(center_x, 200)))

            #Highscore Page Speed Switcher Buttons and Index
            highscore_speed_index = 1 #1 because our default is normal
            highscore_left_button = pygame.Rect(0,0,50,50)
            highscore_left_button.center = (center_x-120, 130)
            highscore_right_button = pygame.Rect(0,0,50,50)
            highscore_right_button.center = (center_x+120,130)

            #Theme label and text 
            theme_label = button_font.render("Theme", True, (255,255,255))
            screen.blit(theme_label, theme_label.get_rect(center=(center_x, 360)))
            theme_text = button_font.render(THEMES[theme_index], True, (255,255,255))
            screen.blit(theme_text, theme_text.get_rect(center=(center_x, 400)))

            #Theme arrows
            #Left Button
            pygame.draw.rect(screen, (0,180,0), theme_left_button, border_radius=8)
            theme_left_arrow = button_font.render("<", True, (255,255,255))
            screen.blit(theme_left_arrow, theme_left_arrow.get_rect(center=theme_left_button.center))

            #Right Button
            pygame.draw.rect(screen, (0,180,0), theme_right_button, border_radius=8)
            theme_right_arrow = button_font.render(">", True, (255,255,255))
            screen.blit(theme_right_arrow, theme_right_arrow.get_rect(center=theme_right_button.center))
            
            
           
            
        elif state in ("game_over", "won"): #draw in both playing and game over states
            background = theme_assets[current_theme]["background"]
            if background:
                screen.blit(background, (0,0))

            draw_walls(screen, grid_cols,grid_rows)
            target.draw(screen) #draw target on screen too
            player.draw(screen) #draw player on the screen surface

            progress = button_font.render(f"{targets_eaten} / {current_goal}", True, (255,255,255))
            screen.blit(progress, (20, 20))

            timer_text = button_font.render(f"{final_time:.2f}s", True, (255,255,255))
            screen.blit(timer_text, (360,20))
            
            #draw the game over overlay and button (will be replaced later with high score board)
            screen.blit(game_end_overlay, (0,0))
            if state == "game_over":
                message = "Game Over"
                color = (220, 50, 50)
            else:
                message = "You Win!"
                color = (0,200,0)
            
            text = title_font.render(message, True, color)
            screen.blit(text, text.get_rect(center=(center_x, center_y-50)))

            if state == "won" and highscores[current_speed][current_goal][0] == final_time:
                best_text = button_font.render("New Best!", True, (255, 200, 0))
                screen.blit(best_text, best_text.get_rect(center=(center_x, center_y-110)))
            
            pygame.draw.rect(screen, (0,180,0), game_end_button, border_radius=8)
            label = button_font.render("Main Menu", True, (255,255,255))
            screen.blit(label, label.get_rect(center=game_end_button.center))

        elif state == "playing":
            background = theme_assets[current_theme]["background"]
            if background:
                screen.blit(background, (0,0))
            draw_walls(screen, grid_cols,grid_rows)
            target.draw(screen) #draw target on screen too
            player.draw(screen) #draw player on the screen surface
            
            progress = button_font.render(f"{targets_eaten} / {current_goal}", True, (255,255,255))
            screen.blit(progress, (20, 20))

            elapsed = (pygame.time.get_ticks() - start_time) / 1000
            timer_text = button_font.render(f"{elapsed:.2f}s", True, (255,255,255))
            screen.blit(timer_text, (360,20))

        elif state == "highscores":
            title = title_font.render("Highscores", True, (0,200,0))
            screen.blit(title, title.get_rect(center=(center_x, 70)))

            #Speed Switcher Buttons and Label
            highscore_speed = speed_names[highscore_speed_index]
            highscore_speed_text = button_font.render(highscore_speed, True, (255,255,255))
            screen.blit(highscore_speed_text, highscore_speed_text.get_rect(center=(center_x,130)))

            pygame.draw.rect(screen, (0,180,0), highscore_left_button, border_radius=8)
            highscore_left_arrow = button_font.render("<", True, (255,255,255))
            screen.blit(highscore_left_arrow, highscore_left_arrow.get_rect(center=highscore_left_button.center))
            
            pygame.draw.rect(screen, (0,180,0), highscore_right_button, border_radius=8)
            highscore_right_arrow = button_font.render(">", True, (255,255,255))
            screen.blit(highscore_right_arrow, highscore_right_arrow.get_rect(center=highscore_right_button.center))

            #Here we want to loop thorugh our target goals dictionary to show all the scores
            for index, goal in enumerate(target_goals):
                x = default_res[0] * (index+1) // (len(target_goals) + 1)
                
                #This is essentially the headers for goals so 10 15 20
                header = button_font.render(f"{goal} Targets", True, (255,215,0))
                screen.blit(header, header.get_rect(center=(x,200)))

                times = highscores[highscore_speed][goal]

                for rank in range(MAX_SCORES):
                    if rank < len(times):
                        line = f"{rank + 1}. {times[rank]:.2f}s"
                    else: #if the length of times stored is less than the max scores shown then output ---
                        line = f"{rank+1}. ---"
                    text = button_font.render(line,True,(255,255,255))

                    screen.blit(text, text.get_rect(center=(x,250+rank*45))) #so depending on the rank, we will go down the y 
                
            pygame.draw.rect(screen, (0,180,0), back_button, border_radius=8)
            back_label = button_font.render("Back", True, (255,255,255))
            screen.blit(back_label, back_label.get_rect(center=back_button.center))

        pygame.display.flip() #show the new screen drawn behind scene

        if state == "playing":
            clock.tick(SPEEDS[current_speed])
        else:
            clock.tick(60) #standard 60fps for non gameplay and we can separate between this and playing

        #TODO: Maybe here later I can have inital game setup for screen on first loop

        
    
    pygame.quit()


    