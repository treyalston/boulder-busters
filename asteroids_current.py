'''
Author: Elijah Robledo, Jesse Luce, Lilianna Martinez, Paulina Yao, Trey Alston
Assignment Title: Asteroids
Assignment Description: Create an 80s arcade game
Due Date: 11/14/25
Date Created: 11/12/25
Date Last Modified: 11/14/25
'''
#Date Abstraction


import pygame
#my great epiphany of this assignment was realizing its all trig :(
import random
import score_tracker
#importing tkinter just for the error box
#i thought i had gotten away from tkinter :(
from tkinter import Tk, messagebox



#just setting the stage
def environment_setup():

    
    pygame.init()
    screen = pygame.display.set_mode((1000, 800))
    pygame.display.set_caption('Asteroids')
    return screen



#class for the spaceship
class Player(pygame.sprite.Sprite):
    
    
    def __init__(self):


        #inheriting the sprite class
        super().__init__()
        #loads the ship image and the alpha handles the transparency of the image
        self.saved_image = pygame.image.load('ship3.png').convert_alpha()
        #scales the image to 30 by 30 pixels
        self.saved_image = pygame.transform.scale(self.saved_image, (30, 30))
        #we use a copy to keep the original image from getting messed up
        self.image = self.saved_image.copy()

        #the rect is like where we are putting the image, when the rect moves the image moves
        #with it
        #we are putting the center of the rect at the 500, 400 pixels
        self.rect = self.image.get_rect(center=(500, 400))
        #vector2 allows for exact positions and movement using floating points
        #that way we arent limited to only counted by whole pixels
        #it aso helps things look a bit smoother
        #Vector2 is basically a point on screen with an X and Y value
        self.position = pygame.math.Vector2(self.rect.center)

        #where the ship is facing (in degrees)
        self.angle = 0


        #setting the starting speed and direction so 0 and 0
        #again with vector2
        #this is still a point on screen but we will use to for speed and direction
        self.velocity = pygame.math.Vector2(0, 0)
        #the acceleration factor
        self.acceleration = 0.1

        #this is really cool
        #mask allows collision detection to be pixel perfect
        #normally collisions would be based on the size of the rect
        #but with mask we can check for only the visible pixels
        #I thought i was just gonna have to try and figure out some sort of
        #proximity detection before I learned about this
        self.mask = pygame.mask.from_surface(self.image)


    #all this is for is changing which way the ship faces
    def turn(self, direction):

        #we could increase or decrease the turn speed by change the numbers here
        if direction == 'left':
            self.angle += 5
            
        elif direction == 'right':
            self.angle -= 5

    
    def thrust(self):

        #more vector2 stuff. (0, -1) just means up because in vector2 going one pixel negative on the Y axis takes you higher
        #this establishes the direction the ship is facing
        #then we rotate the direction but the ship still faces the same way relative the the new direction
        #angle is negative because in vector2 positive rotation is clockwise
        direction = pygame.Vector2(0, -1).rotate(-self.angle)

        #the velocity is a direction and speed made possible with vector2
        #however its still just an x and y value
        #a blessing because otherwise it would be a ton of math       
        self.velocity += direction * self.acceleration

        

    def shoot(self):

        #this just calls the Pewpew class which just needs a starting point and direction to spawn the missiles
        missile = Pewpew(self.rect.center, self.angle)

        #play shoot sound
        shoot_sound = SoundEffects()
        shoot_sound.shoot_sound()
        return missile


    #update is called every frame
    def update(self):


        #this is basically friction so the speed decreases overtime
        self.velocity *= 0.995

        #this makes the speed go to zero after a certain point
        #other wise it would just get slower for ever
        if self.velocity.length() < 0.005:
            self.velocity = pygame.math.Vector2(0, 0)

 
        #basically we are adding the change in position due to velocity to the current position
        self.position += self.velocity

        #this also checks if the ship has gone beyond the edge
        #if so it sends to the other side
        if self.position.x < 0:
            self.position.x = 1000
        elif self.position.x > 1000:
            self.position.x = 0
        if self.position.y < 0:
            self.position.y = 800
        elif self.position.y > 800:
            self.position.y = 0
        
        #we use the updated position to establish a new center for the rect and
        #by extension the image
        #vector2 still keeps track of decimal points but rects cant use them
        #so we convert to int
        self.rect.center = (int(self.position.x), int(self.position.y))

        #we basically are putting the original image on a new rotated surface
        #every frame based on the angle in degrees
        #note its not a negative here like in vector2
        self.image = pygame.transform.rotate(self.saved_image, self.angle)

        #the corresponding rect for where to put the new image
        self.rect = self.image.get_rect(center=self.rect.center)

        #have to re mask    
        self.mask = pygame.mask.from_surface(self.image)



