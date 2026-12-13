import random
import time
import pygame
import sys


class Stretchable:
    def __init__(self, display, images, pos, size):
        self.display = display

        l_img, m_img, r_img = images
        left, top = pos
        width, height = size

        self.left_image = pygame.image.load(l_img)
        self.right_image = pygame.image.load(r_img)
        self.mid_image = pygame.image.load(m_img)

        self.left_image = pygame.transform.scale(self.left_image, (self.left_image.get_rect().width, height))
        self.right_image = pygame.transform.scale(self.right_image, (self.right_image.get_rect().width, height))
        self.mid_image = pygame.transform.scale(
            self.mid_image, (max(0, width - self.left_image.get_rect().width * 2), height)
        )

        self.left_rect = self.left_image.get_rect()
        self.right_rect = self.right_image.get_rect()
        self.mid_rect = self.mid_image.get_rect()

        self.set_left(left)
        self.set_top(top)

    def set_centerx(self, value):
        self.mid_rect.centerx = value
        self.left_rect.right = self.mid_rect.left
        self.right_rect.left = self.mid_rect.right

    def get_centerx(self):
        return self.mid_rect.centerx

    def set_left(self, value):
        self.left_rect.left = value
        self.mid_rect.left = self.left_rect.right
        self.right_rect.left = self.right_rect.right

    def set_top(self, value):
        self.left_rect.top = value
        self.mid_rect.top = value
        self.right_rect.top = value

    def set_bottom(self, value):
        self.left_rect.bottom = value
        self.mid_rect.bottom = value
        self.right_rect.bottom = value

    def draw(self):
        self.display.blit(self.left_image, self.left_rect)
        self.display.blit(self.mid_image, self.mid_rect)
        self.display.blit(self.right_image, self.right_rect)


class StretchableRotated(Stretchable):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.left_image = pygame.transform.rotate(self.left_image, 90)
        self.mid_image = pygame.transform.rotate(self.mid_image, 90)
        self.right_image = pygame.transform.rotate(self.right_image, 90)
        self.left_rect = self.left_image.get_rect()
        self.mid_rect = self.mid_image.get_rect()
        self.right_rect = self.right_image.get_rect()

    def set_centerx(self, value):
        self.mid_rect.centerx = value
        self.left_rect.centerx = value
        self.right_rect.centerx = value

    def get_centerx(self):
        return self.mid_rect.centerx

    def set_left(self, value):
        self.left_rect.left = value
        self.mid_rect.left = value
        self.right_rect.left = value

    def set_top(self, value):
        self.right_rect.top = value
        self.mid_rect.top = self.right_rect.bottom
        self.left_rect.top = self.mid_rect.bottom

    def set_bottom(self, value):
        self.left_rect.bottom = value
        self.mid_rect.bottom = self.left_rect.top
        self.right_rect.bottom = self.mid_rect.top


class Tower:
    def __init__(self, board, base_center_x):
        self.board = board
        self.blocks = []

        self.base = Stretchable(
            DISPLAYSURF,
            images=(
                "sprites/base_left.png",
                "sprites/base_mid.png",
                "sprites/base_right.png",
            ),
            pos=(0, BASE_Y),
            size=(BASE_WIDTH, BODY_HEIGHT),
        )
        self.column = StretchableRotated(
            DISPLAYSURF,
            images=(
                "sprites/base_left.png",
                "sprites/base_mid.png",
                "sprites/base_right.png",
            ),
            pos=(0, BASE_Y),
            size=(COLUMN_HEIGHT, BODY_HEIGHT),
        )

        self.column.set_top(COLUMN_Y)

        self.base.set_centerx(base_center_x)
        self.column.set_centerx(base_center_x)

    def put_block(self, block):
        top = self.take_block()
        if top is not None:
            if top.width > block.width:
                self.blocks.append(top)
                self.blocks.append(block)
                block.tower = self
                block.position = top.position + 1
            else:
                self.blocks.append(top)
                block.tower.blocks.append(block)
            return
        self.blocks.append(block)
        block.tower = self
        block.position = 0

    def take_block(self):
        if len(self.blocks) > 0:
            block = self.blocks.pop()
            block.tower = self
            return block
        return None

    def draw(self):
        self.column.draw()
        self.base.draw()


class Block:
    def __init__(self, width, position, body_width, tower):
        self.tower = tower
        self.width = width
        self.height = COLUMN_HEIGHT / (board.blocks_number + 2)
        self.position = position
        self.draw_position = position

        self.y = BASE_Y - self.position * self.height

        self.body = Stretchable(
            DISPLAYSURF,
            images=(
                "sprites/ring_left.png",
                "sprites/ring_mid.png",
                "sprites/ring_right.png",
            ),
            pos=(0, BASE_Y),
            size=(body_width, self.height),
        )

        self.body.set_centerx(self.tower.base.get_centerx())
        self.body.set_bottom(BASE_Y - self.position * self.height)

    def draw(self):

        self.body.set_centerx(self.tower.base.get_centerx())
        self.body.set_bottom(BASE_Y - self.draw_position * self.height)
        self.body.draw()


