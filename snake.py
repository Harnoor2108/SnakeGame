import pygame, sys, random
from pygame.math import Vector2

class SNAKE:
    def __init__(self):
        self.body = [Vector2(7,10),Vector2(6,10),Vector2(5,10)]
        self.direction = Vector2(1,0)
        self.new_block = False

        # load graphics (head only keeps direction)
        self.head_up = pygame.image.load('Assets/snake_head_up.png').convert_alpha()
        self.head_up = pygame.transform.scale(self.head_up, (cell_size, cell_size))
        self.head_down = pygame.image.load('Assets/snake_head_down.png').convert_alpha()
        self.head_down = pygame.transform.scale(self.head_down, (cell_size, cell_size))
        self.head_right = pygame.image.load('Assets/snake_head_right.png').convert_alpha()
        self.head_right = pygame.transform.scale(self.head_right, (cell_size, cell_size))
        self.head_left = pygame.image.load('Assets/snake_head_left.png').convert_alpha()
        self.head_left = pygame.transform.scale(self.head_left, (cell_size, cell_size)) 
        
        # single body image for everything else
        self.body_img = pygame.image.load('Assets/snake_body.png').convert_alpha()
        self.body_img = pygame.transform.scale(self.body_img, (cell_size, cell_size))

        self.head = self.head_right  # default

    def draw_snake(self):
        self.update_head_graphics()

        for index, block in enumerate(self.body):
            x_pos = int(block.x * cell_size)
            y_pos = int(block.y * cell_size)
            block_rect = pygame.Rect(x_pos,y_pos, cell_size, cell_size)

            if index == 0:  # Head
                screen.blit(self.head, block_rect)
            else:  # Everything else = body
                screen.blit(self.body_img, block_rect)
       
    def update_head_graphics(self):
        head_relation = self.body[1] - self.body[0]
        if head_relation == Vector2(1,0):
            self.head = self.head_left
        elif head_relation == Vector2(-1,0):
            self.head = self.head_right
        elif head_relation == Vector2(0,1):
            self.head = self.head_up
        if head_relation == Vector2(0,-1):
            self.head = self.head_down

    def move_snake(self):
        if self.new_block == True:
            body_copy = self.body[:]
            body_copy.insert(0,body_copy[0] + self.direction)
            self.body = body_copy[:]
            self.new_block = False
        else:
            body_copy = self.body[:-1]
            body_copy.insert(0,body_copy[0] + self.direction)
            self.body = body_copy[:]

    def add_block(self):
        self.new_block = True


