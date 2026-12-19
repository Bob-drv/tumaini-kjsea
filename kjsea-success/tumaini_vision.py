import os
import random
import pygame
from PIL import Image

# --- CONFIGURATION ---
PHOTO_BASES = ["sis1", "sis2", "sis3", "sis4"]
WIN_W, WIN_H = 1000, 720
STEP = 4  # Smaller = sharper photo (3 or 4 gives super clear detail)
FPS = 60

def find_photos():
    found = []
    exts = [".jpg", ".jpeg", ".jpg.jpeg", ".png"]
    for base in PHOTO_BASES:
        for ext in exts:
            if os.path.exists(base + ext):
                found.append(base + ext)
                break
    return found

class Particle:
    def __init__(self, tx, ty, color):
        self.tx = tx
        self.ty = ty
        self.color = color
        self.x = random.uniform(0, WIN_W)
        self.y = random.uniform(0, WIN_H)
        self.speed = random.uniform(0.055, 0.11)
        self.radius = random.choice([2, 3])

    def update(self):
        self.x += (self.tx - self.x) * self.speed
        self.y += (self.ty - self.y) * self.speed

def load_particles(image_path):
    img = Image.open(image_path).convert("RGB")
    max_w, max_h = int(WIN_W * 0.78), int(WIN_H * 0.78)
    img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    w, h = img.size
    off_x = (WIN_W - w) // 2
    off_y = (WIN_H - h) // 2 - 15

    particles = []
    for y in range(0, h, STEP):
        for x in range(0, w, STEP):
            r, g, b = img.getpixel((x, y))
            if r + g + b > 20:
                particles.append(Particle(off_x + x, off_y + y, (r, g, b)))
    random.shuffle(particles)
    return particles

def main():
    photos = find_photos()
    if not photos:
        print("Error: Save sis1.jpg, sis2.jpg, sis3.jpg, sis4.jpg in this folder first!")
        return

    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Tumaini Big JJ // Grade 9 KJSEA Vision")
    clock = pygame.time.Clock()

    font_title = pygame.font.SysFont("georgia", 32, bold=True)
    font_sub = pygame.font.SysFont("consolas", 20, bold=True)

    photo_idx = 0
    particles = load_particles(photos[photo_idx])
    frame_count = 0
    zoom = 1.0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    photo_idx = (photo_idx + 1) % len(photos)
                    particles = load_particles(photos[photo_idx])
                    frame_count = 0
                    zoom = 1.0

        canvas = pygame.Surface((WIN_W, WIN_H))
        canvas.fill((5, 5, 8))

        for p in particles:
            p.update()
            pygame.draw.circle(canvas, p.color, (int(p.x), int(p.y)), p.radius)

        frame_count += 1

        if frame_count > 150:
            zoom = min(1.28, zoom + 0.0016)

        if zoom > 1.0:
            zw, zh = int(WIN_W * zoom), int(WIN_H * zoom)
            scaled = pygame.transform.smoothscale(canvas, (zw, zh))
            screen.blit(scaled, ((WIN_W - zw) // 2, (WIN_H - zh) // 2))
        else:
            screen.blit(canvas, (0, 0))

        if frame_count < 90:
            top_txt = font_title.render("Bro had a vision...", True, (255, 235, 180))
        else:
            top_txt = font_title.render(
                f"Tumaini Big JJ  ({photo_idx + 1}/{len(photos)})", True, (255, 235, 180)
            )
        screen.blit(top_txt, (WIN_W // 2 - top_txt.get_width() // 2, 22))

        bot_txt = font_sub.render(
            "ALL THE BEST IN GRADE 9 KJSEA EXAMS!  [SPACE = NEXT | ESC = EXIT]",
            True,
            (56, 189, 248),
        )
        screen.blit(bot_txt, (WIN_W // 2 - bot_txt.get_width() // 2, WIN_H - 42))

        pygame.display.flip()
        clock.tick(FPS)

        if frame_count > 330:
            photo_idx = (photo_idx + 1) % len(photos)
            particles = load_particles(photos[photo_idx])
            frame_count = 0
            zoom = 1.0

    pygame.quit()

if __name__ == "__main__":
    main()
