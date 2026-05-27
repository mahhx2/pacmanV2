import pygame
import random
import sys
import math

# Board settings
ROW_COUNT = 21
COLUMN_COUNT = 19
TILE_SIZE = 32
BOARD_WIDTH = COLUMN_COUNT * TILE_SIZE
BOARD_HEIGHT = ROW_COUNT * TILE_SIZE
FPS = 20

MAZE = [
    "XXXXXXXXXXXXXXXXXXX",
    "X        X        X",
    "X XX XXX X XXX XX X",
    "X XX XXX X XXX XX X",
    "XC               CX",
    "X XX X XXXXX X XX X",
    "X    X   X   X    X",
    "XXXX XXXXXXXXX XXXX",
    "XXXX X   b   X XXXX",
    "O      XproX      O",
    "XXXX X X   X X XXXX",
    "OOOX X X   X X XOOO",
    "XXXX X XXXXX X XXXX",
    "X        X        X",
    "X XX XXX X XXX XX X",
    "XC X     P     X CX",
    "XX X X XXXXX X X XX",
    "X    X   X   X    X",
    "X XXXXXX X XXXXXX X",
    "X                 X",
    "XXXXXXXXXXXXXXXXXXX",
]

MAZE_2 = [
    "XXXXXXXXXXXXXXXXXXX",
    "X                 X",
    "X XXXXXX X XXXXXX X",
    "X    X   X   X    X",
    "XX X X XXXXX X X XX",
    "XC X     P     X CX",
    "X XX XXX X XXX XX X",
    "X        X        X",
    "XXXX X XXXXX X XXXX",
    "OOOX X X   X X XOOO",
    "XXXX X X   X X XXXX",
    "O      XorpX      O",
    "XXXX X   b   X XXXX",
    "XXXX XXXXXXXXX XXXX",
    "X    X   X   X    X",
    "X XX X XXXXX X XX X",
    "XC               CX",
    "X XX XXX X XXX XX X",
    "X XX XXX X XXX XX X",
    "X        X        X",
    "XXXXXXXXXXXXXXXXXXX",
]

TUNNEL_ROWS = {7, 9, 11}
DIRECTIONS = ['U', 'D', 'L', 'R']

COLOR_BG        = (0, 0, 0)
COLOR_TEXT      = (255, 255, 255)
COLOR_YELLOW    = (255, 220, 0)

WALL_BLUE       = (33,  33, 255)
WALL_BLUE_DARK  = (0,   0, 180)
WALL_HIGHLIGHT  = (100, 100, 255)

GHOST_COLORS = {
    'b': (0, 200, 255),
    'o': (255, 165, 0),
    'p': (255, 105, 180),
    'r': (255, 0, 0),
}

FRIGHTENED_COLOR       = (0, 0, 200)
FRIGHTENED_FLASH_COLOR = (255, 255, 255)
FRIGHTENED_DURATION_MS = 10_000
FRIGHTENED_FLASH_START = 3_000
CHERRY_RESPAWN_MS      = 10_000

MOUTH_FRAMES = [40, 25, 10, 2, 10, 25]


def build_wall_grid(maze):
    rows = len(maze)
    cols = len(maze[0]) if rows else 0
    return [[maze[r][c] == 'X' for c in range(cols)] for r in range(rows)]


def is_wall(grid, r, c):
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    if r < 0 or r >= rows or c < 0 or c >= cols:
        return True
    return grid[r][c]


