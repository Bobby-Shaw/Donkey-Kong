import pygame
import random
import sqlite3
import time

# initialising pygame
pygame.init()
pygame.mixer.init()

class mario_class(pygame.sprite.Sprite):
    def __init__(self, image, x, y):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.horizontal_velocity = 0
        self.vertical_velocity = 0

        self.lives = 3
        self.able_to_climb = False
        self.climbing_ladder = False
        self.current_ladder = None
        self.row_number = 1
        self.direction = "right"
        self.jumping = False
        self.running = False
        
        # animation attributes
        self.running_left_animation_array = [mario_running_left_image_one, mario_running_left_image_two]
        self.running_right_animation_array = [mario_running_right_image_one, mario_running_right_image_two]
        self.climbing_array = [mario_climbing_one, mario_climbing_two]
        self.tick_counter = 0
        self.running_index = 0
        self.climbing_index = 0
        self.climb_animation_boolean = False


    def update(self, platform_group):
        self.gravity()
        self.rect.x += self.horizontal_velocity
        self.rect.y += self.vertical_velocity

        # platform collision detection
        hit_list = pygame.sprite.spritecollide(self, platform_group, False)
        for platform in hit_list:
            if platform.row_number == self.row_number:

                if self.climbing_ladder == True:

                    # places mario ontop of ladder
                    if platform.rect.top >= self.current_ladder.rect.bottom:
                        if self.vertical_velocity > 0:
                            self.rect.bottom = platform.rect.top
                            self.climbing_ladder = False
                            self.jumping = False
                            self.vertical_velocity = 0

                # places mario onto of platform
        
                elif self.vertical_velocity > 0:
                    self.rect.bottom = platform.rect.top
                    self.climbing_ladder = False
                    self.jumping = False
                    self.vertical_velocity = 0


    def update_animation(self):

        # counting down until next animation
        self.tick_counter += 1
        if self.tick_counter < 8:
            return  
        self.tick_counter = 0  

        # climbing animation
        if self.climbing_ladder == True and self.climb_animation_boolean == True:
            self.image = self.climbing_array[self.climbing_index]
            self.climbing_index += 1

            if self.climbing_index >= len(self.climbing_array):
                self.climbing_index = 0

        # right animation 
        elif self.direction == "right":

            # running animation
            if self.running == True and self.climbing_ladder == False:
                self.image = self.running_right_animation_array[self.running_index]
                self.running_index += 1
                
                if self.running_index >= len(self.running_right_animation_array):
                    self.running_index = 0 

            # jumping animation
            if self.jumping == True:
                self.image = mario_running_right_image_two

            # standing animation
            if self.horizontal_velocity <= 0 and self.climbing_ladder == False:
                self.image = mario_standing_right_image
                self.running = False
                self.running_index = 0  

        # left animation
        elif self.direction == "left":

            # running animation
            if self.running == True and self.climbing_ladder == False:
                self.image = self.running_left_animation_array[self.running_index]
                self.running_index += 1

                if self.running_index >= len(self.running_left_animation_array):
                    self.running_index = 0  

            # jumping animation
            if self.jumping == True:
                self.image = mario_running_left_image_two

            # standing animation
            if self.horizontal_velocity >= 0 and self.climbing_ladder == False:
                self.image = mario_standing_left_image
                self.running = False
                self.running_index = 0  


    # prevents mario falling off the map  
    def side_wall_collision(self, group):
  
        hit_list = pygame.sprite.spritecollide(self, group, False)
        for wall in hit_list:

            if self.horizontal_velocity > 0:
                self.rect.right = wall.rect.left
            
            elif self.horizontal_velocity < 0:
                self.rect.left = wall.rect.right


    # checking if mario is able to climb a ladder
    def ladder_climb_check(self, group):

        # checks collision with ladder
        ladder_hit_list = pygame.sprite.spritecollide(self, group, False)
        if len(ladder_hit_list) > 0:
            self.able_to_climb = True
            self.current_ladder = ladder_hit_list[0]

        else:
            self.able_to_climb = False
            self.current_ladder = None
            self.climbing_ladder = False

        # positions mario into centre of ladder
        if self.climbing_ladder == True:
            self.rect.x = self.current_ladder.rect.x - 5


    def climb_up(self):
        self.vertical_velocity -= 2

    def climb_down(self):
        self.vertical_velocity += 2

    def gravity(self):
        if self.climbing_ladder == False:
            self.vertical_velocity += .30

    # updates marios row number
    def row_number_update(self, group):
        
        box_hit_list = pygame.sprite.spritecollide(self, group, False)
        for box in box_hit_list:

            # checking if mario needs to be climbing in order for the row number to change
            if box.needs_climbing == True:
                if self.climbing_ladder == True:
                    # updating our row number with invisible boxes
                    # this box needs mario to be climbing in order for the row number to change
                    self.row_number = box.row_number
            else:
                # this one updates the row number with boxes that doesn't need climbing
                # for row number to be changed
                self.row_number = box.row_number

    # allowing mario to move to the left
    def move_left(self):
        self.horizontal_velocity = -3

    # allowing mario to move to the righ
    def move_right(self):
        self.horizontal_velocity = 3

    # allows mario to jump
    def jump(self):
        self.rect.y += 1.5
        platform_hit_list = pygame.sprite.spritecollide(self, platform_sprite_group, False)
        self.rect.y -= 1.5

        # If it is ok to jump, set our speed upwards
        if len(platform_hit_list) > 0 and self.row_number == platform_hit_list[0].row_number:
            self.vertical_velocity -= 7
            self.jumping = True

    # stopping movement on the horizontal component
    def stop_horizontal_movement(self):
        self.horizontal_velocity = 0

    # stopping movement on the vertical component
    def stop_vertical_movement(self):
        self.vertical_velocity = 0

    # resetting mario to start position
    def reset_position(self):
        self.rect.x = 400
        self.rect.y = 675

    # this function displays lives at the top left of the screen
    def display_lives(self):
        # renderering the font and drawing it on the screen
        text = font.render("Lives: " + str(self.lives), True, WHITE)
        screen.blit(text, (30, 30))

