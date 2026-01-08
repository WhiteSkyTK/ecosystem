import pygame
import random
import statistics # Helps us calculate average speed easily

# --- CONFIGURATION ---
WIDTH = 1000
HEIGHT = 700
FPS = 30
CELL_SIZE = 8

UI_HEIGHT = 200
WORLD_HEIGHT = HEIGHT - UI_HEIGHT
COLS = WIDTH // CELL_SIZE
ROWS = WORLD_HEIGHT // CELL_SIZE

# COLORS
COLOR_DIRT = (50, 40, 30)
COLOR_GRASS = (34, 150, 34)
COLOR_FOX = (220, 60, 60)
BLACK = (10, 10, 15)
UI_BG = (20, 20, 25)
GRAPH_BG = (40, 40, 50)
WHITE = (255, 255, 255)
GREY = (150, 150, 150)
BLUE = (50, 150, 255)
YELLOW = (255, 204, 0)
GREEN = (50, 255, 50)
RED = (255, 50, 50)
CYAN = (0, 255, 255) # Color for Average Speed line

# GLOBAL PARAMETERS
PARAMS = {
    "grass_rate": 0.1,      # Grass grows a bit faster to support high metabolism
    "rabbit_breed": 20.0, 
    "fox_breed": 50.0,    
    "fox_starve": 1.0,
    "mutation_rate": 0.1,   # How much speed changes per generation
    "auto_balance": False
}

class Creature:
    def __init__(self, x, y, energy, type_name, speed=1.0):
        self.x = x
        self.y = y
        self.energy = energy
        self.type = type_name
        self.alive = True
        self.speed = speed # 1.0 = Normal, 2.0 = Fast, 0.5 = Slow

    def move(self):
        # SPEED LOGIC:
        # If speed is 2.0, we move twice.
        # If speed is 1.5, we move once, and have a 50% chance to move again.
        
        moves_to_make = int(self.speed)
        remainder = self.speed - moves_to_make
        if random.random() < remainder:
            moves_to_make += 1
            
        for _ in range(moves_to_make):
            dx = random.choice([-1, 0, 1])
            dy = random.choice([-1, 0, 1])
            self.x = (self.x + dx) % COLS
            self.y = (self.y + dy) % ROWS
        
        # ENERGY COST:
        # Moving faster burns more energy!
        base_loss = 1.0
        if self.type == "fox": 
            base_loss = PARAMS["fox_starve"]
            
        # Physics: Kinetic Energy formula is 1/2 mv^2, but linear cost (speed * cost) 
        # is usually more stable for game balance.
        self.energy -= base_loss * self.speed

