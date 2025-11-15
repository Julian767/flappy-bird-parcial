import pygame
import random
import sys


pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 510
SCREEN_HEIGHT = 740
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird - Parcial")

CLOCK = pygame.time.Clock()
FPS = 60


try:
    BACKGROUND = pygame.image.load("assets/background-day.png").convert()
    PIPE_IMG = pygame.image.load("assets/pipe-red.png").convert_alpha()
    GAMEOVER_IMG = pygame.image.load("assets/gameover.png").convert_alpha()

    BIRD_FRAMES = [
        pygame.image.load("assets/bluebird-upflap.png").convert_alpha(),
        pygame.image.load("assets/bluebird-midflap.png").convert_alpha(),
        pygame.image.load("assets/bluebird-downflap.png").convert_alpha()
    ]

    FLAP_SOUND = pygame.mixer.Sound("assets/sfx_wing.wav")
    POINT_SOUND = pygame.mixer.Sound("assets/sfx_point.wav")
    HIT_SOUND = pygame.mixer.Sound("assets/sfx_hit.wav")
except Exception as e:
    print("Error cargando assets:", e)
    pygame.quit()
    sys.exit(1)

BACKGROUND = pygame.transform.scale(BACKGROUND, (SCREEN_WIDTH, SCREEN_HEIGHT))
FONT = pygame.font.SysFont("Arial", 28)

GRAVITY = 0.5 * 0.5
JUMP_STRENGTH = -8 * 0.5
PIPE_SPEED = 3
PIPE_GAP = 200
PIPE_INTERVAL = 1400
GROUND_MARGIN = 20


class Bird:
    def __init__(self):
        self.frames = BIRD_FRAMES
        self.frame_index = 0
        self.animation_timer = 0
        self.image = self.frames[self.frame_index]
        self.x = 70
        self.y = SCREEN_HEIGHT // 2
        self.velocity = 0
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity

        self.animation_timer += 1
        if self.animation_timer >= 5:
            self.frame_index = (self.frame_index + 1) % len(self.frames)
            self.image = self.frames[self.frame_index]
            self.animation_timer = 0

        if self.y < 0:
            self.y = 0
            self.velocity = 0
        if self.y > SCREEN_HEIGHT - self.image.get_height() - GROUND_MARGIN:
            self.y = SCREEN_HEIGHT - self.image.get_height() - GROUND_MARGIN
            self.velocity = 0

        self.rect.topleft = (self.x, self.y)

    def flap(self):
        self.velocity = JUMP_STRENGTH
        FLAP_SOUND.play()

    def draw(self, surface):
        surface.blit(self.image, (self.x, self.y))


class Pipe:
    def __init__(self, x):
        self.x = x
        self.gap_y = random.randint(160, SCREEN_HEIGHT - 160)
        self.passed = False
        self.top_rect = PIPE_IMG.get_rect(midbottom=(self.x, self.gap_y - PIPE_GAP // 2))
        self.bottom_rect = PIPE_IMG.get_rect(midtop=(self.x, self.gap_y + PIPE_GAP // 2))

    def update(self):
        self.x -= PIPE_SPEED
        self.top_rect.centerx = self.x
        self.bottom_rect.centerx = self.x

    def draw(self, surface):
        top_img = pygame.transform.flip(PIPE_IMG, False, True)
        surface.blit(top_img, self.top_rect.topleft)
        surface.blit(PIPE_IMG, self.bottom_rect.topleft)

    def offscreen(self):
        return self.x < -PIPE_IMG.get_width()

    def collide(self, bird_rect):
        return self.top_rect.colliderect(bird_rect) or self.bottom_rect.colliderect(bird_rect)

def show_start_screen():
    SCREEN.blit(BACKGROUND, (0, 0))
    title = FONT.render("BIRDSFLY", True, (255, 255, 255))
    prompt = FONT.render("Presiona ESPACIO para comenzar", True, (255, 255, 255))
    SCREEN.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
    SCREEN.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, 300))
    pygame.display.flip()

    waiting = True
    while waiting:
        CLOCK.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False

def show_game_over_screen():
    SCREEN.blit(BACKGROUND, (0, 0))
    SCREEN.blit(GAMEOVER_IMG, (
        SCREEN_WIDTH // 2 - GAMEOVER_IMG.get_width() // 2,
        SCREEN_HEIGHT // 2 - GAMEOVER_IMG.get_height() // 2
    ))
    prompt = FONT.render("Presiona ESPACIO para reiniciar", True, (255, 255, 255))
    SCREEN.blit(prompt, (SCREEN_WIDTH // 2 - prompt.get_width() // 2, SCREEN_HEIGHT // 2 + 100))
    pygame.display.flip()

    waiting = True
    while waiting:
        CLOCK.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False


def main():
    while True:
        show_start_screen()

        bird = Bird()
        pipes = []
        score = 0
        last_pipe_time = pygame.time.get_ticks()
        running = True

        while running:
            CLOCK.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    bird.flap()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    bird.flap()

            SCREEN.blit(BACKGROUND, (0, 0))

            now = pygame.time.get_ticks()
            if now - last_pipe_time > PIPE_INTERVAL:
                pipes.append(Pipe(x=SCREEN_WIDTH + 40))
                last_pipe_time = now

            bird.update()
            bird.draw(SCREEN)

            for pipe in pipes[:]:
                pipe.update()
                pipe.draw(SCREEN)

                if pipe.collide(bird.rect):
                    HIT_SOUND.play()
                    running = False
                    break

                if not pipe.passed and pipe.x + PIPE_IMG.get_width() < bird.x:
                    pipe.passed = True
                    score += 1
                    POINT_SOUND.play()

                if pipe.offscreen():
                    pipes.remove(pipe)

            score_text = FONT.render(f"Score: {score}", True, (255, 255, 255))
            size_text = FONT.render(f"{SCREEN_WIDTH}x{SCREEN_HEIGHT}", True, (255, 255, 255))
            SCREEN.blit(score_text, (15, 15))
            SCREEN.blit(size_text, (SCREEN_WIDTH - size_text.get_width() - 15, 15))

            pygame.display.flip()

        show_game_over_screen()

if __name__ == "__main__":
    main()