class barrel_class(pygame.sprite.Sprite):
    def __init__(self, image, x, y, speed):
        super().__init__()
        self.width = 25
        self.height = 25
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = speed
        self.horizontal_velocity = 0
        self.vertical_velocity = 0
        self.row_number = 6
        self.direction = "right"
        self.animation_array = [barrel_image_one, barrel_image_two, barrel_image_three, barrel_image_four]
        self.counter_tick = 0
        self.animation_index = 0

    def update(self, group):
        # Gravity
        self.gravity()

        # Move left/right
        self.rect.x += self.horizontal_velocity
        # Move up/down
        self.rect.y += self.vertical_velocity

        # Check and see if we hit anything
        block_hit_list = pygame.sprite.spritecollide(self, group, False)
        for block in block_hit_list:
            if self.vertical_velocity > 0:
                self.rect.bottom = block.rect.top
                self.lock_direction_switch = False

                # Stop our vertical movement
                self.vertical_velocity = 0

    def update_animation(self):

        self.counter_tick += 1
        if self.counter_tick < 10:
            return
        self.counter_tick = 0

        # checking if the barrel is moving to the right
        if self.direction == "right":
            # setting the image to the right facing image
            self.image = self.animation_array[self.animation_index]
            self.animation_index += 1

            if self.animation_index >= len(self.animation_array):
                self.animation_index = 0  # Loop back to the first frame

        # checking if the barrel is moving to the left
        if self.direction == "left":
            # setting the image to the left facing image
            self.animation_index -= 1
            self.image = self.animation_array[self.animation_index]

            if self.animation_index == -4:
                self.animation_index = 0  
                
    # updates the row_number that the barrel can come into contact with
    def row_number_update(self, group):

        # Looping through the side wall group to checking for collision
        box_hit_list = pygame.sprite.spritecollide(self, group, False)
        for box in box_hit_list:
            # updating our row number with invisible boxes
            self.row_number = box.row_number

    # changes the direction of the barrels
    def change_direction(self):
        if self.direction == "right":
            self.horizontal_velocity = self.speed
        elif self.direction == "left": 
            self.horizontal_velocity = -self.speed

    # checking collision with invisible walls
    def side_wall_collision(self, group):
        # Looping through the side wall group to checking for collision
        block_hit_list = pygame.sprite.spritecollide(self, group, False)
        for block in block_hit_list:

            # Reset our position based on the top/bottom of the object.
            # Checking if the barrel is on the right side of the wall
            if self.horizontal_velocity > 0:
                # preventing the barrel from going past the wall
                self.rect.right = block.rect.left
                self.direction = "left"

            # Checking if the barrel is on the left side of the wall
            elif self.horizontal_velocity < 0:
                # preventing the barrel from going past the wall
                self.direction = "right"
                self.rect.left = block.rect.right

    # removing barrel from the sprite group when called
    def kill_update(self):
        # checking the barrel has past a certain point on the screen
        if self.rect.x <= 300 and self.rect.bottom >= 720:
            # removing it from the class
            barrel_sprite_group.remove(self)

    # creating the effect of gravity
    def gravity(self):
        # checking if mario isnt falling yet
        if self.vertical_velocity == 0:
            # making mario fall at one pixel per second
            self.vertical_velocity = 1
        else:
            # increasing the fall velocity of mario
            self.vertical_velocity += .3

class princess_class(pygame.sprite.Sprite):
    def __init__(self, image, x, y):
        super().__init__()
        self.image = image
        self.rect = image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.row_number = 7

class platform_class(pygame.sprite.Sprite):
    def __init__(self, image, x, y, row_number):
        super().__init__()
        self.image = image
        self.width = 90
        self.height = 24
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.row_number = row_number

class side_wall_class(pygame.sprite.Sprite):
    def __init__(self, width, height, x, y):
        super().__init__()
        # setting attributes for this class
        self.image = pygame.Surface([width, height])
        self.image.fill((BLACK))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

class ladder_class(pygame.sprite.Sprite):
    def __init__(self, x, y, row_number, image):
        super().__init__()
        # setting all the attributes for this class
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.row_number = row_number

class row_box_class(pygame.sprite.Sprite):
    def __init__(self, x, y, row_number, needs_climbing):
        super().__init__()
        # setting all the atributes for the class
        self.width = 650
        self.height = 20
        self.image = pygame.Surface([self.width, self.height])
        self.image.fill((BLACK))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # to tell the program which platform this box belongs to
        self.row_number = row_number

        # this checks if the user needs to be climbing in order to change row number
        self.needs_climbing = needs_climbing