class FRUIT:
    def __init__(self):
        self.x = random.randint(0, cell_number-1)
        self.y = random.randint(0, cell_number-1)
        self.pos = Vector2(self.x,self.y)

    def draw_fruit(self):
        fruit_rect = pygame.Rect(self.pos.x*cell_size, self.pos.y*cell_size,cell_size,cell_size)
        # Little pulsing effect
        scale = 1 + 0.05 * (pygame.time.get_ticks() % 1000) / 500  
        scaled_size = int(cell_size * scale)
        fruit_img = pygame.transform.smoothscale(food, (scaled_size, scaled_size))
        fruit_rect = fruit_img.get_rect(center=(self.pos.x*cell_size + cell_size//2, self.pos.y*cell_size + cell_size//2))
        screen.blit(fruit_img, fruit_rect)
    
    def randomize(self):
        self.x = random.randint(0, cell_number-1)
        self.y = random.randint(0, cell_number-1)
        self.pos = Vector2(self.x,self.y)


class MAIN:
    def __init__(self):
        self.snake = SNAKE()
        self.fruit = FRUIT()
        self.score = 0  # <--- track score

    def update(self):
        self.snake.move_snake()
        self.check_collision()
        self.check_fail()

    def draw_elements(self):
        self.fruit.draw_fruit()
        self.snake.draw_snake()
        self.draw_score()

    def check_collision(self):
        if self.fruit.pos == self.snake.body[0]:
            self.fruit.randomize()
            self.snake.add_block()
            self.score += 10  # <--- add 10 points

    def check_fail(self):
        if not 0 <= self.snake.body[0].x < cell_number or not 0 <= self.snake.body[0].y < cell_number:
            self.game_over()
        
        for block in self.snake.body[1:]:
            if block == self.snake.body[0]:
                self.game_over()

    def game_over(self):
        global game_active, game_over_screen
        game_active = False
        game_over_screen = True  # <--- switch to Game Over screen

    def draw_score(self):
        score_surface = font.render(f"Score: {self.score}", True, (0,0,0))
        score_rect = score_surface.get_rect(center=(cell_number*cell_size//2, 30))
        screen.blit(score_surface, score_rect)


# ---------------- MAIN GAME LOOP ----------------
pygame.init()
game_active = False
game_over_screen = False
cell_size = 30
cell_number = 25
screen = pygame.display.set_mode((cell_number*cell_size,cell_number*cell_size))
clock = pygame.time.Clock()
food = pygame.image.load('Assets/food.png').convert_alpha()
food = pygame.transform.scale(food, (cell_size, cell_size))
start_img = pygame.image.load('Assets/snake_start.png').convert_alpha()

font = pygame.font.SysFont(None, 60)
start_text = font.render("START", True, (255,255,255))
start_button = start_text.get_rect(center=(cell_number*cell_size//2, cell_number*cell_size//2 + 100))

game_over_font = pygame.font.SysFont(None, 80)

SCREEN_UPDATE = pygame.USEREVENT
pygame.time.set_timer(SCREEN_UPDATE, 150)

main_game = MAIN()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if not game_active and not game_over_screen:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.collidepoint(event.pos):  
                    game_active = True
            if event.type == pygame.KEYDOWN:  
                if event.key == pygame.K_SPACE:
                    game_active = True

        elif game_over_screen:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:  
                    # restart game
                    main_game = MAIN()
                    game_over_screen = False
                    game_active = True

        else:
            if event.type == SCREEN_UPDATE:
                main_game.update()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and main_game.snake.direction.y != 1:
                    main_game.snake.direction = Vector2(0, -1)
                if event.key == pygame.K_RIGHT and main_game.snake.direction.x != -1:
                    main_game.snake.direction = Vector2(1, 0)
                if event.key == pygame.K_DOWN and main_game.snake.direction.y != -1:
                    main_game.snake.direction = Vector2(0, 1)
                if event.key == pygame.K_LEFT and main_game.snake.direction.x != 1:
                    main_game.snake.direction = Vector2(-1, 0)

    screen.fill(pygame.Color('pink'))
    
    if not game_active and not game_over_screen:
        screen.blit(start_img, (0,0)) 
        pygame.draw.rect(screen, (190,37,91), start_button.inflate(40,20))  
        screen.blit(start_text, start_button)

    elif game_over_screen:
        # Draw Game Over text
        game_over_text = game_over_font.render("GAME OVER", True, (255,255,255))
        game_over_rect = game_over_text.get_rect(center=(cell_number*cell_size//2, cell_number*cell_size//2 - 40))
        screen.blit(game_over_text, game_over_rect)

        # Draw Final Score
        score_text = font.render(f"Final Score: {main_game.score}", True, (0,0,0))
        score_rect = score_text.get_rect(center=(cell_number*cell_size//2, cell_number*cell_size//2 + 40))
        screen.blit(score_text, score_rect)

        # Draw restart instructions
        restart_text = font.render("Press SPACE to Restart", True, (0,0,0))
        restart_rect = restart_text.get_rect(center=(cell_number*cell_size//2, cell_number*cell_size//2 + 120))
        screen.blit(restart_text, restart_rect)

    else:
        main_game.draw_elements()

    pygame.display.update()
    clock.tick(60)