class Ecosystem:
    def __init__(self):
        self.grid = [[0 for _ in range(COLS)] for _ in range(ROWS)]
        self.rabbits = []
        self.foxes = []
        
        # History lists
        self.hist_r = []
        self.hist_f = []
        self.hist_speed = [] # Track evolution

        # Spawn Grass
        for y in range(ROWS):
            for x in range(COLS):
                if random.random() < 0.5: self.grid[y][x] = 1

        # Spawn Critters (Random Speeds!)
        for _ in range(200):
            # Speed varies from 0.8 (Slow) to 1.5 (Fast) initially
            start_speed = random.uniform(0.8, 1.5)
            self.rabbits.append(Creature(random.randint(0, COLS-1), random.randint(0, ROWS-1), 20, "rabbit", start_speed))
            
        for _ in range(50):
            # Foxes stay speed 1.0 for now to act as the "Control"
            self.foxes.append(Creature(random.randint(0, COLS-1), random.randint(0, ROWS-1), 40, "fox", 1.0))

    def update(self):
        # Auto Balance Logic (Simplified for Evolution)
        if PARAMS["auto_balance"]:
            if len(self.rabbits) < 50: PARAMS["grass_rate"] += 0.001
            elif len(self.rabbits) > 800: PARAMS["grass_rate"] -= 0.001

        # 1. Grow Grass
        for y in range(ROWS):
            for x in range(COLS):
                if self.grid[y][x] == 0 and random.random() < PARAMS["grass_rate"]:
                    self.grid[y][x] = 1

        # 2. Update Rabbits
        rabbit_map = {}
        total_speed = 0
        
        for r in self.rabbits:
            r.move()
            total_speed += r.speed
            
            # Eat Grass
            if self.grid[r.y][r.x] == 1:
                self.grid[r.y][r.x] = 0
                r.energy += 5 
            
            # Breed with Mutation
            if r.energy >= PARAMS["rabbit_breed"]:
                r.energy /= 2
                # MUTATION: Baby gets parent speed +/- 0.1
                baby_speed = r.speed + random.uniform(-PARAMS["mutation_rate"], PARAMS["mutation_rate"])
                baby_speed = max(0.5, min(5.0, baby_speed)) # Clamp speed limits
                self.rabbits.append(Creature(r.x, r.y, 10, "rabbit", baby_speed))
            
            if r.energy <= 0: r.alive = False
            if r.alive: rabbit_map[(r.x, r.y)] = r

        # 3. Update Foxes
        for f in self.foxes:
            f.move()
            key = (f.x, f.y)
            if key in rabbit_map:
                prey = rabbit_map[key]
                if prey.alive:
                    prey.alive = False
                    del rabbit_map[key]
                    f.energy += 30
            
            if f.energy >= PARAMS["fox_breed"]:
                f.energy /= 2
                self.foxes.append(Creature(f.x, f.y, 20, "fox", 1.0)) # Foxes don't evolve yet
            
            if f.energy <= 0: f.alive = False

        # Cleanup
        self.rabbits = [r for r in self.rabbits if r.alive]
        self.foxes = [f for f in self.foxes if f.alive]

        # Record Data
        if len(self.hist_r) > 500: 
            self.hist_r.pop(0)
            self.hist_f.pop(0)
            self.hist_speed.pop(0)
            
        self.hist_r.append(len(self.rabbits))
        self.hist_f.append(len(self.foxes))
        
        # Calculate Average Speed
        if len(self.rabbits) > 0:
            avg_speed = total_speed / len(self.rabbits)
        else:
            avg_speed = 0
        self.hist_speed.append(avg_speed)

    def draw_world(self, screen):
        screen.fill(COLOR_DIRT, (0, 0, WIDTH, WORLD_HEIGHT))
        for y in range(ROWS):
            for x in range(COLS):
                if self.grid[y][x] == 1:
                    pygame.draw.rect(screen, COLOR_GRASS, (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE))

        for r in self.rabbits:
            # Color based on speed!
            # Slow (0.5) = Dark Grey, Fast (3.0) = Bright White
            intensity = min(255, max(50, int(r.speed * 100)))
            color = (intensity, intensity, intensity)
            pygame.draw.rect(screen, color, (r.x*CELL_SIZE, r.y*CELL_SIZE, CELL_SIZE, CELL_SIZE))
            
        for f in self.foxes:
            pygame.draw.rect(screen, COLOR_FOX, (f.x*CELL_SIZE, f.y*CELL_SIZE, CELL_SIZE, CELL_SIZE))

    def draw_graph(self, screen, font):
        graph_x = 320
        graph_y = WORLD_HEIGHT + 10
        graph_w = WIDTH - 340
        graph_h = UI_HEIGHT - 20
        
        rect = pygame.Rect(graph_x, graph_y, graph_w, graph_h)
        pygame.draw.rect(screen, GRAPH_BG, rect)
        pygame.draw.rect(screen, GREY, rect, 2)

        if len(self.hist_r) < 2: return
        
        # Scale for Population (Left Axis)
        max_pop = max(1, max(self.hist_r + self.hist_f))
        
        # Scale for Speed (Right Axis, usually 0.0 to 4.0)
        max_speed = 4.0 

        def draw_line(data, color, is_speed=False):
            points = []
            for i, val in enumerate(data):
                px = graph_x + (i / 500) * graph_w
                scale = max_speed if is_speed else max_pop
                py = (graph_y + graph_h - 10) - (val / scale * (graph_h - 20))
                points.append((px, py))
            if len(points) > 1:
                pygame.draw.lines(screen, color, False, points, 2)

        draw_line(self.hist_r, WHITE)
        draw_line(self.hist_f, COLOR_FOX)
        draw_line(self.hist_speed, CYAN, is_speed=True) # Speed Line

        # Stats Overlay
        stats_bg = pygame.Surface((140, 80))
        stats_bg.set_alpha(200); stats_bg.fill(BLACK)
        screen.blit(stats_bg, (graph_x + 10, graph_y + 10))
        
        screen.blit(font.render(f"Rabbits: {self.hist_r[-1]}", True, WHITE), (graph_x + 20, graph_y + 15))
        screen.blit(font.render(f"Foxes:   {self.hist_f[-1]}", True, COLOR_FOX), (graph_x + 20, graph_y + 35))
        
        # Show Avg Speed
        avg = self.hist_speed[-1] if self.hist_speed else 0
        screen.blit(font.render(f"Avg Speed: {avg:.2f}", True, CYAN), (graph_x + 20, graph_y + 55))