def draw_classic_walls(surface, maze, offset_x=0, offset_y=0):
    T = TILE_SIZE
    W = 4
    R = W + 1
    grid = build_wall_grid(maze)
    rows = len(grid)
    cols = len(grid[0]) if rows else 0

    for r in range(rows):
        for c in range(cols):
            if not grid[r][c]:
                continue
            x = offset_x + c * T
            y = offset_y + r * T
            pygame.draw.rect(surface, WALL_BLUE_DARK, (x, y, T, T))

            up    = is_wall(grid, r-1, c)
            down  = is_wall(grid, r+1, c)
            left  = is_wall(grid, r,   c-1)
            right = is_wall(grid, r,   c+1)
            ul = is_wall(grid, r-1, c-1)
            ur = is_wall(grid, r-1, c+1)
            dl = is_wall(grid, r+1, c-1)
            dr = is_wall(grid, r+1, c+1)

            ix = x + W
            iy = y + W
            ir = x + T - W
            ib = y + T - W

            if not up:    pygame.draw.line(surface, WALL_BLUE, (ix, iy), (ir, iy), 2)
            if not down:  pygame.draw.line(surface, WALL_BLUE, (ix, ib), (ir, ib), 2)
            if not left:  pygame.draw.line(surface, WALL_BLUE, (ix, iy), (ix, ib), 2)
            if not right: pygame.draw.line(surface, WALL_BLUE, (ir, iy), (ir, ib), 2)

            arc_r = R * 2
            if not up and not left:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(ix-arc_r, iy-arc_r, arc_r*2, arc_r*2),
                    math.radians(270), math.radians(360), 2)
            if not up and not right:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(ir-arc_r, iy-arc_r, arc_r*2, arc_r*2),
                    math.radians(180), math.radians(270), 2)
            if not down and not left:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(ix-arc_r, ib-arc_r, arc_r*2, arc_r*2),
                    math.radians(0), math.radians(90), 2)
            if not down and not right:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(ir-arc_r, ib-arc_r, arc_r*2, arc_r*2),
                    math.radians(90), math.radians(180), 2)

            if up and left and not ul:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(x-W, y-W, arc_r*2, arc_r*2),
                    math.radians(270), math.radians(360), 2)
            if up and right and not ur:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(x+T-W, y-W, arc_r*2, arc_r*2),
                    math.radians(180), math.radians(270), 2)
            if down and left and not dl:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(x-W, y+T-W, arc_r*2, arc_r*2),
                    math.radians(0), math.radians(90), 2)
            if down and right and not dr:
                pygame.draw.arc(surface, WALL_BLUE,
                    pygame.Rect(x+T-W, y+T-W, arc_r*2, arc_r*2),
                    math.radians(90), math.radians(180), 2)

            if not up:    pygame.draw.line(surface, WALL_HIGHLIGHT, (ix+2, iy+1),  (ir-2, iy+1),  1)
            if not down:  pygame.draw.line(surface, WALL_HIGHLIGHT, (ix+2, ib-1),  (ir-2, ib-1),  1)
            if not left:  pygame.draw.line(surface, WALL_HIGHLIGHT, (ix+1, iy+2),  (ix+1, ib-2),  1)
            if not right: pygame.draw.line(surface, WALL_HIGHLIGHT, (ir-1, iy+2),  (ir-1, ib-2),  1)


def collision(a, b):
    return (a.x < b.x + b.width  and a.x + a.width  > b.x and
            a.y < b.y + b.height and a.y + a.height > b.y)


def direction_to_velocity(direction):
    speed = TILE_SIZE // 4
    if direction == 'U': return (0, -speed)
    if direction == 'D': return (0,  speed)
    if direction == 'L': return (-speed, 0)
    if direction == 'R': return ( speed, 0)
    return (0, 0)