class hammer_class(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        # setting attributes for this class
        self.image = pygame.image.load("images/hammer.png")
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        # [x-coord, y-coord, row number]
        self.position_array = [[320, 540, 2], [600, 450, 3], [870, 650, 1]]
        self.time_left = 0
        self.start_ticks = 0
        self.rown_number = None 
        
    def set_starting_position(self):
        # setting x anf y coordinates for the hammer
        random_index = random.randint(0, len(self.position_array) - 1) 
        self.rect.x = self.position_array[random_index][0]
        self.rect.y = self.position_array[random_index][1]
        self.row_number = self.position_array[random_index][2]

    def start_timer(self):
        # starting clock ticks
        self.start_ticks = pygame.time.get_ticks()
        self.time_left = 10

    def timer_update(self):
        # decreasing
        self.time_left = 10 - (pygame.time.get_ticks() - self.start_ticks) // 1000
        return self.time_left

class settings_class():
    def __init__(self, font):
        self.music_volume = 0.5
        self.sfx_volume = 0.5
        self.using_music_slider = False
        self.using_sfx_slider = False

        ### Music Slider
        self.music_slider_body = pygame.Surface([200, 30])
        self.music_slider_body.fill((240, 240, 240))
        self.music_slider_body_x, self.music_slider_body_y = 700, 400

        self.music_slider_button = pygame.Surface([20, 41])
        self.music_slider_button.fill((190, 190, 190))
        self.music_slider_button_x, self.music_slider_button_y = 790, 394

        ### SFX Slider
        self.sfx_slider_body = pygame.Surface([200, 30])
        self.sfx_slider_body.fill((240, 240, 240))
        self.sfx_slider_body_x, self.sfx_slider_body_y = 280, 400

        self.sfx_slider_button = pygame.Surface([20, 41])
        self.sfx_slider_button.fill((190, 190, 190))
        self.sfx_slider_button_x, self.sfx_slider_button_y = 370, 394


    def render_slider(self):
        music_percentage_text = font.render(str(round(self.music_volume * 100))+"%", True, WHITE)
        sfx_percentage_text = font.render(str(round(self.sfx_volume * 100))+"%", True, WHITE)

        screen.blit(self.music_slider_body, (self.music_slider_body_x, self.music_slider_body_y))
        screen.blit(self.music_slider_button, (self.music_slider_button_x, self.music_slider_button_y))
        screen.blit(music_percentage_text, (700, 450))
        screen.blit(self.sfx_slider_body, (self.sfx_slider_body_x, self.sfx_slider_body_y))
        screen.blit(self.sfx_slider_button, (self.sfx_slider_button_x, self.sfx_slider_button_y))
        screen.blit(sfx_percentage_text, (280, 450))

    def mover_slider(self):
        mouse_pos = pygame.mouse.get_pos()
        mouse_x = mouse_pos[0]

        if self.using_music_slider:
            self.music_slider_button_x = mouse_x - self.music_slider_button.get_width()//2 
            if self.music_slider_button_x < self.music_slider_body_x:
                self.music_slider_button_x = self.music_slider_body_x
            if self.music_slider_button_x > self.music_slider_body_x + self.music_slider_body.get_width() - self.music_slider_button.get_width():
                self.music_slider_button_x = self.music_slider_body_x + self.music_slider_body.get_width() - self.music_slider_button.get_width()

        if self.using_sfx_slider:
            self.sfx_slider_button_x = mouse_x - self.sfx_slider_button.get_width()//2
            if self.sfx_slider_button_x < self.sfx_slider_body_x:
                self.sfx_slider_button_x = self.sfx_slider_body_x
            if self.sfx_slider_button_x > self.sfx_slider_body_x + self.sfx_slider_body.get_width() - self.sfx_slider_button.get_width():
                self.sfx_slider_button_x = self.sfx_slider_body_x + self.sfx_slider_body.get_width() - self.sfx_slider_button.get_width()

    def return_new_volume(self):
        slider_range = self.music_slider_body.get_width() - self.music_slider_button.get_width()
        distance_moved = self.music_slider_button_x - self.music_slider_body_x
        percentage = distance_moved / slider_range
        self.music_volume = percentage

        slider_range = self.sfx_slider_body.get_width() - self.sfx_slider_button.get_width()
        distance_moved = self.sfx_slider_button_x - self.sfx_slider_body_x
        percentage = distance_moved / slider_range
        self.sfx_volume = percentage

        return self.music_volume, self.sfx_volume

class sound_class():
    def __init__(self):
        self.current_music = None
        self.music_volume = 0.5
        self.sfx_volume = 0.5

        self.menu_music = pygame.mixer.Sound('music/menu-music.wav')
        self.menu_music.set_volume(0.7 * self.music_volume)
        self.game_music = pygame.mixer.Sound('music/game-music.wav')
        self.game_music.set_volume(0.4 * self.music_volume)

        self.death_sfx = pygame.mixer.Sound("music/dead-music.wav")
        self.death_sfx.set_volume(0.9 * self.sfx_volume)
        self.walking_sfx = pygame.mixer.Sound('sfx/walking-sfx.wav')
        self.walking_sfx.set_volume(1 * self.sfx_volume)
        self.button_click_sfx = pygame.mixer.Sound('sfx/click-sfx.wav')
        self.button_click_sfx.set_volume(1 * self.sfx_volume)
        self.jump_sfx = pygame.mixer.Sound('sfx/jump-sfx.wav')
        self.jump_sfx.set_volume(1 * self.sfx_volume)
        
    def play_music(self):
        self.current_music.play(loops=-1)

    def stop_music(self):
        self.current_music.stop()

    def update_volume(self, music_volume, sfx_volume):
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume
        self.menu_music.set_volume(1 * self.music_volume)
        self.game_music.set_volume(0.2 * self.music_volume)
        self.death_sfx.set_volume(0.9 * self.music_volume)
        self.walking_sfx.set_volume(1 * self.sfx_volume)
        self.button_click_sfx.set_volume(1 * self.sfx_volume)
        self.jump_sfx.set_volume(1 * self.sfx_volume)
        
class game_functions():
    def __init__(self):
        # setting attributes for this class
        self.round_number = 1
        self.rounds_completed = 0
        self.game_over = False
        self.barrel_speed = 3
        self.spawn_delay_range = [2, 5]
        self.initials = ""
        self.hammer_spawn_on_this_level = False
        self.hammer_is_active = False
        self.resetting = False

    def pause(self):
        # pausing the game
        paused = True
        while paused:

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    quit()

                # checking if the user wants to unpause
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        paused = False

                    # checking if the user wants to quit
                    if event.type == pygame.K_q:
                        pygame.quit()
                        quit()
    
            # drawing the text on the screen
            screen.fill(BLACK)
            screen.blit(paused_text, (600 - (paused_text.get_width() // 2), 200))
            screen.blit(unpause_text, (600 - (unpause_text.get_width() // 2), 500))
            # updating the screen
            pygame.display.update()

        # unpausing the game
        counter = 3
        run = True
        while run:

            # drawing the text on the screen
            text = large_font.render(str(counter), True, RED)
            screen.fill(BLACK)
            screen.blit(text, (550, 350))
            pygame.display.update()

            counter -= 1
            time.sleep(1)
            
            if counter == 0:
                # unpausing
                pygame.event.clear()
                mario.vertical_velocity = 0
                mario.horizontal_velocity = 0
                run = False

    def randomize_hammer_spawn(self):
        number = random.randint(1,3)
        if number == 1:
            return True
        else:
            return False

    def reset_for_next_round(self, mario, barrel_group, hammer_sprite_group):
        self.round_number += 1
        self.rounds_completed += 1
        mario.reset_position()
        mario.row_number = 1

        for item in barrel_group:
            barrel_group.remove(item)

        for item in hammer_sprite_group:
            hammer_sprite_group.remove(item)

        # spawns barrels randomly
        if self.randomize_hammer_spawn() == True:
            hammer = hammer_class()
            hammer_sprite_group.add(hammer)
            hammer.set_starting_position()

    def update_difficulty(self):
        # updating difficulty based on round number
        if self.round_number == 2:
            self.spawn_delay_range = [2, 4]

        if self.round_number == 4:
            self.barrel_speed = 4
            self.spawn_delay_range = [2, 3]

        if self.round_number == 6:
            self.spawn_delay_range = [1, 3]

        if self.round_number == 8:
            self.barrel_speed = 5


    def end_of_round_update(self, mario, princess_group, barrel_group):

        hitlist = pygame.sprite.spritecollide(mario, princess_group, False)
        for item in princess_group:
            
            # checking if mario has collided with the princess
            if (hitlist) and item.row_number == mario.row_number:
                time.sleep(1)

                screen.fill(BLACK)
                screen.blit(round_completed_text, ((WIDTH // 2) - (round_completed_text.get_width() // 2), (HEIGHT // 2) - 15))
                pygame.display.update()

                time.sleep(2)

                screen.fill(BLACK)
                next_round_text = font.render("ROUND: " + str(self.round_number + 1), True, RED)
                screen.blit(next_round_text, ((WIDTH // 2) - (next_round_text.get_width() // 2), (HEIGHT // 2) - 15))
                pygame.display.update()

                time.sleep(2)

                # calling the reset function
                self.reset_for_next_round(mario, barrel_group, hammer_sprite_group)
                self.resetting = True

    def add_to_database(self):

        # checking that the length of initials is long enough to continue
        con = sqlite3.connect("leaderboard_database.db")
        cursObj = con.cursor()

        # setting up entities to pass into the database
        entities = (self.initials, self.rounds_completed)

        # executing SQL code to instert a new row into the database
        cursObj.execute('INSERT INTO leaderboard(user_initials, rounds) VALUES(?, ?)', entities)
        # committing changes
        con.commit()
        # closing the database
        cursObj.close()

    def save_score(self):

        # displaying the name entering screen
        pygame.event.clear()
        # creating loop variable
        name_entry_loop = True
        while name_entry_loop == True:

            # setting up our text
            enter_initials_text = font.render("Enter your Three Initials:", True, WHITE)
            continue_text = font.render("Press ENTER to Continue", True, WHITE)
            use_keyboard_text = font.render(" # Use the keyboard", True, RED)
            initials_text = large_font.render(self.initials, True, RED)

            # checking for events
            for event in pygame.event.get():

                # checking if the user wants to quit
                if event.type == pygame.QUIT:
                    pygame.quit()
                    quit()

                # checking if the quit button is pressed
                if event.type == pygame.KEYDOWN:

                    # checking if the letter is a letter
                    if event.unicode.isalpha() and len(self.initials) < 3:
                        # adding the letter to the initials
                        self.initials += str(event.unicode).upper()

                    # checking if backspace is pressed
                    if event.key == pygame.K_BACKSPACE:
                        # deleting the last letter
                        if len(self.initials) > 0:
                            self.initials = self.initials[:-1]

                    # checking if the user has pressed enter
                    if event.key == pygame.K_RETURN and len(self.initials) == 3:
                        # adding the initials to the database
                        self.add_to_database()
                        name_entry_loop = False

            # displaying our text
            screen.fill(BLACK)
            screen.blit(initials_text, (600 - initials_text.get_width() // 2, 200))
            screen.blit(enter_initials_text, (600 - enter_initials_text.get_width() // 2, 100))

            if len(self.initials) != 3:
                screen.blit(use_keyboard_text, (600 - use_keyboard_text.get_width() // 2, 450))

            # displaying the continue text
            if len(self.initials) == 3:
                screen.blit(continue_text, (600 - continue_text.get_width() // 2, 450))

            # updating the screen
            pygame.display.update()

# creating the screen for the game
WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode([WIDTH, HEIGHT])
# Creating the caption for the game
caption = pygame.display.set_caption("Donkey Kong")
set_logo = pygame.display.set_icon(pygame.image.load("images/DonkeyKongImage.png"))

#Setting colour CONSTANTS used mainly for text in the game
BLUE = (0, 0, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)

# Gathering same font but of different sizes
how_to_play_font = pygame.font.Font("Fonts/Perfect DOS VGA 437 Win.ttf", 35)
font = pygame.font.Font("Fonts/Perfect DOS VGA 437 Win.ttf", 47)
smaller_font = pygame.font.Font("Fonts/Perfect DOS VGA 437 Win.ttf", 27)
menu_font = pygame.font.Font("Fonts/Perfect DOS VGA 437 Win.ttf", 45)
large_font = pygame.font.Font("Fonts/Perfect DOS VGA 437 Win.ttf", 150)

# Setting other useful attributes such as clock and screen flip
clock = pygame.time.Clock()
pygame.display.flip()
settings = settings_class(font)
sound = sound_class()

# rendering text for the menu screen
press_enter_text = font.render("Press ENTER to continue!", True, RED)
creditsText = font.render("Credits = 1", True, BLUE)
escapeText = font.render("Press ESC to go back!", True, BLUE)
quitText = font.render("Press (q) to QUIT", True, BLUE)

# rendering text for menu display
play_text = menu_font.render("PLAY", True, RED)
game_credits_text = menu_font.render("CREDITS", True, RED)
how_to_play_text = menu_font.render("HOW TO PLAY", True, RED)
leaderboard_text = menu_font.render("LEADERBOARD", True, RED)
settings_text = menu_font.render("SETTINGS", True, RED)
controls_text = menu_font.render("CONTROLS", True, RED)
game_over_text = large_font.render("GAME OVER", True, RED)
round_completed_text = font.render("Well Done, You Rescued Peach", True, WHITE)
empty_message_text = font.render("Database is Empty :(", True, RED)
paused_text = large_font.render("PAUSED", True, WHITE)
unpause_text = font.render("# Press (P) to Unpause", True, RED)
pause_button_text = smaller_font.render("Press P to Pause", True, WHITE)

# Define control instructions with how_to_play_font for consistent sizing
control_one = how_to_play_font.render("1 - Use WASD or arrow keys to move", True, WHITE)
control_two = how_to_play_font.render("2 - Press (P) to Pause/Unpause", True, WHITE)
control_three = how_to_play_font.render("3 - Press (ESC) to go back to the menu", True, WHITE)
control_four = how_to_play_font.render("4 - Press (Q) to QUIT", True, WHITE)
control_five = how_to_play_font.render("5 - Press (ENTER) to continue", True, WHITE)

# how to play text
rule_one = how_to_play_font.render("1 - Have Fun", True, WHITE)
rule_two = how_to_play_font.render("2 - Don't make rude initials when entering your name", True, WHITE)
rule_three = how_to_play_font.render("3 - You have 3 lives", True, WHITE)
rule_four = how_to_play_font.render("4 - when you hit a barrel, you lose a life", True, WHITE)
rule_five = how_to_play_font.render("5 - When you lose three lives, you lose", True, WHITE)
rule_six = how_to_play_font.render("6 - Use the hammer to destroy barrels", True, WHITE)
rule_seven = how_to_play_font.render("7 - the more rounds you complete, the harder it gets", True, WHITE)

# settings text
sfx_txt = font.render("SFX Volume", True, WHITE)
music_txt = font.render("Music Volume", True, WHITE)

# Loading images into the game
# Also transforming some of the images scaling the increase or decrease their size
logo = pygame.image.load("images/Donkey_Kong_logo.png")
smaller_logo = pygame.transform.scale(logo, (logo.get_width() // 2, logo.get_height() // 2))
arrow_image = pygame.image.load("images/arrow.png")
platform_image = pygame.image.load("images/platform.png")
ladder1_image = pygame.image.load("images/ladder1.png")
ladder2_image = pygame.image.load("images/ladder2.png")
ladder3_image = pygame.image.load("images/ladder3.png")
ladder4_image = pygame.image.load("images/ladder4.png")
ladder5_image = pygame.image.load("images/ladder5.png")
ladder6_image = pygame.image.load("images/ladder6.png")
donkey_kong_image = pygame.image.load("images/DonkeyKongImage.png")
donkey_kong_image = pygame.transform.scale(donkey_kong_image, [100, 75])
princess_peach_image = pygame.image.load("images/princessPeach.png")
princess_peach_image = pygame.transform.scale(princess_peach_image, [80, 80])

# loading mario images
mario_standing_right_image = pygame.image.load("images/mario/mario_standing_right.png")
mario_standing_left_image = pygame.image.load("images/mario/mario_standing_left.png")
mario_running_right_image_one = pygame.image.load("images/mario/mario_running_right_one.png")
mario_running_right_image_two = pygame.image.load("images/mario/mario_running_right_two.png")
mario_running_left_image_one = pygame.image.load("images/mario/mario_running_left_one.png")
mario_running_left_image_two = pygame.image.load("images/mario/mario_running_left_two.png")

hammer_mario_running_right_image_one = pygame.image.load("images/mario/hammer_mario_running_right_one.png")
hammer_mario_running_right_image_two = pygame.image.load("images/mario/hammer_mario_running_right_two.png")
hammer_mario_running_left_image_one = pygame.image.load("images/mario/hammer_mario_running_left_one.png")
hammer_mario_running_left_image_two = pygame.image.load("images/mario/hammer_mario_running_left_two.png")
hammer_mario_standing_right_image = pygame.image.load("images/mario/hammer_mario_standing_right.png")
hammer_mario_standing_left_image = pygame.image.load("images/mario/hammer_mario_standing_left.png")

mario_climbing_one = pygame.image.load("images/mario/mario_climbing_one.png")
mario_climbing_two = pygame.image.load("images/mario/mario_climbing_two.png")

# loading barrel images
barrel_image_one = pygame.image.load("images/barrel_one.png")
barrel_image_two = pygame.image.load("images/barrel_two.png")
barrel_image_three = pygame.image.load("images/barrel_three.png")
barrel_image_four = pygame.image.load("images/barrel_four.png")

#creating sprite groups so collisions can be checked for
mario_sprite_group = pygame.sprite.Group()
barrel_sprite_group = pygame.sprite.Group()
collision_group = pygame.sprite.Group()
platform_sprite_group = pygame.sprite.Group()
side_wall_sprite_group = pygame.sprite.Group()
ladder_sprite_group = pygame.sprite.Group()
row_box_sprite_group = pygame.sprite.Group()
kill_box_sprite_group = pygame.sprite.Group()
princess_group = pygame.sprite.Group()
hammer_sprite_group = pygame.sprite.Group()

# ~~Platform generation algorithm~~ #
# creating platform layout usings a 2d list
layout = [[1, 1, 1, 1, 1, 0, 0, ],
          [2, 2, 2, 2, 2, 2, 0, ],
          [0, 2, 2, 2, 2, 2, 2, ],
          [2, 2, 2, 2, 2, 2, 0, ],
          [0, 2, 2, 2, 2, 2, 2, ],
          [2, 2, 2, 2, 2, 2, 0, ],
          [1, 1, 2, 2, 2, 2, 2, ], ]

#setting platform alogrithm variables

# how far each platform should be from each other
y_offset = 105
x_offset = 300

# setting x and y coordinates for each platform
x = 0
y = (0 - platform_image.get_height()) + 120
current_slope_difference = 0
highest_slope_difference = 12
platform_direction = "right"
index = 0
row_number = 7

# looping through each row in the list
for row in layout:
    # Looping through each item in that row
    for value in row:
        if index == 0:
            x += x_offset

        # places a normal platform
        if value == 1:
            # adds the platform to the sprite group
            platform = platform_class(platform_image, x, y, row_number)
            platform_sprite_group.add(platform)

        # places a platform but sloped to the right
        elif value == 2 and platform_direction == "right":
            current_slope_difference += 2
            sloped_y = y - current_slope_difference

            # adds the platform to the sprite group
            platform = platform_class(platform_image, x, sloped_y, row_number)
            platform_sprite_group.add(platform)

        # places a platform but sloped to the left
        elif value == 2 and platform_direction == "left":
            highest_slope_difference -= 2
            slopedY = y - highest_slope_difference

            # adds the platform to the sprite group
            platform = platform_class(platform_image, x, slopedY, row_number)
            platform_sprite_group.add(platform)

        # incrementing the x coordinate and the index
        x += 90
        index += 1

    # changing the direction of where the platforms will be sloping
    if platform_direction == "right":
        platform_direction = "left"
    elif platform_direction == "left":
        platform_direction = "right"

    # resetting variables for next loop
    y += y_offset
    x = 0
    index = 0
    current_slope_difference = 0
    highest_slope_difference = 20
    row_number -= 1

#~~~ creating side walls ~~~#
left_side_wall = side_wall_class(10, 800, 290, 0)
right_side_wall = side_wall_class(10, 800, 930, 0)
side_wall_sprite_group.add(left_side_wall)
side_wall_sprite_group.add(right_side_wall)

#~~~ creating ladders ~~~#
ladder_row_number = 7
# Using a 2d list to set information for each ladder
ladder_dimension_list = [
    [700, 608, ladder1_image],
    [420, 510, ladder2_image],
    [775, 399, ladder3_image],
    [510, 297, ladder4_image],
    [700, 188, ladder5_image],
    [500, 92, ladder6_image]
]
#creating ladders with data in the list above
for set in ladder_dimension_list:
    # creating the ladder with the data from the 2d list
    ladder = ladder_class(set[0], set[1], ladder_row_number, set[2])
    ladder_sprite_group.add(ladder)

    # reducing the row_number for the next ladder in the list
    ladder_row_number -= 1

# creating row boxes
box_dimension_list = [
    [300, 690, 1, False],
    [300, 611, 2, True],
    [300, 530, 2, False],
    [300, 513, 3, True],
    [300, 415, 3, False],
    [300, 402, 4, True],
    [300, 310, 4, False],
    [300, 301, 5, True],
    [300, 200, 5, False],
    [300, 190, 6, True],
    [300, 105, 6, False],
    [300, 95, 7, True]
]

#creating row_box with data in the list above
for set in box_dimension_list:
    box = row_box_class(set[0], set[1], set[2], set[3])
    row_box_sprite_group.add(box)

# adding pincess peach to sprite group
princess_peach = princess_class(princess_peach_image, 600, 15)
princess_group.add(princess_peach)

# Defnining arrow Pos - allows to keep track of where the menu arrow is
arrow_position = 1
arrow_x = WIDTH // 2 - 225
arrow_y = HEIGHT // 5
arrow = arrow_image.get_rect()

# setting loop variables
system_on = True
starter_screen_loop = True
menu_screen_loop = False
leaderboard_screen_loop = False
game_screen_loop = False
rules_screen_loop = False
settings_screen_loop = False
control_screen_loop = False

#~~~setting game attributes~~~#

# setting co-ordinates for the barrel for when the spawn
barrel_starting_x = 310
barrel_starting_y = 130

# setting the first spawn delay
barrel_spawn_delay = 0
# setting game ticks to check for barrel spa
start_ticks = pygame.time.get_ticks()  #starter tick
sound.current_music = sound.menu_music
sound.play_music()
# loops are initiated
while system_on == True:

    # starter screen loop
    while starter_screen_loop == True:

        # checking for an input from the user
        for event in pygame.event.get():

            # checking if the user is wanting to quit
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    menu_screen_loop = True
                    starter_screen_loop = False

        # drawing images on our screen   
        screen.fill(BLACK)
        screen.blit(logo, ((WIDTH // 2) - logo.get_width() // 2, HEIGHT // 3.5))
        screen.blit(press_enter_text, ((WIDTH // 2) - (press_enter_text.get_width() // 2), HEIGHT // 1.5))  # Lowered position
        # updating the screen
        pygame.display.update()

    # menu loop
    while menu_screen_loop == True:

        #checking for inputs from the user
        for event in pygame.event.get():

            #checking that the user wants to quit
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            # checking if the user is wanting to quit
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    exit()

                # going back to the starter screen
                if event.key == pygame.K_ESCAPE:
                    starter_screen_loop = True
                    menu_screen_loop = False

                # moving that arrow down
                if 0 <= arrow_position < 6 and event.key == pygame.K_DOWN:
                    arrow_position += 1
                    arrow_y += 75

                # moving that arrow up
                if 1 < arrow_position <= 6 and event.key == pygame.K_UP:
                    arrow_position -= 1
                    arrow_y -= 75

                # going to the game
                if arrow_position == 1 and event.key == pygame.K_RETURN:
                    sound.stop_music()
                    sound.current_music = sound.game_music
                    sound.play_music()

                    game_screen_loop = True
                    menu_screen_loop = False

                    # creating mario
                    mario = mario_class(mario_standing_right_image, 400, 675)
                    mario_sprite_group.add(mario)

                    #creating the game functions
                    game = game_functions()
                    game_over = False

                    # checking if hammer can spawn this level or not
                    hammer_spawn = game.randomize_hammer_spawn()
                    # creating the hammer
                    if hammer_spawn == True:
                        hammer_obj = hammer_class()
                        hammer_sprite_group.add(hammer_obj)
                        hammer_obj.set_starting_position()

                # going back to the leaderboard
                elif arrow_position == 2 and event.key == pygame.K_RETURN:
                    leaderboard_screen_loop = True
                    menu_screen_loop = False

                elif arrow_position == 3 and event.key == pygame.K_RETURN:
                    rules_screen_loop = True
                    menu_screen_loop = False

                elif arrow_position == 4 and event.key == pygame.K_RETURN:
                    settings_screen_loop = True
                    menu_screen_loop = False

                elif arrow_position == 6 and event.key == pygame.K_RETURN:
                    control_screen_loop = True
                    menu_screen_loop = False

        # Drawing all the text and images for the menu display
        screen.fill(BLACK)
        screen.blit(smaller_logo, (15, 15))                                 
        screen.blit(creditsText, (15, HEIGHT - (creditsText.get_height() + 15)))                    
        screen.blit(quitText, (WIDTH - (quitText.get_width() + 15), HEIGHT - (quitText.get_height() + 15)))
        screen.blit(play_text, ((WIDTH // 2) - play_text.get_width() // 2, HEIGHT // 5))
        screen.blit(leaderboard_text, ((WIDTH // 2) - leaderboard_text.get_width() // 2, (HEIGHT // 5) + 75))
        screen.blit(how_to_play_text, (((WIDTH // 2) - (how_to_play_text.get_width() // 2)), (HEIGHT // 5) + 150))
        screen.blit(settings_text, (((WIDTH // 2) - (settings_text.get_width() // 2)), (HEIGHT // 5) + 225))
        screen.blit(game_credits_text, (((WIDTH // 2) - (game_credits_text.get_width() // 2)), (HEIGHT // 5) + 300))
        screen.blit(controls_text, (((WIDTH // 2) - (controls_text.get_width() // 2)), (HEIGHT // 5) + 375))
        screen.blit(arrow_image, (arrow_x, arrow_y))
        # Updating the screen
        pygame.display.update()

    while leaderboard_screen_loop == True:
        # checking for an input from the user
        for event in pygame.event.get():
            # checking if the user is wanting to quit
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            # checking if the user wants to return to the menu
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    # returning to the menu
                    menu_screen_loop = True
                    leaderboard_screen_loop = False

        # Connecting database
        con = sqlite3.connect("leaderboard_database.db")
        cursObj = con.cursor()

        # Selecting the data from the database
        cursObj.execute("SELECT * FROM leaderboard ORDER BY rounds DESC LIMIT 8")
        # fetching the data
        row = cursObj.fetchall()

        # drawing images on our screen
        screen.fill(BLACK)
        screen.blit(smaller_logo, (15, 15))
        screen.blit(quitText, (WIDTH - (quitText.get_width() + 15), HEIGHT - (quitText.get_height() + 15)))
        screen.blit(leaderboard_text, ((WIDTH // 2) - leaderboard_text.get_width() // 2, 15))
        screen.blit(escapeText, (15, 740))

        # setting our loop variables
        x = 500
        y = 150
        
        # checking if the database is empty
        if len(row) == 0:
            screen.blit(empty_message_text, (600 - (empty_message_text.get_width() // 2), 400))

        # checking if the database is not empty
        else:
            # looping through each row in the database
            for item in row:
                # getting the data from the database
                user_initials = item[0]
                rounds = item[1]

                # renderering the font and drawing it on the screen
                string = str(user_initials) + " - " + str(rounds)
                string_text = font.render(string, True, WHITE)
                screen.blit(string_text, (x, y))

                # increasing the y for our next peice of text
                y += 50

        # Updating the screen
        pygame.display.update()

    while rules_screen_loop == True:

        # checking for inputs
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    menu_screen_loop = True
                    rules_screen_loop = False

                if event.key == pygame.K_q:
                    pygame.quit()
                    quit()

        screen.fill(BLACK)
        screen.blit(smaller_logo, (15, 15))
        screen.blit(quitText, (WIDTH - (quitText.get_width() + 15), HEIGHT - (quitText.get_height() + 15)))
        screen.blit(how_to_play_text, ((WIDTH // 2) - how_to_play_text.get_width() // 2, 30))
        screen.blit(escapeText, (15, 740))
        screen.blit(rule_one, (45, 200))
        screen.blit(rule_two, (45, 250))
        screen.blit(rule_three, (45, 300))
        screen.blit(rule_four, (45, 350))
        screen.blit(rule_five, (45, 400))
        screen.blit(rule_six, (45, 450))
        screen.blit(rule_seven, (45, 500))

        pygame.display.update()

    while settings_screen_loop == True:
            
            # checking for inputs
            for event in pygame.event.get():
    
                if event.type == pygame.QUIT:
                    pygame.quit()
                    quit()

                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    if (settings.music_slider_button_x <= mouse_pos[0] <= settings.music_slider_button_x + settings.music_slider_button.get_width() and
                        settings.music_slider_button_y <= mouse_pos[1] <= settings.music_slider_button_y + settings.music_slider_button.get_height()):
                        settings.using_music_slider = True
                    
                    if (settings.sfx_slider_button_x <= mouse_pos[0] <= settings.sfx_slider_button_x + settings.sfx_slider_button.get_width() and
                        settings.sfx_slider_button_y <= mouse_pos[1] <= settings.sfx_slider_button_y + settings.sfx_slider_button.get_height()):
                        settings.using_sfx_slider = True

                if event.type == pygame.MOUSEBUTTONUP:
                    settings.using_music_slider = False
                    settings.using_sfx_slider = False
    
                if event.type == pygame.KEYDOWN:
    
                    if event.key == pygame.K_ESCAPE:
                        menu_screen_loop = True
                        settings_screen_loop = False
    
                    if event.key == pygame.K_q:
                        pygame.quit()
                        quit()

            settings.mover_slider()
            music_percent, sfx_percent = settings.return_new_volume()
            sound.update_volume(music_percent, sfx_percent)
    
            screen.fill(BLACK)
            screen.blit(smaller_logo, (15, 15))
            screen.blit(escapeText, (15, 740))
            screen.blit(sfx_txt, (250, 250))
            screen.blit(music_txt, (650, 250))
            screen.blit(quitText, (WIDTH - (quitText.get_width() + 15), HEIGHT - (quitText.get_height() + 15)))
            settings.render_slider()
            pygame.display.update()    
    
    #displays the control screen 
    while control_screen_loop:

        # checking keys pressed by user
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

        if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    menu_screen_loop = True
                    control_screen_loop = False

                if event.key == pygame.K_q:
                    pygame.quit()
                    quit()

        screen.fill(BLACK)
        screen.blit(smaller_logo, (15, 15))
        screen.blit(controls_text, ((WIDTH // 2) - controls_text.get_width() // 2, 30))
        screen.blit(escapeText, (15, 740))
        screen.blit(quitText, (WIDTH - (quitText.get_width() + 15), HEIGHT - (quitText.get_height() + 15)))
        
        # Display control instructions
        screen.blit(control_one, (45, 200))
        screen.blit(control_two, (45, 250))
        screen.blit(control_three, (45, 300))
        screen.blit(control_four, (45, 350))
        screen.blit(control_five, (45, 400))

        pygame.display.update()

    while game_screen_loop == True:        
        # checking for inputs
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    pygame.quit()
                    quit()
                if event.key == pygame.K_a:
                    mario.move_left()
                    mario.direction = "left"
                    mario.running = True
                if event.key == pygame.K_d:
                    mario.move_right()
                    mario.direction = "right"
                    mario.running = True
                if event.key == pygame.K_w and mario.able_to_climb == True and mario.jumping == False:
                    mario.climb_up()
                    mario.climb_animation_boolean = True
                    mario.climbing_ladder = True
                if event.key == pygame.K_s and mario.able_to_climb == True and mario.jumping == False:
                    mario.climb_down()
                    mario.climb_animation_boolean = True
                    mario.climbing_ladder = True

                    
                if event.key == pygame.K_LEFT:
                    mario.move_left()
                    mario.direction = "left"
                    mario.running = True
                if event.key == pygame.K_RIGHT:
                    mario.move_right()
                    mario.direction = "right"
                    mario.running = True
                if event.key == pygame.K_UP and mario.able_to_climb == True and mario.jumping == False:
                    mario.climb_up()
                    mario.climb_animation_boolean = True
                    mario.climbing_ladder = True
                if event.key == pygame.K_DOWN and mario.able_to_climb == True and mario.jumping == False:
                    mario.climb_down()
                    mario.climb_animation_boolean = True
                    mario.climbing_ladder = True

                    
                if event.key == pygame.K_p:
                    game.pause()
                if event.key == pygame.K_SPACE and mario.climbing_ladder == False:
                    mario.jump()
                    sound.jump_sfx.play()

            # checking for certain keys have been let go
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_a and mario.horizontal_velocity < 0:
                    mario.stop_horizontal_movement()
                if event.key == pygame.K_d and mario.horizontal_velocity > 0:
                    mario.stop_horizontal_movement()
                if event.key == pygame.K_w and mario.climbing_ladder == True:
                    mario.stop_vertical_movement()
                    mario.climb_animation_boolean = False
                if event.key == pygame.K_s and mario.climbing_ladder == True:
                    mario.stop_vertical_movement()
                    mario.climb_animation_boolean = False

                if event.key == pygame.K_LEFT and mario.horizontal_velocity < 0:
                    mario.stop_horizontal_movement()
                if event.key == pygame.K_RIGHT and mario.horizontal_velocity > 0:
                    mario.stop_horizontal_movement()
                if event.key == pygame.K_UP and mario.climbing_ladder == True:
                    mario.stop_vertical_movement()
                    mario.climb_animation_boolean = False
                if event.key == pygame.K_DOWN and mario.climbing_ladder == True:
                    mario.stop_vertical_movement()
                    mario.climb_animation_boolean = False

        #~~~Barrel Spawn~~~#

        # Inside the gameloop count the seconds
        seconds = (pygame.time.get_ticks() - start_ticks) / 1000
        # barrel spawn delay
        if seconds >= barrel_spawn_delay:
            # these variables determin the speed and delay range of the barrels
            speed = game.barrel_speed
            # delay range is gathered from the game functions
            delay = [game.spawn_delay_range[0], game.spawn_delay_range[1]]
            # creating our barrel object
            barrel = barrel_class(barrel_image_one, barrel_starting_x, barrel_starting_y, speed)
            game.last_barrel_spawned = barrel
            barrel_sprite_group.add(barrel)
            barrel_spawn_delay = random.randint(delay[0], delay[1])
            start_ticks = pygame.time.get_ticks()

        #~~~Checking for Mario's Death~~~#
        if game.hammer_is_active == False:
            for barrel_sprite in barrel_sprite_group:
                hitlist = pygame.sprite.spritecollide(mario, barrel_sprite_group, False)
                if hitlist:
                    for barrel_sprite in hitlist:
                        #checking that mario and the barrel are on the same platform
                        if mario.row_number == barrel_sprite.row_number or mario.climbing_ladder == True:

                            # removing all barrels from the group
                            for item in barrel_sprite_group:
                                barrel_sprite_group.remove(item)

                            # playing death music
                            sound.stop_music()
                            sound.death_sfx.play()

                            # resetting marios coordinates and reducing lives number
                            mario.reset_position()
                            mario.lives -= 1
                            barrel_spawn_delay = 1

                            # Delaying the game a little bit so that the user has time to
                            # realise that they have actually died
                            time.sleep(4)
                            mario.horizontal_velocity = 0
                            mario.vertical_velocity = 0
                            mario.reset_position()
                            pygame.event.clear()
                            sound.play_music()
                        
                            # checking if mario has no more lives
                            if mario.lives == 0:
                                if mario_sprite_group:
                                    game.game_over = True

        # chaking for barrels death by hammer
        if game.hammer_is_active == True:

            hitlist = pygame.sprite.spritecollide(mario, barrel_sprite_group, False)
            if hitlist:
                for barrel in hitlist:
                    if barrel.row_number == mario.row_number:
                        barrel_sprite_group.remove(barrel)

        if len(hammer_sprite_group) >= 1:
            # checking hammer usage
            if game.hammer_is_active == False:

                # checking if mario has collided with the hammer
                hitlist = pygame.sprite.spritecollide(mario, hammer_sprite_group, False)
                if hitlist:
                    for hammer in hitlist:
                        if hammer.row_number == mario.row_number:
                            # setting the hammer to be active
                            game.hammer_is_active = True
                            hammer.start_timer()

            # checking if hammer is active
            if game.hammer_is_active == True:

                # updating the hammer's position next to mario
                for hammer in hammer_sprite_group:
                    hammer.rect.left = mario.rect.right
                    hammer.rect.y = mario.rect.y + 10

                    # checking if the timer has passed 5 seconds
                    time_left = hammer.timer_update()
                    # checking if the timer has finished after updating
                    if time_left <= 0 and game.hammer_is_active == True:

                        # removing the hammer from the screen
                        game.hammer_is_active = False
                        for hammer in hammer_sprite_group:
                            hammer_sprite_group.remove(hammer)

        #checking if game is over
        if game.game_over == True:

            # drawing the images
            screen.fill(BLACK)
            screen.blit(game_over_text, ((WIDTH // 2) - (game_over_text.get_width() // 2), (HEIGHT // 2) - (game_over_text.get_height() // 2)))
            pygame.display.update()
            time.sleep(1)

            if game.rounds_completed > 0:
                # allowing the user to save their score
                game.save_score()

            # removing mario from mario group
            mario_sprite_group.remove(mario)
            sound.current_music = sound.menu_music
            # changing the screen loops so the menu screen will be shown instead of game screen
            menu_screen_loop = True
            game_screen_loop = False

        # checking if game is not over so the images for the game can be displayed
        if game.game_over == False:
            
            # checking for game function updates
            game.update_difficulty()
            game.end_of_round_update(mario, princess_group, barrel_sprite_group)
            if game.resetting == True:
                pygame.event.clear()
                mario.horizontal_velocity = 0
                mario.vertical_velocity = 0
                mario.reset_position()
                game.resetting = False

            # sprites and images are drawn onto the screen
            screen.fill(BLACK)
            row_box_sprite_group.draw(screen)
            platform_sprite_group.draw(screen)
            side_wall_sprite_group.draw(screen)
            ladder_sprite_group.draw(screen)
            princess_group.draw(screen)

            # checking if anything in barrel group so we can draw the barrels
            # otherwise we will get an error
            if (barrel_sprite_group):
                barrel_sprite_group.draw(screen)

                for barrel_sprite in barrel_sprite_group:
                    # updating methods in the barrel class    
                    barrel_sprite.kill_update()
                    barrel_sprite.side_wall_collision(side_wall_sprite_group)
                    barrel_sprite.change_direction()
                    barrel_sprite.update(platform_sprite_group)
                    barrel_sprite.row_number_update(row_box_sprite_group)
                    barrel_sprite.update_animation()

            screen.blit(donkey_kong_image, (350, 22))
            screen.blit(pause_button_text, (950, 15))

            hammer_sprite_group.draw(screen)
            mario_sprite_group.draw(screen)
            mario.ladder_climb_check(ladder_sprite_group)
            mario.update(platform_sprite_group)
            mario.row_number_update(row_box_sprite_group)
            mario.side_wall_collision(side_wall_sprite_group)
            mario.display_lives()
            mario.update_animation()

            # setting the fps for the game
            clock.tick(60)
            pygame.display.update()