class Slider:
    def __init__(self, x, y, w, min_v, max_v, key, label):
        self.rect = pygame.Rect(x, y, w, 20)
        self.min = min_v
        self.max = max_v
        self.key = key
        self.label = label
        self.dragging = False

    def handle_event(self, event):
        if PARAMS["auto_balance"]: return
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos): self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP: self.dragging = False
        
        if self.dragging and event.type == pygame.MOUSEMOTION:
            rel_x = event.pos[0] - self.rect.x
            ratio = max(0, min(1, rel_x / self.rect.width))
            PARAMS[self.key] = self.min + (self.max - self.min) * ratio

    def draw(self, screen, font):
        val = PARAMS[self.key]
        col = GREEN if PARAMS["auto_balance"] else WHITE
        label_surf = font.render(f"{self.label}: {val:.2f}", True, col)
        screen.blit(label_surf, (self.rect.x, self.rect.y - 18))
        pygame.draw.rect(screen, (60, 60, 70), self.rect)
        handle_x = self.rect.x + ((val - self.min) / (self.max - self.min)) * self.rect.width
        handle_col = GREEN if PARAMS["auto_balance"] else BLUE
        pygame.draw.rect(screen, handle_col, (handle_x - 5, self.rect.y - 5, 10, 30))

class Button:
    def __init__(self, x, y, w, h, text):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                PARAMS["auto_balance"] = not PARAMS["auto_balance"]
                return True
        return False
    def draw(self, screen, font):
        col = GREEN if PARAMS["auto_balance"] else RED
        pygame.draw.rect(screen, col, self.rect, border_radius=5)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=5)
        txt = font.render(self.text, True, BLACK if PARAMS["auto_balance"] else WHITE)
        txt_rect = txt.get_rect(center=self.rect.center)
        screen.blit(txt, txt_rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Evolution Simulator")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 14)
    title_font = pygame.font.SysFont("Arial", 16, bold=True)

    world = Ecosystem()
    
    sliders = [
        Slider(20, WORLD_HEIGHT + 40, 250, 0.01, 0.2, "grass_rate", "Grass Growth Rate"),
        Slider(20, WORLD_HEIGHT + 80, 250, 10, 100, "rabbit_breed", "Rabbit Breed Cost"),
        Slider(20, WORLD_HEIGHT + 120, 250, 20, 200, "fox_breed", "Fox Breed Cost"),
        Slider(20, WORLD_HEIGHT + 160, 250, 0.1, 2.0, "fox_starve", "Fox Hunger Speed")
    ]
    
    btn_auto = Button(20, WORLD_HEIGHT - 40, 150, 30, "AUTO-BALANCE")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.pos[1] < WORLD_HEIGHT - 50: world = Ecosystem() 
            btn_auto.handle_event(event)
            for s in sliders: s.handle_event(event)

        world.update()
        world.draw_world(screen)
        
        # UI
        pygame.draw.rect(screen, UI_BG, (0, WORLD_HEIGHT, WIDTH, UI_HEIGHT))
        pygame.draw.line(screen, GREY, (0, WORLD_HEIGHT), (WIDTH, WORLD_HEIGHT), 2)
        screen.blit(title_font.render("CONTROLS", True, YELLOW), (20, WORLD_HEIGHT + 5))
        for s in sliders: s.draw(screen, font)
        btn_auto.draw(screen, title_font)
        
        screen.blit(title_font.render("EVOLUTION DATA (Cyan Line = Avg Speed)", True, YELLOW), (320, WORLD_HEIGHT + 5))
        world.draw_graph(screen, font)
        
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()