def is_in_tunnel(entity):
    return (entity.y + entity.height // 2) // TILE_SIZE in TUNNEL_ROWS


def try_teleport(entity):
    if not is_in_tunnel(entity):
        return False
    if entity.x + entity.width <= 0:
        entity.x = BOARD_WIDTH
        return True
    if entity.x >= BOARD_WIDTH:
        entity.x = -entity.width
        return True
    return False


def draw_pacman_animated(surface, x, y, size, direction, mouth_angle):
    cx = x + size // 2
    cy = y + size // 2
    radius = size // 2 - 1
    dir_angle = {'R': 0, 'L': 180, 'U': 90, 'D': 270}
    base = dir_angle.get(direction, 0)
    open_start = base + mouth_angle
    open_end   = base - mouth_angle
    pygame.draw.circle(surface, COLOR_YELLOW, (cx, cy), radius)
    if mouth_angle > 1:
        points = [(cx, cy)]
        a1 = math.radians(open_start)
        a2 = math.radians(open_end)
        for i in range(13):
            angle = a1 + (i / 12) * (a2 - a1)
            points.append((cx + radius * math.cos(-angle),
                           cy + radius * math.sin(-angle)))
        if len(points) > 2:
            pygame.draw.polygon(surface, COLOR_BG, points)
    eye_ox = {'R': 4, 'L': -4, 'U': 4,  'D': 4}
    eye_oy = {'R':-8, 'L': -8, 'U':-4, 'D': 6}
    pygame.draw.circle(surface, (0, 0, 0),
                       (cx + eye_ox.get(direction, 4),
                        cy + eye_oy.get(direction, -8)), 2)


def draw_frightened_ghost(surface, x, y, size, flash):
    body_color = FRIGHTENED_FLASH_COLOR if flash else FRIGHTENED_COLOR
    eye_color  = (255, 0, 0) if flash else (255, 255, 255)
    cx = x + size // 2
    cy = y + size // 2
    r  = size // 2 - 2
    pygame.draw.circle(surface, body_color, (cx, cy), r)
    pygame.draw.rect(surface, body_color, pygame.Rect(x+2, cy, size-4, r))
    bump_w = (size - 4) // 3
    for i in range(3):
        bx = x + 2 + i * bump_w + bump_w // 2
        pygame.draw.circle(surface, COLOR_BG, (bx, y + size - 4), bump_w // 2)
    for ex in (cx - r//3, cx + r//3):
        pygame.draw.circle(surface, eye_color, (ex, cy - r//4), 3)


def draw_cherry(surface, x, y, size):
    t = pygame.time.get_ticks()
    pulse = abs(math.sin(t / 400.0))
    glow = int(40 + 20 * pulse)
    cx = x + size // 2
    cy = y + size // 2
    r = size // 2 - 3
    # Glow ring
    pygame.draw.circle(surface, (glow, 0, 0), (cx - 3, cy + 4), r + 3)
    pygame.draw.circle(surface, (glow, 0, 0), (cx + 4, cy + 5), r + 3)
    # Berry bodies
    pygame.draw.circle(surface, (200, 0, 0),   (cx - 3, cy + 4), r)
    pygame.draw.circle(surface, (230, 40, 40),  (cx - 3, cy + 4), r - 2)
    pygame.draw.circle(surface, (200, 0, 0),   (cx + 4, cy + 5), r)
    pygame.draw.circle(surface, (230, 40, 40),  (cx + 4, cy + 5), r - 2)
    # Highlight dots
    pygame.draw.circle(surface, (255, 160, 160), (cx - 4, cy + 2), 2)
    pygame.draw.circle(surface, (255, 160, 160), (cx + 3, cy + 3), 2)
    # Stems
    pygame.draw.line(surface, (0, 180, 0), (cx - 3, cy + 4 - r), (cx + 1, cy - r + 1), 2)
    pygame.draw.line(surface, (0, 180, 0), (cx + 4, cy + 5 - r), (cx + 1, cy - r + 1), 2)
    # Leaf
    leaf_points = [(cx + 1, cy - r + 1), (cx + 8, cy - r - 2), (cx + 5, cy - r + 4)]
    pygame.draw.polygon(surface, (0, 180, 0), leaf_points)


class Block:
    def __init__(self, kind, x, y, width, height, color=None, color_key=None):
        self.kind           = kind
        self.color          = color
        self.color_key      = color_key
        self.x              = x
        self.y              = y
        self.width          = width
        self.height         = height
        self.start_x        = x
        self.start_y        = y
        self.direction      = 'R'
        self.velocity_x     = 0
        self.velocity_y     = 0
        self.frightened     = False
        self.frightened_timer = 0

    def update_velocity(self):
        self.velocity_x, self.velocity_y = direction_to_velocity(self.direction)

    def update_direction(self, direction, walls):
        prev = self.direction
        self.direction = direction
        self.update_velocity()
        self.x += self.velocity_x
        self.y += self.velocity_y
        for wall in walls:
            if collision(self, wall):
                self.x -= self.velocity_x
                self.y -= self.velocity_y
                self.direction = prev
                self.update_velocity()
                return

    def can_move_in_direction(self, direction, walls):
        vx, vy = direction_to_velocity(direction)
        self.x += vx
        self.y += vy
        blocked = any(collision(self, w) for w in walls)
        self.x -= vx
        self.y -= vy
        return not blocked

    def reset(self):
        self.x = self.start_x
        self.y = self.start_y
        self.frightened = False
        self.frightened_timer = 0

    def draw(self, surface, images, frightened_flash=False):
        if self.kind == 'food':
            pygame.draw.rect(surface, self.color,
                             (self.x, self.y, self.width, self.height))
        elif self.kind == 'cherry':
            if 'C' in images:
                surface.blit(images['C'], (self.x, self.y))
            else:
                draw_cherry(surface, self.x, self.y, self.width)
        elif self.kind == 'ghost':
            if self.frightened:
                draw_frightened_ghost(surface, self.x, self.y,
                                      self.width, frightened_flash)
            else:
                img = images.get(self.color_key)
                if img:
                    surface.blit(img, (self.x, self.y))
                else:
                    pygame.draw.circle(surface, self.color,
                                       (self.x + self.width//2, self.y + self.height//2),
                                       self.width//2 - 2)


class CherrySpawn:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.timer = CHERRY_RESPAWN_MS


class Game:
    def __init__(self):
        pygame.init()
        self.screen   = pygame.display.set_mode((BOARD_WIDTH, BOARD_HEIGHT))
        pygame.display.set_caption("Pac-Man")
        self.clock    = pygame.time.Clock()
        self.font     = pygame.font.SysFont("monospace", 16, bold=True)

        self.images = {}
        self._try_load_images()

        self.walls          = []
        self.foods          = []
        self.cherries       = []
        self.cherry_spawns  = []
        self.ghosts         = []
        self.pacman         = None
        self.score          = 0
        self.lives          = 3
        self.game_over      = False
        self.buffered_direction = None

        self.anim_frame   = 0
        self.anim_counter = 0
        self.ANIM_SPEED   = 2

        self._wall_surface = None
        self.current_level = 1

        self.load_map()
        self.randomize_ghosts()

    def _get_maze(self):
        return MAZE if self.current_level % 2 == 1 else MAZE_2

    def _try_load_images(self):
        pairs = [
            ('pacman_R', "pacmanRight.png"), ('pacman_L', "pacmanLeft.png"),
            ('pacman_U', "pacmanUp.png"),    ('pacman_D', "pacmanDown.png"),
            ('b', "blueGhost.png"), ('o', "orangeGhost.png"),
            ('p', "pinkGhost.png"), ('r', "redGhost.png"),
            ('wall', "images.png"), ('C', "cherry.png"),
        ]
        for key, filename in pairs:
            try:
                img = pygame.image.load(filename)
                self.images[key] = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
            except Exception:
                pass

    def _bake_wall_surface(self, maze=None):
        if maze is None:
            maze = self._get_maze()
        surf = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT))
        surf.fill(COLOR_BG)
        draw_classic_walls(surf, maze)
        self._wall_surface = surf

    def load_map(self, maze=None):
        if maze is None:
            maze = self._get_maze()

        self.walls.clear()
        self.foods.clear()
        self.cherries.clear()
        self.cherry_spawns.clear()
        self.ghosts.clear()

        for r in range(ROW_COUNT):
            for c in range(COLUMN_COUNT):
                char = maze[r][c]
                x = c * TILE_SIZE
                y = r * TILE_SIZE
                if char == 'X':
                    self.walls.append(Block('wall', x, y, TILE_SIZE, TILE_SIZE))
                elif char in GHOST_COLORS:
                    g = Block('ghost', x, y, TILE_SIZE, TILE_SIZE,
                              color=GHOST_COLORS[char], color_key=char)
                    self.ghosts.append(g)
                elif char == 'P':
                    self.pacman = Block('pacman', x, y, TILE_SIZE, TILE_SIZE)
                elif char == ' ':
                    self.foods.append(
                        Block('food', x+14, y+14, 4, 4, color=(255, 255, 255)))
                elif char == 'C':
                    self.cherries.append(Block('cherry', x, y, TILE_SIZE, TILE_SIZE))

        self._bake_wall_surface(maze)

    def randomize_ghosts(self):
        for g in self.ghosts:
            g.update_direction(random.choice(DIRECTIONS), self.walls)

    def reset_positions(self):
        self.pacman.reset()
        self.pacman.velocity_x = self.pacman.velocity_y = 0
        self.buffered_direction = None
        for g in self.ghosts:
            g.reset()
            g.update_direction(random.choice(DIRECTIONS), self.walls)

    def frighten_ghosts(self):
        for g in self.ghosts:
            g.frightened = True
            g.frightened_timer = FRIGHTENED_DURATION_MS

    def tick_animation(self):
        self.anim_counter += 1
        if self.anim_counter >= self.ANIM_SPEED:
            self.anim_counter = 0
            self.anim_frame = (self.anim_frame + 1) % len(MOUTH_FRAMES)

    def move(self, dt):
        if self.buffered_direction is not None:
            if self.pacman.can_move_in_direction(self.buffered_direction, self.walls):
                self.pacman.direction = self.buffered_direction
                self.pacman.update_velocity()
                self.buffered_direction = None

        self.pacman.x += self.pacman.velocity_x
        self.pacman.y += self.pacman.velocity_y

        if not try_teleport(self.pacman):
            for wall in self.walls:
                if collision(self.pacman, wall):
                    self.pacman.x -= self.pacman.velocity_x
                    self.pacman.y -= self.pacman.velocity_y
                    break

        for g in self.ghosts:
            if g.frightened:
                g.frightened_timer -= dt
                if g.frightened_timer <= 0:
                    g.frightened = False
                    g.frightened_timer = 0

        for cs in self.cherry_spawns[:]:
            cs.timer -= dt
            if cs.timer <= 0:
                self.cherry_spawns.remove(cs)
                self.cherries.append(Block('cherry', cs.x, cs.y, TILE_SIZE, TILE_SIZE))

        skip_tick = (pygame.time.get_ticks() // (1000 // FPS)) % 2 == 0

        for g in self.ghosts:
            if collision(g, self.pacman):
                if g.frightened:
                    self.score += 200
                    g.reset()
                    g.update_direction(random.choice(DIRECTIONS), self.walls)
                else:
                    self.lives -= 1
                    if self.lives == 0:
                        self.game_over = True
                        return
                    self.reset_positions()
                    return

            if g.y == TILE_SIZE * 9 and g.direction not in ('U', 'D'):
                g.update_direction('U', self.walls)

            if g.frightened and skip_tick:
                continue

            g.x += g.velocity_x
            g.y += g.velocity_y
            teleported = try_teleport(g)
            if not teleported:
                if (any(collision(g, w) for w in self.walls) or
                        g.x <= 0 or g.x + g.width >= BOARD_WIDTH):
                    g.x -= g.velocity_x
                    g.y -= g.velocity_y
                    g.update_direction(random.choice(DIRECTIONS), self.walls)

        for food in self.foods[:]:
            if collision(self.pacman, food):
                self.foods.remove(food)
                self.score += 10
                break

        # Cherry = power pellet replacement: frightens ghosts + respawns after delay
        for cherry in self.cherries[:]:
            if collision(self.pacman, cherry):
                self.cherries.remove(cherry)
                self.score += 50
                self.frighten_ghosts()
                self.cherry_spawns.append(CherrySpawn(cherry.x, cherry.y))
                break

        if not self.foods:
            self.current_level += 1
            self.load_map()
            self.reset_positions()

    def _frightened_flash(self):
        any_frightened = any(g.frightened for g in self.ghosts)
        if not any_frightened:
            return False
        min_timer = min((g.frightened_timer for g in self.ghosts if g.frightened),
                        default=0)
        if min_timer < FRIGHTENED_FLASH_START:
            return (pygame.time.get_ticks() // 125) % 2 == 0
        return False

    def draw_pacman(self):
        p = self.pacman
        half = MOUTH_FRAMES[self.anim_frame]
        sprite_key = f'pacman_{p.direction}'
        if sprite_key in self.images:
            if half <= 5:
                pygame.draw.circle(self.screen, COLOR_YELLOW,
                                   (p.x + TILE_SIZE//2, p.y + TILE_SIZE//2),
                                   TILE_SIZE//2 - 1)
            else:
                self.screen.blit(self.images[sprite_key], (p.x, p.y))
        else:
            draw_pacman_animated(self.screen, p.x, p.y, TILE_SIZE, p.direction, half)

    def draw(self):
        self.screen.fill(COLOR_BG)
        if self._wall_surface:
            self.screen.blit(self._wall_surface, (0, 0))

        for food in self.foods:
            food.draw(self.screen, self.images)
        for cherry in self.cherries:
            cherry.draw(self.screen, self.images)

        flash = self._frightened_flash()
        for g in self.ghosts:
            g.draw(self.screen, self.images, frightened_flash=flash)

        self.draw_pacman()

        any_frightened = any(g.frightened for g in self.ghosts)
        if self.game_over:
            msg = f"GAME OVER! Score: {self.score}  — Press arrow key to restart"
        elif any_frightened:
            min_t = min(g.frightened_timer for g in self.ghosts if g.frightened)
            msg = f"Lv:{self.current_level}  Lives:{self.lives}  Score:{self.score}  FRIGHTENED:{min_t/1000:.1f}s"
        else:
            msg = f"Lv:{self.current_level}  Lives:{self.lives}  Score:{self.score}"
        self.screen.blit(self.font.render(msg, True, COLOR_TEXT),
                         (TILE_SIZE//2, TILE_SIZE//4))
        pygame.display.flip()

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if self.game_over:
                self.current_level = 1
                self.load_map()
                self.reset_positions()
                self.lives = 3
                self.score = 0
                self.game_over = False
                self.randomize_ghosts()
                return
            direction = None
            if   event.key in (pygame.K_UP,    pygame.K_w): direction = 'U'
            elif event.key in (pygame.K_DOWN,  pygame.K_s): direction = 'D'
            elif event.key in (pygame.K_LEFT,  pygame.K_a): direction = 'L'
            elif event.key in (pygame.K_RIGHT, pygame.K_d): direction = 'R'
            if direction:
                if self.pacman.can_move_in_direction(direction, self.walls):
                    self.pacman.direction = direction
                    self.pacman.update_velocity()
                    self.buffered_direction = None
                else:
                    self.buffered_direction = direction

    def run(self):
        last_time = pygame.time.get_ticks()
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                self.handle_input(event)

            now = pygame.time.get_ticks()
            dt  = now - last_time
            last_time = now

            if not self.game_over:
                self.tick_animation()
                self.move(dt)

            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()