#this is the base class for the asteroid family
class Comets(pygame.sprite.Sprite):


    #its never called by itself so alot of the decision making for things
    #like size direction speed and so on are made elsewhere and it
    #just gets the input
    def __init__(self, direction, position, image_path, scale, speed):
    
        
        super().__init__()

        #more of the same, load, scale, and save image
        #make a surface put it on a rect
        #and then give a velocity and max it
        self.image = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, scale)
        
        self.speed = speed
        #direction is in degrees so we can use vector2 to get the velocity
        #also we only have to move along the x axis because we rotate the direction vector
        self.velocity = pygame.Vector2(self.speed, 0).rotate(direction)
        

        self.rect = self.image.get_rect(center=position)
        
        self.mask = pygame.mask.from_surface(self.image)
        
    def update(self):

        #simplified movement section because its not as
        #important that asteroids move perfectly
        self.rect.center += self.velocity

        #kills it if it goes beyond an edge
        #specifically we are testing the edges of the rect to see if they are beyond the screen
        if (self.rect.right < 0 or self.rect.left > 1000) or (self.rect.bottom < 0 or self.rect.top > 800):
            self.kill()


class SmallComets(Comets):
    
    #gets the position and direction from spawner
    #gives all of that and the image and size and speed to the parent
    def __init__(self, direction, position):
        speed = random.choice([2, 3])
        super().__init__(direction, position, 'astroid_small.png', (70, 70), speed)

    
    def hit(self):

        self.kill()
        return None


    
    
class MediumComets(Comets):


    #same stuff
    def __init__(self, direction, position):
        speed = random.choice([1, 2])
        super().__init__(direction, position, 'astroid_medium.png', (100, 100), speed)

    
    def hit(self):

        #kills the original 
        self.kill()
        
        #the velocity which is an x and y value which tells us both speed and angle
        #but we dont need speed just the angle so we use as_polar
        #which returns the speed and angle in degrees
        #so [1] gets the angle
        start_angle = self.velocity.as_polar()[1]
        
        #slightly changes the angle in degrees
        spread1 = start_angle + random.randint(-10, 10)
        spread2 = start_angle + random.randint(-10, 10)
        
        #creates 2 new smaller asteroids
        new_comet1 = SmallComets(spread1, self.rect.center)
        new_comet2 = SmallComets(spread2, self.rect.center)
        return [new_comet1, new_comet2]



#same as medium class
class BigComets(Comets):

    
    def __init__(self, direction, position):

    
        super().__init__(direction, position, 'astroid_big.png', (150, 150), 1)

    
    def hit(self):


        self.kill()
        
        start_angle = self.velocity.as_polar()[1]
        
        spread1 = start_angle + random.randint(-10, 10)
        spread2 = start_angle + random.randint(-10, 10)
        
        new_comet1 = MediumComets(spread1, self.rect.center)
        new_comet2 = MediumComets(spread2, self.rect.center)
        return [new_comet1, new_comet2]



#making the missiles
class Pewpew(pygame.sprite.Sprite):

  
    def __init__(self, position, angle):


        #normal stuff
        super().__init__()
        self.image = pygame.image.load('missle.png').convert_alpha()
        self.image = pygame.transform.scale(self.image, (10, 10))
        self.rect = self.image.get_rect(center=position)
        
        self.angle = angle
        #again negative cause its 'up' in vector but we make it a -10 for speed
        self.velocity = pygame.Vector2(0, -10).rotate(-self.angle)
        
        self.mask = pygame.mask.from_surface(self.image)


    def hit(self):


        self.kill()


    def update(self):

        
        self.rect.center += self.velocity

        if (self.rect.right < 0 or self.rect.left > 1000) or (self.rect.bottom < 0 or self.rect.top > 800):
            self.kill()

