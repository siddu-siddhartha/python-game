import pygame
import random
import math

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
TILE_SIZE = 40
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (200, 50, 50)     # Enemy Color
GREEN = (50, 200, 50)   # Player Color
BLUE = (50, 50, 200)    # Floor Color
YELLOW = (255, 215, 0)  # Treasure Color

# --- Classes ---

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.speed = 10
        self.health = 100

    def update(self, keys):
        # Movement
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
        if keys[pygame.K_UP]:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN]:
            self.rect.y += self.speed

        # Keep player on screen
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)
        self.speed = 8  # Slower than player

    def update(self, player_rect, enemies_group):
        # Basic AI: Move towards the player
        dx = player_rect.x - self.rect.x
        dy = player_rect.y - self.rect.y
        dist = math.hypot(dx, dy)

        if dist != 0:
            dx, dy = dx / dist, dy / dist  # Normalize
            
            # Calculate new position
            new_x = self.rect.x + dx * self.speed
            new_y = self.rect.y + dy * self.speed
            
            # Create a temporary rect for the new position
            new_rect = pygame.Rect(new_x, new_y, TILE_SIZE, TILE_SIZE)
            
            # Check if new position would collide with other enemies
            collision = False
            for enemy in enemies_group:
                if enemy != self and new_rect.colliderect(enemy.rect):
                    collision = True
                    break
            
            # Only move if no collision
            if not collision:
                self.rect.x = new_x
                self.rect.y = new_y

class Treasure(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE // 2, TILE_SIZE // 2))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.center = (x + TILE_SIZE//2, y + TILE_SIZE//2)

# --- Main Game Loop ---

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Mini RPG Adventure")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 36)

    # Sprite Groups
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    treasures = pygame.sprite.Group()

    # Create Player
    player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    all_sprites.add(player)

    # Spawn initial enemies and treasure
    for _ in range(3):
        x = random.randint(0, SCREEN_WIDTH - TILE_SIZE)
        y = random.randint(0, SCREEN_HEIGHT - TILE_SIZE)
        enemy = Enemy(x, y)
        all_sprites.add(enemy)
        enemies.add(enemy)

    for _ in range(10):
        x = random.randint(0, SCREEN_WIDTH - TILE_SIZE)
        y = random.randint(0, SCREEN_HEIGHT - TILE_SIZE)
        treasure = Treasure(x, y)
        all_sprites.add(treasure)
        treasures.add(treasure)

    score = 0
    running = True

    while running:
        # 1. Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()

        # 2. Update
        player.update(keys)
        enemies.update(player.rect, enemies)

        # Collision: Player vs Treasure
        hits = pygame.sprite.spritecollide(player, treasures, True)
        for hit in hits:
            score += 10
            # Spawn a new treasure to keep game going
            t = Treasure(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT))
            all_sprites.add(t)
            treasures.add(t)

        # Collision: Player vs Enemy
        if pygame.sprite.spritecollideany(player, enemies):
            player.health -= 1
            if player.health <= 0:
                print("Game Over! Final Score:", score)
                running = False

        # 3. Draw
        screen.fill(BLACK)  # Background
        all_sprites.draw(screen)

        # UI (Health and Score)
        score_text = font.render(f"Score: {score}", True, WHITE)
        health_text = font.render(f"Health: {player.health}", True, WHITE)
        screen.blit(score_text, (10, 10))
        screen.blit(health_text, (10, 50))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
