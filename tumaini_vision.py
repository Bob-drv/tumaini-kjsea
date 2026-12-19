import os
import random
import pygame
from PIL import Image

# --- CONFIGURATION ---
PHOTO_BASES = ["sis1", "sis2", "sis3", "sis4"]
WIN_W, WIN_H = 1000, 720
STEP = 4
FPS = 60

MESSAGE_LINES = [
    "My dearest Tumaini Big JJ,",
    "",
    "All the very best in your Grade 9 exams!",
    "I've watched how much work and heart you've put into getting",
    "to this moment, and I have zero doubt you're going to shine.",
    "",
    "Stay calm, take a deep breath before every paper, read every",
    "question carefully, and trust what you know.",
    "",
    "You're more than ready for this — go smash those KJSEA exams",
    "and claim that Exceeding Expectations (EE)!",
    "",
    "I'm rooting for you all the way to Senior School and beyond.",
    "You've got this, Sis!  <3",
]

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
        self.vx = random.uniform(-0.6, 0.6)
        self.vy = random.uniform(-0.6, 0.6)
        self.speed = random.uniform(0.055, 0.11)
        self.radius = random.choice([2, 3])

    def update(self, drift=False):
        if drift:
            self.x = (self.x + self.vx) % WIN_W
            self.y = (self.y + self.vy) % WIN_H
        else:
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

def draw_animated_text(screen, font_header, font_body, char_limit, frame_count):
    # Dark translucent card backing so text is crystal clear
    card = pygame.Surface((860, 520), pygame.SRCALPHA)
    card.fill((8, 12, 24, 210))
    pygame.draw.rect(card, (234, 179, 8, 140), card.get_rect(), width=2, border_radius=16)
    screen.blit(card, (70, 95))

    chars_left = char_limit
    y_pos = 125

    for idx, line in enumerate(MESSAGE_LINES):
        is_header = idx == 0
        font = font_header if is_header else font_body
        color = (255, 223, 128) if is_header else (235, 245, 255)

        if chars_left <= 0:
            break

        visible = line[:chars_left]
        chars_left -= len(line)

        # Add blinking cursor at the active typing tip
        if chars_left <= 0 and (frame_count // 18) % 2 == 0:
            visible += "|"

        if visible:
            surf = font.render(visible, True, color)
            screen.blit(surf, (WIN_W // 2 - surf.get_width() // 2, y_pos))

        y_pos += 44 if is_header else 31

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
    font_header = pygame.font.SysFont("georgia", 28, bold=True)
    font_body = pygame.font.SysFont("segoeui", 21)
    font_sub = pygame.font.SysFont("consolas", 18, bold=True)

    photo_idx = 0
    particles = load_particles(photos[photo_idx])
    frame_count = 0
    zoom = 1.0
    text_mode = False
    cx, cy = WIN_W / 2, WIN_H / 2 - 25

    def advance_stage():
        nonlocal photo_idx, particles, frame_count, zoom, text_mode
        if not text_mode and photo_idx + 1 < len(photos):
            photo_idx += 1
            particles = load_particles(photos[photo_idx])
            frame_count = 0
            zoom = 1.0
        elif not text_mode:
            # Transition from final photo into the animated message
            text_mode = True
            frame_count = 0
            particles = particles[:450]  # Keep gentle floating starfield particles
        else:
            # Restart from photo 1 if SPACE is pressed again
            text_mode = False
            photo_idx = 0
            particles = load_particles(photos[0])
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
                    advance_stage()

        screen.fill((5, 5, 10))
        frame_count += 1

        if not text_mode:
            if frame_count > 150:
                zoom = min(1.32, zoom + 0.0018)

            for p in particles:
                p.update(drift=False)
                dx = int(cx + (p.x - cx) * zoom)
                dy = int(cy + (p.y - cy) * zoom)
                if 0 <= dx < WIN_W and 0 <= dy < WIN_H:
                    rad = max(2, int(p.radius * zoom))
                    pygame.draw.circle(screen, p.color, (dx, dy), rad)

            if frame_count < 90:
                top_txt = font_title.render("Bro had a vision...", True, (255, 235, 180))
            else:
                top_txt = font_title.render(
                    f"Tumaini Big JJ  ({photo_idx + 1}/{len(photos)})", True, (255, 235, 180)
                )
            screen.blit(top_txt, (WIN_W // 2 - top_txt.get_width() // 2, 22))

            if frame_count > 310:
                advance_stage()
        else:
            # Gentle drifting ambient particles behind the animated message
            for p in particles:
                p.update(drift=True)
                pygame.draw.circle(screen, p.color, (int(p.x), int(p.y)), p.radius)

            # Typewriter speed: ~1 character every 2 frames
            char_limit = frame_count // 2
            draw_animated_text(screen, font_header, font_body, char_limit, frame_count)

        bot_txt = font_sub.render(
            "GRADE 9 KJSEA MISSION  |  [SPACE = NEXT / REPLAY | ESC = EXIT]",
            True,
            (56, 189, 248),
        )
        screen.blit(bot_txt, (WIN_W // 2 - bot_txt.get_width() // 2, WIN_H - 38))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