#the sound class
class SoundEffects():

    #the menu music    
    def menu_music(self):
        #have to load it first
        pygame.mixer.music.load('menu_music.mp3')
        #and the play it in a loop
        pygame.mixer.music.play(-1)
    
    #all the sounds except menu music were made with
    #bfxr.net
    def thrust_sound(self):
        pygame.mixer.music.load('Thrust.wav')
        pygame.mixer.music.play(-1)
    
    #we use mixer for these sound effects so that more than one can play at once
    def shoot_sound(self):
        shoot = pygame.mixer.Sound('Shoot.wav')
        shoot.play()

    def explosion_sound(self):
        explosion = pygame.mixer.Sound('Boom.wav')
        explosion.play()

    def death_sound(self):
        death = pygame.mixer.Sound('Death.wav')
        death.play()
    
    #stops any music currently playing
    def stop_music(self):
        pygame.mixer.music.stop()



#this controls when to spawn a asteroid
#the default rate is 120 but it can be changed
def spawner(rate=120):

    #smaller the number more often it spawns an asteroid
    if random.randint(1, rate) == 1:
        #picks a side to spawn it
        side = random.choice(['top', 'bottom', 'left', 'right'])

        #picks a position along that edge
        if side == 'top':
            position = (random.randint(0, 1000), 0)
            
        elif side == 'bottom':
            position = (random.randint(0, 1000), 800)
            
        elif side == 'left':
            position = (0, random.randint(0, 800))
            
        else:  
            position = (1000, random.randint(0, 800))

        #the center is where it 'aims' so that the asteroids head towards the middle
        #so we get two vector2 points one for the center and one for the spawn both are x and y coordinates
        center = pygame.Vector2(500, 400)
        start = pygame.Vector2(position)

        #this gets what angle it needs to travel at to go from the spawn to the middle
        direction_vector  = center - start
        
        #ok have the difference between the two points
        #but all we need to know is the direction so we normalize it
        #which puts the angle in terms on 1 unit length 
        #basically like reducing a fraction to its simplest form
        #ip means in place so it changes the original vector
        #so we dont have to make a new one
        direction_vector.normalize_ip()
        
        #this adds a bit of random to the direction it travels
        spread = random.randint(-30, 30)

        #this applies our spread to the direction vector
        #again in place cause we dont need to store the original direction
        direction_vector.rotate_ip(spread)

        #we have to go back to degrees again because the comet classes use degrees
        direction = direction_vector.as_polar()[1]

        #found out if you use choices instead of choice you can add weights
        #which is awesome because the original plan was to just make a long list
        #random choices by default returns a list so we have to get the first element
        comet_class = random.choices([BigComets, MediumComets, SmallComets], weights=[0.5, 0.3, 0.2])[0]
        comet = comet_class(direction, position)
        return comet    


#this displays the score in the corner
class ScoreDisplay():


    
    def __init__(self):

         #have to establish fonts
        self.font = pygame.font.SysFont('Arial', 36)
        self.smaller_font = pygame.font.SysFont('Arial', 24)
        #calling our custom module to get the highscore 
        self.highscore = score_tracker.get_highscore()

        
    def display(self, screen, time_since):

        #37 is a random number I picked that just divides the time last
        #to give the score
        self.score = int(time_since / 37)
        text = f'Score: {self.score}'

        #font.render creates a surface the text can be put on
        #the true is for anti aliasing, and the numbers are the color
        render = self.font.render(text, True, (255, 255, 255))
        #we need a rect to put our surface on
        #this places the top right corner of the rect at 990, 10
        rect = render.get_rect(topright=(990, 10))
        #blit draws render at rect on the screen
        screen.blit(render, rect)

        #same stuff with the highscore just a different font
        highscore_text = f'Highscore: {self.highscore}'
        highscore_render = self.smaller_font.render(highscore_text, True, (255, 255, 255))
        highscore_rect = highscore_render.get_rect(topright=(1000, rect.bottom + 5))
        screen.blit(highscore_render, highscore_rect)


    def store_score(self):

        #when the game ends it stores the score in a file with our custom module
        score_tracker.storer(self.score)