class GameBoard:
    def __init__(self):
        self.towers = []
        self.blocks_number = 0
        self.move_count = 0
        self.start_time = 0
        self.finish_time: None | float = None

    def init_game(self, n):
        self.blocks_number = n
        self.move_count = 0
        self.start_time = time.time()
        self.towers = [
            Tower(self, DISPLAY_HEIGHT // 2 * (2 * i + 1))
            for i in range(3)
        ]

        width_step = (BASE_WIDTH - 2*BODY_HEIGHT) // self.blocks_number
        self.towers[0].blocks = [
            Block(i, self.blocks_number - i, BODY_HEIGHT + width_step * i, self.towers[0])
            for i in range(self.blocks_number, 0, -1)
        ]

    def draw(self):
        for tower in self.towers:
            tower.draw()
            for block in tower.blocks:
                block.draw()

    def check_win(self):
        return len(self.towers[2].blocks) == self.blocks_number


class InputHandler:
    def __init__(self, board):
        self.block = None
        self.board = board

    def handle(self, n):
        n -= 1
        if self.block is not None:
            self.board.towers[n].put_block(self.block)
            self.board.move_count += 1
            self.block = None
        else:
            self.block = self.board.towers[n].take_block()


class Solver:
    def __init__(self, board: GameBoard):
        self.board = board

    # solve for 1 := just move source to target
    # solve for 2 := solve for 1 on non-goal, move 2, solve for 1 on goal
    # solve for 3 := solve for 2 on non-goal, move 3, solve for 2 on goal
    # solve for 4 := solve for 3 on non-goal, move 4, solve for 3 on goal
    def solve(self):
        return self._solve(self.board.blocks_number, 0, 2, 1)

    def _solve(self, count, source, target, buffer):
        if count == 1:
            return [(source, target)]
        return [
            *self._solve(count - 1, source, buffer, target),
            (source, target),
            *self._solve(count - 1, buffer, target, source)
        ]


pygame.init()
pygame.font.init()
my_font = pygame.font.SysFont('Mono', 20)

# fps settings
FPS = 30
fpsClock = pygame.time.Clock()

# set up a window
DISPLAY_HEIGHT = 300
DISPLAY_WIDTH = DISPLAY_HEIGHT * 3
DISPLAYSURF = pygame.display.set_mode((DISPLAY_WIDTH, DISPLAY_HEIGHT), 0, 32)
pygame.display.set_caption("Hanoi Towers")

# set up colors
WHITE = (255, 255, 255)
RED = (125, 0, 0)
GREEN = (0, 125, 0)
BLACK = (0, 0, 0)

# set up adaptivity
# BODY_HEIGHT = DISPLAY_HEIGHT // 12
BODY_HEIGHT = 30
BASE_WIDTH = (DISPLAY_WIDTH - BODY_HEIGHT * 6) // 3
BASE_Y = DISPLAY_HEIGHT - BODY_HEIGHT * 2
COLUMN_X = (DISPLAY_HEIGHT - BODY_HEIGHT) // 2
COLUMN_Y = 2 * BODY_HEIGHT
COLUMN_HEIGHT = DISPLAY_HEIGHT // 3 * 2

# Sprites
POLE_IMG = pygame.image.load("sprites/pole.png")

# create game objects
board = GameBoard()
input_handler = InputHandler(board)
board.init_game(random.randint(3, 12))
optimal_move_count = len(Solver(board).solve())

# main game loop
first_interaction = False
last_block_held = None
running = True
while running:
    DISPLAYSURF.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            first_interaction = True
            if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                running = False
            if event.key == pygame.K_1:
                input_handler.handle(1)
            if event.key == pygame.K_2:
                input_handler.handle(2)
            if event.key == pygame.K_3:
                input_handler.handle(3)

    text_surface = my_font.render(
        f"Move count: {board.move_count} / {optimal_move_count}",
        True, BLACK if board.move_count <= optimal_move_count else RED)
    DISPLAYSURF.blit(text_surface, (10, 10))

    if not first_interaction:
        board.start_time = time.time()
    if board.check_win():
        text_surface = my_font.render("You Win!", True, GREEN)
        DISPLAYSURF.blit(text_surface, (10, 50))

        if board.finish_time is None:
            board.finish_time = time.time()
        text_surface = my_font.render(
            f"Time: {board.finish_time - board.start_time:.2f}",
            True, (0, 0, 0))
        DISPLAYSURF.blit(text_surface, (10, 30))
    else:
        board.draw()

        if input_handler.block:
            last_block_held = input_handler.block
            if input_handler.block.draw_position <= board.blocks_number:
                input_handler.block.draw_position += 1
            input_handler.block.draw()
        elif last_block_held:
            if last_block_held.draw_position != last_block_held.position:
                last_block_held.draw_position -= 1

        text_surface = my_font.render(
            f"Time: {time.time() - board.start_time:.2f}",
            True, (0, 0, 0))
        DISPLAYSURF.blit(text_surface, (10, 30))

    pygame.display.update()
    fpsClock.tick(FPS)
