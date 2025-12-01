import pygame
import math
import sys

# --- Constants ---
WIDTH = 800
HEIGHT = 800
ROWS = 10 
COLS = 10
CELL_SIZE = WIDTH // COLS

# Colors
WHITE = (255, 255, 255)    # Walkable
BLACK = (0, 0, 0)          # Obstacle
GREEN = (0, 255, 0)        # Open Set
RED = (255, 0, 0)          # Closed Set
BLUE = (0, 0, 255)         # Start/End
PATH_COLOR = (0, 100, 255) # Final Path Blue
GREY = (128, 128, 128)     # Grid Lines
TEXT_COLOR = (0, 0, 0)

# Movement Costs
STRAIGHT_COST = 10
DIAGONAL_COST = 14

pygame.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("A* Visualization")
FONT_MAIN = pygame.font.SysFont('arial', 20, bold=True)
FONT_SMALL = pygame.font.SysFont('arial', 12)

class Node:
    def __init__(self, row, col):
        self.row = row
        self.col = col
        self.x = col * CELL_SIZE
        self.y = row * CELL_SIZE
        self.color = WHITE
        self.neighbors = []
        
        # A* Costs
        self.g_cost = float('inf')
        self.h_cost = 0
        self.f_cost = float('inf')
        self.parent = None
        
    def get_pos(self):
        return self.row, self.col

    def is_closed(self):
        return self.color == RED

    def is_open(self):
        return self.color == GREEN

    def is_barrier(self):
        return self.color == BLACK

    def reset(self):
        self.color = WHITE
        self.g_cost = float('inf')
        self.h_cost = 0
        self.f_cost = float('inf')
        self.parent = None

    def make_start(self):
        self.color = BLUE

    def make_closed(self):
        self.color = RED

    def make_open(self):
        self.color = GREEN

    def make_barrier(self):
        self.color = BLACK

    def make_end(self):
        self.color = BLUE

    def make_path(self):
        self.color = PATH_COLOR

    def draw(self, win):
        pygame.draw.rect(win, self.color, (self.x, self.y, CELL_SIZE, CELL_SIZE))
        
        # Only draw costs if the node is Open, Closed, or part of the Path
        # AND it isn't the Start or End node (to keep those clean)
        if self.color in [GREEN, RED, PATH_COLOR] and self.f_cost != float('inf'):
            # F Cost (Center, Large)
            f_text = FONT_MAIN.render(f"{int(self.f_cost)}", True, TEXT_COLOR)
            win.blit(f_text, (self.x + CELL_SIZE//2 - f_text.get_width()//2, 
                              self.y + CELL_SIZE//2 - f_text.get_height()//2))
            
            # G Cost (Top Left, Small)
            g_text = FONT_SMALL.render(f"{int(self.g_cost)}", True, TEXT_COLOR)
            win.blit(g_text, (self.x + 5, self.y + 5))
            
            # H Cost (Top Right, Small)
            h_text = FONT_SMALL.render(f"{int(self.h_cost)}", True, TEXT_COLOR)
            win.blit(h_text, (self.x + CELL_SIZE - h_text.get_width() - 5, self.y + 5))

    def update_neighbors(self, grid):
        self.neighbors = []
        # Directions: (d_row, d_col, cost)
        directions = [
            (-1, 0, STRAIGHT_COST), (1, 0, STRAIGHT_COST), (0, -1, STRAIGHT_COST), (0, 1, STRAIGHT_COST), 
            (-1, -1, DIAGONAL_COST), (-1, 1, DIAGONAL_COST), (1, -1, DIAGONAL_COST), (1, 1, DIAGONAL_COST)
        ]

        for dr, dc, cost in directions:
            n_row, n_col = self.row + dr, self.col + dc
            if 0 <= n_row < ROWS and 0 <= n_col < COLS:
                neighbor = grid[n_row][n_col]
                if not neighbor.is_barrier():
                    self.neighbors.append((neighbor, cost))

    def __lt__(self, other):
        if self.f_cost == other.f_cost:
            return self.h_cost < other.h_cost
        return self.f_cost < other.f_cost

def h_score(p1, p2):
    x1, y1 = p1
    x2, y2 = p2
    dx = abs(x1 - x2)
    dy = abs(y1 - y2)
    return DIAGONAL_COST * min(dx, dy) + STRAIGHT_COST * abs(dx - dy)

def reconstruct_path(current_node, draw):
    while current_node.parent is not None:
        current_node = current_node.parent
        if current_node.parent is None: 
            break
        current_node.make_path()
        draw()

def algorithm(draw, grid, start, end):
    count = 0
    open_set = {start}
    closed_set = set()
    
    start.g_cost = 0
    start.f_cost = h_score(start.get_pos(), end.get_pos())

    while open_set:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        current = min(open_set, key=lambda n: (n.f_cost, n.h_cost))
        
        if current == end:
            reconstruct_path(end, draw) 
            end.make_end()  
            start.make_start() 
            return True

        open_set.remove(current)
        closed_set.add(current)
        
        if current != start and current != end:
            current.make_closed()

        for neighbor, move_cost in current.neighbors:
            if neighbor in closed_set:
                continue

            temp_g_cost = current.g_cost + move_cost

            if temp_g_cost < neighbor.g_cost:
                neighbor.parent = current
                neighbor.g_cost = temp_g_cost
                neighbor.h_cost = h_score(neighbor.get_pos(), end.get_pos())
                neighbor.f_cost = neighbor.g_cost + neighbor.h_cost

                if neighbor not in open_set:
                    open_set.add(neighbor)
                    if neighbor != end:
                        neighbor.make_open()

        draw()
        pygame.time.delay(2000) 

    return False

def make_grid(rows, cols):
    grid = []
    for i in range(rows):
        grid.append([])
        for j in range(cols):
            node = Node(i, j)
            grid[i].append(node)
    return grid

def draw_grid_lines(win, rows, cols):
    for i in range(rows):
        pygame.draw.line(win, GREY, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE))
    for j in range(cols):
        pygame.draw.line(win, GREY, (j * CELL_SIZE, 0), (j * CELL_SIZE, HEIGHT))

def draw(win, grid, rows, cols):
    win.fill(WHITE)
    for row in grid:
        for node in row:
            node.draw(win)
    draw_grid_lines(win, rows, cols)
    pygame.display.update()

def main():
    grid = make_grid(ROWS, COLS)
    start = None
    end = None
    run = True

    while run:
        draw(WIN, grid, ROWS, COLS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if pygame.mouse.get_pressed()[0]: 
                pos = pygame.mouse.get_pos()
                row, col = pos[1] // CELL_SIZE, pos[0] // CELL_SIZE
                if 0 <= row < ROWS and 0 <= col < COLS:
                    node = grid[row][col]
                    if not start and node != end:
                        start = node
                        start.make_start()
                    elif not end and node != start:
                        end = node
                        end.make_end()
                    elif node != end and node != start:
                        node.make_barrier()

            elif pygame.mouse.get_pressed()[2]: 
                pos = pygame.mouse.get_pos()
                row, col = pos[1] // CELL_SIZE, pos[0] // CELL_SIZE
                if 0 <= row < ROWS and 0 <= col < COLS:
                    node = grid[row][col]
                    node.reset()
                    if node == start:
                        start = None
                    elif node == end:
                        end = None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and start and end:
                    for row in grid:
                        for node in row:
                            node.update_neighbors(grid)
                    algorithm(lambda: draw(WIN, grid, ROWS, COLS), grid, start, end)

                if event.key == pygame.K_c:
                    start = None
                    end = None
                    grid = make_grid(ROWS, COLS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