#this is just for the opening display
#didnt make a new screen because the transition is rough
def start_menu(screen, background):

    menu_music = SoundEffects()
    menu_music.menu_music()

    #more font stuff
    font = pygame.font.SysFont('Arial', 48)
    small_font = pygame.font.SysFont('Arial', 24)
    name = ''
    #making the rect for the entry box, place cords and then size cords
    input_rect = pygame.Rect(300, 420, 400, 44)
    #active is for if the user clicks in our entry box
    active = False
    #another clock cause i dont want pass clock in
    clock = pygame.time.Clock()

    #runs till we get a good name, NO SKIPPING
    while True:
        
        #Gets all the users inputs
        for event in pygame.event.get():

            #if user tries to exit
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            #check for a mouse click    
            elif event.type == pygame.MOUSEBUTTONDOWN:

                #check if the click is in the box
                if input_rect.collidepoint(event.pos):
                    active = True
                else:
                    active = False

            #if the input box is active and a key is pressed down       
            elif event.type == pygame.KEYDOWN and active:


                #tests if the enter key has been hit and name after being strip contains something
                if event.key == pygame.K_RETURN and name.strip():

                    #the glorious and required try/except clause
                    try:

                        #tests to make sure each charecter in name is either a letter or a space
                        #if not it raises an error
                        if not all(i.isalpha() or i.isspace() for i in name):
                            raise ValueError('Only enter letters or spaces.')
                        menu_music.stop_music()
                        return name
                    
                    except ValueError as e:

                        #Tkinter time :(
                        #makes a tk window
                        root = Tk()
                        #hides the window
                        root.withdraw()
                        #shows the error with our error box
                        messagebox.showerror('Invalid Name', str(e))
                        #gets rid of our tk instance
                        root.destroy()
                        #resets name to blank
                        name = ''
                #removes the last character of name if backspace is pressed       
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]

                #converts the keypressed to unicode and then
                #appends it to name
                else:
                    name += event.unicode
                    
        #draws the background at 0, 0
        screen.blit(background, (0, 0))

        #render and draw our welcome at the right spot
        title_render = font.render('Welcome to Asteroids', True, (255, 255, 255))
        title_rect = title_render.get_rect(center=(500, 200))
        screen.blit(title_render, title_rect)

        #render and draw our instructions
        prompt_render = small_font.render('Enter your name:', True, (255, 255, 255))
        prompt_rect = prompt_render.get_rect(center=(500, 380))
        screen.blit(prompt_render, prompt_rect)

        #draws the outline of a box with a 2 thick pixel white line
        pygame.draw.rect(screen, (255, 255, 255), input_rect, 2)
        #render the name entered
        name_render = small_font.render(name, True, (255, 255, 255))
        #place the name render in within the input rect though it is not a part of the input rect
        screen.blit(name_render, (input_rect.x + 5, input_rect.y + 5))

        #updates the entire screen with everything drawn
        pygame.display.flip()
        #sets the frame rate so we dont destroy the computer
        #by running asteroids of all things at a million fps
        clock.tick(60)


#basically the start screen but at the end
#gotta bring the score in
def end_game_screen(screen, background, player_name, score):


    #same stuff as the start menu
    font = pygame.font.SysFont('Arial', 48)
    small_font = pygame.font.SysFont('Arial', 24)
    
    clock = pygame.time.Clock()

    #getting the highscore with our CUSTOM IMPORTED MODULE
    highscore = score_tracker.get_highscore()

    #stores our end score with the custom module
    score_tracker.storer(score)

    #loop runs until it doesnt
    while True:

        #your one option it to quit
        for event in pygame.event.get():
            
            if event.type == pygame.QUIT:
                #dont have actually quit here because we do that in main
                return
        
        screen.blit(background, (0, 0))

        #more of the same text rendering and placing
        #but this time in color
        #red color
        game_over_render = font.render('Game Over', True, (255, 0, 0))
        game_over_rect = game_over_render.get_rect(center=(500, 200))
        screen.blit(game_over_render, game_over_rect)

        #display that score
        score_text = f'{player_name}, your score: {score}'
        score_render = small_font.render(score_text, True, (255, 255, 255))
        score_rect = score_render.get_rect(center=(500, 300))
        screen.blit(score_render, score_rect)

        #check to see if theres a new highscore
        if score > highscore:
            
            new_highscore_text = 'New Highscore!'
            #green color here!
            new_highscore_render = small_font.render(new_highscore_text, True, (0, 255, 0))
            new_highscore_rect = new_highscore_render.get_rect(center=(500, 350))
            screen.blit(new_highscore_render, new_highscore_rect)
            
        else:
            
            highscore_text = f'Highscore: {highscore}'
            highscore_render = small_font.render(highscore_text, True, (255, 255, 255))
            highscore_rect = highscore_render.get_rect(center=(500, 350))
            screen.blit(highscore_render, highscore_rect)

        pygame.display.flip()
        clock.tick(60)


#this is the big one
#all the real action happens here
def main():

    #call set up
    screen = environment_setup()
    clock = pygame.time.Clock()

    #make a player
    player = Player()

    #sprite groups allow you to check all of the sprite in that group at once
    #would be a nightmare otherwise
    asteroids = pygame.sprite.Group()
    bullets = pygame.sprite.Group()

    #call the score
    score = ScoreDisplay()

    #load the background image and scale it. no alpha needed
    background = pygame.image.load('background.png')
    background = pygame.transform.scale(background, (1000, 800))

    #use these for game logic
    running = True
    game_over = False

    #call the start menu
    player_name = start_menu(screen, background)

    #get our official start time mainly for the score
    start = pygame.time.get_ticks()

    #this thrusting variable is to keep the sound from restarting every frame
    thrusting = False
    thrust_sound = SoundEffects()

    #THE GAME LOOP
    while running:

        #get the events
        for event in pygame.event.get():
            
            if event.type == pygame.QUIT:
                running = False

                
            elif event.type == pygame.KEYDOWN:

                #this checks for a press not a hold
                #important so you cant spam missiles at lightspeed
                #before i did this i thought i messed up the missile texture
                #because the missile looked like one continuous line of blue
                #turns out it was hundreds of missiles
                if event.key == pygame.K_SPACE:
                    missile = player.shoot()
                    #got to add our new missile to its sprite group
                    bullets.add(missile)
                    
        #keys that are pressed for this frame
        keys = pygame.key.get_pressed()
        

        if not game_over:
            #this checks for if the state of the key is pressed
            #and then calls the action for each
            #not a wasd guy, arrows felt right for this project
            if keys[pygame.K_LEFT]:
                player.turn('left')
                
            if keys[pygame.K_RIGHT]:
                player.turn('right')
                
            if keys[pygame.K_UP]:
                
                player.thrust()

                #start the sound if we werent already thrusting
                if not thrusting:
                    thrust_sound.thrust_sound()
                    thrusting = True

            if not keys[pygame.K_UP]:
                #stop the thrust sound if we let go
                thrust_sound.stop_music()
                thrusting = False

            #gets our time since the start
            time_since = (pygame.time.get_ticks() - start)
            time_in_secs = time_since / 1000

            #this is the spawn rate of asteroids
            #the lower rate is the more they spawn
            #the max function keeps it from getting to crazy
            rate = max(10, 120 - int(time_in_secs * 2))

            #calles the asteroid creator
            comet = spawner(rate)

            #only adds an asteroid to the group if one was created
            if comet:
                asteroids.add(comet)

            #calls the update method on the player
            player.update()

            #calls the update method on every sprite in the group
            asteroids.update()
            bullets.update()
        #this checks to see if the player has collided with an asteroid but accounts for masks
        if not game_over and pygame.sprite.spritecollideany(player, asteroids, pygame.sprite.collide_mask):

            #plays death sound
            death_sound = SoundEffects()
            death_sound.death_sound()

            #stops the thrust sound if its playing
            thrust_sound.stop_music()

            #stops the loop
            game_over = True
            running = False

        if not game_over:

            #gets all the impacts between missiles and asteroids
            #returns a dictionary of missiles and what they hit
            #false false keeps it from instantly killing them
            impacts = pygame.sprite.groupcollide(bullets, asteroids, False, False, pygame.sprite.collide_mask)

            #loops through our dict of collisions
            for missile, comet in impacts.items():
                #missile is easy cause all the call does is kill it
                missile.hit()

                #technically one missile couldve hit multiple asteroids so we have to loop through them
                for x in comet:
                    outcome = x.hit()

                    #play explosion sound
                    explosion_sound = SoundEffects()
                    explosion_sound.explosion_sound()

                    #got to check if smaller asteroids were created
                    if outcome:
                        #if so we loop through them and add them to our sprite group
                        for i in outcome:
                            asteroids.add(i)

        #more background stuff
        screen.blit(background, (0, 0))

        #drawing the player image at the player rect position
        screen.blit(player.image, player.rect)

        #draw both sprite groups
        bullets.draw(screen)
        asteroids.draw(screen)

        #display our score
        score.display(screen, time_since)

        #update the entire screen
        pygame.display.flip()
        
        clock.tick(60)

    #call the endscreen
    end_game_screen(screen, background, player_name, score.score)

    #quit pygame
    pygame.quit()

#the ever important if name == main incase someone stole our code and
#is trying to just use it as an import
#our classes are peak so i see this as a high likelyhood
if __name__ == '__main__':


#Input


#Process

    #call our beautiful main function
    main()
    #go to bed because its 1am and we have class in 7 hours 


#Output


    #show the score plotter
    score_tracker.plot_scores()


#Assumptions
#the users likes 80s retro arcade games

