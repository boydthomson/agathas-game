import pygame
import random
import json
import os
import math
from datetime import datetime

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 1024
TILE_SIZE = 48  # Increased for better detail
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (34, 139, 34)
DARK_GREEN = (0, 100, 0)
BROWN = (139, 69, 19)
LIGHT_BROWN = (210, 180, 140)
BLUE = (135, 206, 250)
GRAY = (128, 128, 128)
GOLD = (255, 215, 0)
RED = (220, 20, 60)
YELLOW = (255, 255, 0)
PURPLE = (138, 43, 226)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Treasure Hunter - Agatha's Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.large_font = pygame.font.Font(None, 36)

        self.player = None
        self.money = 0
        self.location = "house"
        self.inventory = []
        self.house_items = []
        self.camera_view = "third_person"
        self.current_day = 1
        self.current_month = 1  # 1-12
        self.current_date = 1   # Day of month
        self.year = 1
        self.forest_items = []
        self.town_items = []

        # Days in each month
        self.days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        self.month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

        # Player position (pixel-based for smooth movement)
        self.player_x = SCREEN_WIDTH // 2
        self.player_y = SCREEN_HEIGHT // 2
        self.player_speed = 5
        self.player_direction = "down"  # up, down, left, right

        # Character options
        self.characters = ["Knight", "Wizard", "Archer", "Explorer"]

        # Possible precious items with their values
        self.precious_items = [
            ("Diamond", 100, BLUE),
            ("Ruby", 80, RED),
            ("Emerald", 75, GREEN),
            ("Gold Coin", 50, GOLD),
            ("Silver Coin", 30, LIGHT_GRAY),
            ("Pearl", 60, WHITE),
            ("Sapphire", 70, BLUE),
            ("Ancient Artifact", 120, PURPLE),
            ("Rare Flower", 40, (255, 105, 180)),
            ("Crystal", 55, (173, 216, 230))
        ]

        # House furniture items
        self.furniture_store_items = {
            "Bed": 150,
            "Table": 100,
            "Chair": 50,
            "Lamp": 40,
            "Bookshelf": 120,
            "Rug": 80,
            "Painting": 90,
            "Couch": 200
        }

        # Garden shop items
        self.garden_shop_items = {
            "Hoe": 50,
            "Watering Can": 40,
            "Shovel": 60,
            "Tomato Seeds": 20,
            "Carrot Seeds": 15,
            "Potato Seeds": 18,
            "Corn Seeds": 25,
            "Strawberry Plant": 35,
            "Rose Plant": 40,
            "Sunflower Seeds": 22
        }

        # Garden state
        self.garden_plots = []  # List of planted items with positions
        self.owned_tools = []  # Tools the player owns

        self.running = True
        self.game_state = "start_menu"
        self.message = ""
        self.message_timer = 0
        self.last_bonus_day = 0  # Track when last bonus was given

        # Pet system
        self.pet = None  # "cat", "dog", or "gecko"
        self.pet_can_buy = False
        self.pet_away = False
        self.pet_return_day = 0
        self.pet_gifts = []

        # Holiday music
        self.holiday_music_playing = False
        self.save_file = "agatha_game_save.json"

    def save_game(self):
        """Save game progress to file"""
        save_data = {
            "player": self.player,
            "money": self.money,
            "current_day": self.current_day,
            "current_month": self.current_month,
            "current_date": self.current_date,
            "year": self.year,
            "inventory": self.inventory,
            "house_items": self.house_items,
            "pet": self.pet,
            "pet_away": self.pet_away,
            "pet_return_day": self.pet_return_day,
            "last_bonus_day": self.last_bonus_day
        }
        with open(self.save_file, 'w') as f:
            json.dump(save_data, f, indent=2)
        self.show_message("Game saved successfully!")

    def load_game(self):
        """Load game progress from file"""
        if os.path.exists(self.save_file):
            with open(self.save_file, 'r') as f:
                save_data = json.load(f)

            self.player = save_data.get("player")
            self.money = save_data.get("money", 0)
            self.current_day = save_data.get("current_day", 1)
            self.current_month = save_data.get("current_month", 1)
            self.current_date = save_data.get("current_date", 1)
            self.year = save_data.get("year", 1)
            self.inventory = save_data.get("inventory", [])
            self.house_items = save_data.get("house_items", [])
            self.pet = save_data.get("pet")
            self.pet_away = save_data.get("pet_away", False)
            self.pet_return_day = save_data.get("pet_return_day", 0)
            self.last_bonus_day = save_data.get("last_bonus_day", 0)
            return True
        return False

    def play_holiday_music(self, holiday):
        """Generate and play simple holiday music"""
        # Create simple beep tones for holidays
        sample_rate = 22050
        duration = 0.3  # seconds per note

        # Define melodies for each holiday (frequencies in Hz)
        melodies = {
            "christmas": [523, 587, 659, 698, 784, 698, 659, 587],  # C D E F G F E D
            "halloween": [330, 311, 294, 277, 262],  # Spooky descending
            "valentines": [523, 659, 784, 659, 523],  # Sweet melody
            "easter": [523, 587, 659, 784, 880],  # Happy ascending
            "april_fools": [440, 330, 440, 330, 440],  # Silly alternating
            "agatha_birthday": [523, 523, 587, 523, 698, 659]  # Happy Birthday
        }

        if holiday not in melodies:
            return

        # Generate simple tones (won't actually play without audio files, but structure is here)
        self.holiday_music_playing = True

    def get_holiday(self):
        """Check if today is a holiday"""
        if self.current_month == 12 and self.current_date == 25:
            return "christmas"
        elif self.current_month == 12 and self.current_date == 31:
            return "new_years_eve"
        elif self.current_month == 12 and self.current_date == 6:
            return "agatha_birthday"
        elif self.current_month == 10 and self.current_date == 31:
            return "halloween"
        elif self.current_month == 2 and self.current_date == 14:
            return "valentines"
        elif self.current_month == 4 and self.current_date == 1:
            return "april_fools"
        elif self.current_month == 4 and 15 <= self.current_date <= 22:  # Easter range
            return "easter"
        return None

    def advance_date(self):
        """Advance the calendar by one day"""
        self.current_day += 1
        self.current_date += 1

        # Check if we need to advance month
        if self.current_date > self.days_in_month[self.current_month - 1]:
            self.current_date = 1
            self.current_month += 1

            # Check if we need to advance year
            if self.current_month > 12:
                self.current_month = 1
                self.year += 1

    def draw_holiday_decorations(self, holiday, location):
        """Draw amazing holiday-specific decorations for each location"""
        import math

        if holiday == "christmas":
            if location == "house":
                # Christmas tree in corner
                for i in range(5):
                    tree_y = 450 - i * 20
                    tree_width = 60 - i * 10
                    pygame.draw.polygon(self.screen, DARK_GREEN,
                                      [(100, tree_y), (100 - tree_width//2, tree_y + 20), (100 + tree_width//2, tree_y + 20)])
                # Ornaments on tree
                for i in range(8):
                    ox = 100 + random.randint(-20, 20)
                    oy = 400 + random.randint(0, 50)
                    random.seed(i + 1000)
                    ornament_color = random.choice([(255, 0, 0), (255, 215, 0), (0, 0, 255), (255, 255, 255)])
                    pygame.draw.circle(self.screen, ornament_color, (ox, oy), 5)
                random.seed()
                # Star on top
                pygame.draw.circle(self.screen, GOLD, (100, 370), 8)
                # Presents under tree
                pygame.draw.rect(self.screen, RED, (75, 475, 20, 20))
                pygame.draw.rect(self.screen, GOLD, (75, 483, 20, 3))
                pygame.draw.rect(self.screen, GREEN, (105, 480, 25, 15))
                pygame.draw.rect(self.screen, (255, 255, 255), (105, 485, 25, 2))
                # Stockings on wall
                for sx in [200, 250, 300]:
                    pygame.draw.rect(self.screen, RED, (sx, 100, 20, 30))
                    pygame.draw.rect(self.screen, WHITE, (sx, 100, 20, 5))
                    pygame.draw.rect(self.screen, RED, (sx + 20, 120, 15, 10))

            elif location == "forest":
                # Snow on trees and ground
                for i in range(15):
                    random.seed(i + 500)
                    x = random.randint(50, SCREEN_WIDTH - 50)
                    y = random.randint(100, SCREEN_HEIGHT - 100)
                    # Snowy tree
                    pygame.draw.circle(self.screen, WHITE, (x, y - 30), 25)
                random.seed()
                # Falling snowflakes
                for i in range(30):
                    sx = (i * 41 + self.current_day) % SCREEN_WIDTH
                    sy = (i * 67 + self.current_day * 3) % SCREEN_HEIGHT
                    pygame.draw.circle(self.screen, WHITE, (sx, sy), 3)
                # Candy canes stuck in snow
                for cx in [150, 400, 650]:
                    pygame.draw.arc(self.screen, RED, (cx, 500, 30, 40), 0, 3.14, 5)
                    pygame.draw.arc(self.screen, WHITE, (cx + 3, 503, 24, 34), 0, 3.14, 3)

            elif location == "town":
                # Christmas lights on buildings
                for bx in [100, 300, 500]:
                    for lx in range(bx, bx + 80, 15):
                        light_color = [(255, 0, 0), (0, 255, 0), (255, 255, 0), (0, 0, 255)][(lx // 15) % 4]
                        pygame.draw.circle(self.screen, light_color, (lx, 140), 4)
                        pygame.draw.line(self.screen, BLACK, (lx, 144), (lx, 150), 1)
                # Wreaths on doors
                for bx in [100, 300, 500]:
                    pygame.draw.circle(self.screen, DARK_GREEN, (bx + 40, 200), 15, 3)
                    pygame.draw.circle(self.screen, RED, (bx + 40, 190), 4)

            # Everywhere: garland at top
            for gx in range(0, SCREEN_WIDTH, 30):
                pygame.draw.circle(self.screen, DARK_GREEN, (gx, 50), 8)
                pygame.draw.circle(self.screen, RED, (gx + 15, 55), 4)

        elif holiday == "halloween":
            if location == "house":
                # Jack-o-lanterns on floor
                for jx in [120, 250, 600]:
                    # Pumpkin
                    pygame.draw.ellipse(self.screen, (255, 140, 0), (jx, 470, 50, 45))
                    # Scary face
                    pygame.draw.polygon(self.screen, BLACK, [(jx+15, 485), (jx+20, 480), (jx+25, 485)])
                    pygame.draw.polygon(self.screen, BLACK, [(jx+30, 485), (jx+35, 480), (jx+40, 485)])
                    pygame.draw.arc(self.screen, BLACK, (jx+15, 495, 30, 15), 3.14, 0, 3)
                    # Glowing eyes
                    pygame.draw.circle(self.screen, (255, 200, 0), (jx+20, 485), 2)
                    pygame.draw.circle(self.screen, (255, 200, 0), (jx+35, 485), 2)
                    # Stem
                    pygame.draw.rect(self.screen, (100, 70, 20), (jx+23, 465, 8, 10))
                # Spooky candles
                for cx in [350, 450]:
                    pygame.draw.rect(self.screen, (50, 30, 10), (cx, 200, 15, 40))
                    pygame.draw.ellipse(self.screen, (255, 150, 0), (cx, 195, 15, 10))
                    pygame.draw.polygon(self.screen, (255, 200, 0), [(cx+7, 195), (cx+5, 185), (cx+9, 185)])

            elif location == "forest":
                # Spooky fog
                for fy in [500, 520, 540]:
                    pygame.draw.ellipse(self.screen, (200, 200, 220, 128), (0, fy, SCREEN_WIDTH, 40))
                # Bats flying
                for i in range(8):
                    bx = (i * 100 + self.current_day * 5) % SCREEN_WIDTH
                    by = 100 + i * 30
                    # Bat wings
                    pygame.draw.polygon(self.screen, BLACK, [(bx, by), (bx-10, by-5), (bx-8, by+2)])
                    pygame.draw.polygon(self.screen, BLACK, [(bx, by), (bx+10, by-5), (bx+8, by+2)])
                    # Bat body
                    pygame.draw.circle(self.screen, BLACK, (bx, by), 3)
                # Gravestones
                for gx in [200, 500]:
                    pygame.draw.rect(self.screen, GRAY, (gx, 480, 40, 60))
                    pygame.draw.rect(self.screen, DARK_GRAY, (gx, 480, 40, 20))
                    pygame.draw.line(self.screen, BLACK, (gx+20, 490), (gx+20, 510), 2)

            elif location == "town":
                # Spider webs on buildings
                for bx in [100, 300, 500]:
                    # Web structure
                    for i in range(4):
                        pygame.draw.line(self.screen, LIGHT_GRAY, (bx, 150), (bx+80, 150+i*20), 1)
                        pygame.draw.line(self.screen, LIGHT_GRAY, (bx+40, 150), (bx+40+i*15, 150+i*20), 1)
                    # Spider
                    pygame.draw.circle(self.screen, BLACK, (bx+40, 165), 4)
                    pygame.draw.circle(self.screen, BLACK, (bx+40, 170), 3)
                # Ghosts floating
                for i in range(4):
                    gx = (i * 150) + 100
                    gy = 250 + int(math.sin((self.current_day + i) * 0.5) * 10)
                    pygame.draw.ellipse(self.screen, (255, 255, 255, 200), (gx, gy, 30, 40))
                    pygame.draw.ellipse(self.screen, (255, 255, 255, 200), (gx-5, gy+30, 15, 20))
                    pygame.draw.ellipse(self.screen, (255, 255, 255, 200), (gx+20, gy+30, 15, 20))
                    pygame.draw.circle(self.screen, BLACK, (gx+8, gy+12), 3)
                    pygame.draw.circle(self.screen, BLACK, (gx+20, gy+12), 3)

        elif holiday == "valentines":
            # Hearts everywhere with variety
            for i in range(20):
                hx = (i * 89) % (SCREEN_WIDTH - 40) + 20
                hy = ((i * 67) % (SCREEN_HEIGHT - 120)) + 80
                size = 6 + (i % 4)
                color = [(255, 100, 150), (255, 50, 100), (255, 150, 200), (220, 20, 60)][i % 4]
                # Heart shape
                pygame.draw.circle(self.screen, color, (hx - size, hy - size//2), size)
                pygame.draw.circle(self.screen, color, (hx + size, hy - size//2), size)
                pygame.draw.polygon(self.screen, color, [(hx - size*2, hy - size//2), (hx, hy + size*2), (hx + size*2, hy - size//2)])
                # Shine effect
                pygame.draw.circle(self.screen, WHITE, (hx - size//2, hy - size), 2)

            if location == "house":
                # Rose petals on floor
                for i in range(15):
                    rx = random.randint(100, SCREEN_WIDTH - 100)
                    ry = random.randint(400, SCREEN_HEIGHT - 100)
                    random.seed(i + 2000)
                    pygame.draw.ellipse(self.screen, (255, 100, 150), (rx, ry, 8, 12))
                random.seed()

        elif holiday == "easter":
            # Better Easter eggs with patterns
            for i in range(15):
                ex = (i * 103) % (SCREEN_WIDTH - 60) + 30
                ey = ((i * 71) % (SCREEN_HEIGHT - 140)) + 100
                egg_color = [(255, 182, 193), (173, 216, 230), (255, 255, 150), (200, 150, 255), (150, 255, 150)][i % 5]
                # Egg body
                pygame.draw.ellipse(self.screen, egg_color, (ex, ey, 25, 35))
                # Decorative patterns
                if i % 3 == 0:
                    # Stripes
                    for s in range(3):
                        pygame.draw.ellipse(self.screen, WHITE, (ex, ey + 8 + s*10, 25, 4))
                elif i % 3 == 1:
                    # Dots
                    for d in range(6):
                        dx = ex + 5 + (d % 3) * 7
                        dy = ey + 8 + (d // 3) * 12
                        pygame.draw.circle(self.screen, WHITE, (dx, dy), 2)
                else:
                    # Zigzag
                    points = [(ex+5, ey+10), (ex+12, ey+15), (ex+5, ey+20), (ex+12, ey+25)]
                    pygame.draw.lines(self.screen, WHITE, False, points, 2)

            if location == "forest":
                # Bunnies hopping
                for i in range(3):
                    bx = 150 + i * 250
                    by = 450
                    # Bunny body
                    pygame.draw.ellipse(self.screen, WHITE, (bx, by, 30, 40))
                    # Head
                    pygame.draw.circle(self.screen, WHITE, (bx+15, by-10), 15)
                    # Ears
                    pygame.draw.ellipse(self.screen, WHITE, (bx+5, by-30, 8, 25))
                    pygame.draw.ellipse(self.screen, WHITE, (bx+20, by-30, 8, 25))
                    pygame.draw.ellipse(self.screen, (255, 182, 193), (bx+7, by-28, 4, 20))
                    pygame.draw.ellipse(self.screen, (255, 182, 193), (bx+22, by-28, 4, 20))
                    # Face
                    pygame.draw.circle(self.screen, BLACK, (bx+10, by-12), 2)
                    pygame.draw.circle(self.screen, BLACK, (bx+20, by-12), 2)
                    pygame.draw.circle(self.screen, (255, 182, 193), (bx+15, by-5), 3)

        elif holiday == "april_fools":
            # Crazy mixed up decorations
            symbols = ["?", "!", "😜", "LOL", "HA!", "WOW"]
            for i in range(20):
                fx = (i * 127) % (SCREEN_WIDTH - 60) + 30
                fy = ((i * 83) % (SCREEN_HEIGHT - 120)) + 80
                symbol = symbols[i % len(symbols)]
                rotation = (i * 37) % 360
                colors = [(255, 200, 0), (255, 0, 255), (0, 255, 255), (255, 100, 100)]
                text = self.large_font.render(symbol, True, colors[i % len(colors)])
                self.screen.blit(text, (fx, fy))

        elif holiday == "agatha_birthday":
            # Spectacular birthday decorations
            # Colorful balloons with strings
            for i in range(12):
                bx = (i * 67) % (SCREEN_WIDTH - 70) + 35
                by = ((i * 43) % 120) + 80
                balloon_color = [(255, 100, 100), (100, 100, 255), (100, 255, 100), (255, 255, 100), (255, 150, 255), (150, 255, 255)][i % 6]
                # Balloon
                pygame.draw.ellipse(self.screen, balloon_color, (bx, by, 30, 40))
                # Highlight
                pygame.draw.circle(self.screen, WHITE, (bx+8, by+10), 5)
                # String
                pygame.draw.line(self.screen, BLACK, (bx+15, by+40), (bx+15, by+80), 2)
                # Knot
                pygame.draw.circle(self.screen, balloon_color, (bx+15, by+80), 3)

            # Birthday banner
            banner_text = self.large_font.render("HAPPY BIRTHDAY AGATHA!", True, (255, 50, 150))
            banner_bg = banner_text.get_rect(center=(SCREEN_WIDTH // 2, 55))
            banner_bg.inflate_ip(30, 15)
            pygame.draw.rect(self.screen, (255, 255, 255), banner_bg)
            pygame.draw.rect(self.screen, (255, 50, 150), banner_bg, 4)
            # Confetti pattern on banner
            for c in range(15):
                cx = banner_bg.left + 10 + c * 20
                cy = banner_bg.top + 5
                confetti_color = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0)][c % 4]
                pygame.draw.circle(self.screen, confetti_color, (cx, cy), 3)
            self.screen.blit(banner_text, banner_text.get_rect(center=(SCREEN_WIDTH // 2, 55)))

            # Confetti falling
            for i in range(40):
                cx = (i * 73 + self.current_day * 7) % SCREEN_WIDTH
                cy = (i * 97 + self.current_day * 5) % SCREEN_HEIGHT
                confetti_color = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255)][i % 5]
                pygame.draw.rect(self.screen, confetti_color, (cx, cy, 4, 8))

            if location == "house":
                # Birthday cake
                pygame.draw.rect(self.screen, (255, 200, 150), (350, 450, 100, 60))
                pygame.draw.rect(self.screen, (255, 150, 200), (350, 430, 100, 20))
                pygame.draw.rect(self.screen, (255, 100, 150), (350, 410, 100, 20))
                # Frosting swirls
                for sx in [360, 400, 440]:
                    pygame.draw.circle(self.screen, (255, 255, 255), (sx, 435), 8)
                # Candles
                for cx in [370, 400, 430]:
                    pygame.draw.rect(self.screen, (200, 200, 255), (cx, 395, 6, 20))
                    # Flame
                    pygame.draw.ellipse(self.screen, (255, 200, 0), (cx-2, 388, 10, 12))
                    pygame.draw.ellipse(self.screen, (255, 255, 100), (cx, 390, 6, 8))

        elif holiday == "new_years_eve":
            # New Year's Eve celebration - fireworks, countdown, party
            # Animated fireworks
            for i in range(10):
                fx = (i * 119 + self.current_day * 13) % SCREEN_WIDTH
                fy = (i * 73 + self.current_day * 7) % (SCREEN_HEIGHT // 2) + 100
                firework_color = [(255, 50, 50), (255, 215, 0), (50, 255, 50), (50, 50, 255), (255, 50, 255)][i % 5]
                # Burst pattern
                for angle in range(0, 360, 30):
                    burst_len = 15 + (self.current_day % 10) * 2
                    end_x = fx + int(burst_len * math.cos(math.radians(angle)))
                    end_y = fy + int(burst_len * math.sin(math.radians(angle)))
                    pygame.draw.line(self.screen, firework_color, (fx, fy), (end_x, end_y), 2)
                    pygame.draw.circle(self.screen, (255, 255, 255), (end_x, end_y), 2)

            # Confetti falling
            for c in range(50):
                cx = (c * 37 + self.current_day * 5) % SCREEN_WIDTH
                cy = (c * 53 + self.current_day * 8) % SCREEN_HEIGHT
                confetti_colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]
                pygame.draw.rect(self.screen, confetti_colors[c % 6], (cx, cy, 4, 8))

            # "2024" or year display
            year_text = self.large_font.render(f"20{24 + self.year}", True, GOLD)
            year_bg = year_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
            year_bg.inflate_ip(50, 30)
            for i in range(5):
                glow_rect = year_bg.copy()
                glow_rect.inflate_ip(i * 4, i * 4)
                pygame.draw.rect(self.screen, (255, 215, 0, 50), glow_rect, 2)
            pygame.draw.rect(self.screen, BLACK, year_bg)
            pygame.draw.rect(self.screen, GOLD, year_bg, 4)
            self.screen.blit(year_text, year_text.get_rect(center=(SCREEN_WIDTH // 2, 100)))

            if location == "house":
                # Champagne glasses
                for gx in [350, 400]:
                    pygame.draw.line(self.screen, (200, 200, 200), (gx, 450), (gx, 480), 3)
                    pygame.draw.circle(self.screen, (200, 200, 200), (gx, 480), 8)
                    pygame.draw.polygon(self.screen, (220, 220, 255), [(gx - 15, 450), (gx + 15, 450), (gx + 10, 420), (gx - 10, 420)])
                    pygame.draw.polygon(self.screen, (255, 255, 150), [(gx - 13, 445), (gx + 13, 445), (gx + 9, 425), (gx - 9, 425)])
                    for by in [435, 440, 443]:
                        pygame.draw.circle(self.screen, WHITE, (gx, by), 1)

    def draw_character_sprite(self, x, y, color, size=48):
        """Draw detailed Stardew Valley-style character sprite"""
        # Skin tones
        skin_tone = (255, 220, 177)
        skin_shadow = (230, 190, 150)

        # Hair color based on character color
        hair_color = tuple(max(0, min(255, c - 20)) for c in color)
        hair_highlight = tuple(min(255, c + 30) for c in hair_color)

        # Head - oval shape with shading
        pygame.draw.ellipse(self.screen, skin_shadow, (x - size//4, y - size - size//6, size//2, size//2 + 4))
        pygame.draw.ellipse(self.screen, skin_tone, (x - size//4 + 2, y - size - size//6, size//2 - 4, size//2))

        # Hair - styled
        # Top of hair
        pygame.draw.ellipse(self.screen, hair_color, (x - size//3, y - size - size//4, size*2//3, size//3))
        pygame.draw.ellipse(self.screen, hair_highlight, (x - size//3 + 3, y - size - size//4 + 2, size//4, size//6))
        # Side hair
        pygame.draw.rect(self.screen, hair_color, (x - size//3, y - size, size//6, size//3))
        pygame.draw.rect(self.screen, hair_color, (x + size//6, y - size, size//6, size//3))

        # Eyes - detailed
        eye_white = WHITE
        eye_color = (100, 150, 200)
        pygame.draw.ellipse(self.screen, eye_white, (x - size//6, y - size - 2, size//8, size//10))
        pygame.draw.ellipse(self.screen, eye_white, (x + size//16, y - size - 2, size//8, size//10))
        pygame.draw.circle(self.screen, eye_color, (x - size//7, y - size), 2)
        pygame.draw.circle(self.screen, eye_color, (x + size//8, y - size), 2)
        pygame.draw.circle(self.screen, BLACK, (x - size//7, y - size), 1)
        pygame.draw.circle(self.screen, BLACK, (x + size//8, y - size), 1)

        # Eyebrows
        pygame.draw.line(self.screen, hair_color, (x - size//5, y - size - 6), (x - size//10, y - size - 4), 2)
        pygame.draw.line(self.screen, hair_color, (x + size//10, y - size - 4), (x + size//5, y - size - 6), 2)

        # Nose
        pygame.draw.circle(self.screen, skin_shadow, (x, y - size + 6), 2)

        # Mouth - smiling
        pygame.draw.arc(self.screen, (200, 100, 100), (x - size//8, y - size + 8, size//4, size//8), 3.14, 0, 2)

        # Neck
        pygame.draw.rect(self.screen, skin_shadow, (x - size//8, y - size//2 - 4, size//4, size//6))

        # Body - tunic/shirt with detail
        darker_color = tuple(max(0, c - 40) for c in color)
        accent_color = tuple(min(255, c + 20) for c in color)

        # Main torso
        pygame.draw.rect(self.screen, color, (x - size//3, y - size//2, size*2//3, size + size//4))
        # Shading on right side
        pygame.draw.rect(self.screen, darker_color, (x + size//6, y - size//2, size//6, size + size//4))
        # Collar
        pygame.draw.polygon(self.screen, darker_color, [
            (x - size//8, y - size//2),
            (x, y - size//2 + size//8),
            (x + size//8, y - size//2)
        ])
        # Decorative trim
        pygame.draw.rect(self.screen, accent_color, (x - size//3, y - size//2, size*2//3, 3))
        pygame.draw.rect(self.screen, accent_color, (x - size//3, y + size//4, size*2//3, 3))

        # Belt with buckle
        pygame.draw.rect(self.screen, (101, 67, 33), (x - size//3, y + size//6, size*2//3, size//8))
        pygame.draw.rect(self.screen, GOLD, (x - size//12, y + size//6 + 1, size//6, size//10))
        pygame.draw.rect(self.screen, (101, 67, 33), (x - size//16, y + size//6 + 2, size//8, size//12))

        # Arms - more detailed with sleeves
        # Left arm
        pygame.draw.polygon(self.screen, color, [
            (x - size//3, y - size//3),
            (x - size//2 - size//8, y + size//6),
            (x - size//2 - size//8 + size//8, y + size//6),
            (x - size//3 + size//8, y - size//3)
        ])
        pygame.draw.polygon(self.screen, darker_color, [
            (x - size//3 + size//16, y - size//3),
            (x - size//2 - size//8 + size//16, y + size//6),
            (x - size//2 - size//8 + size//8, y + size//6)
        ])
        # Left hand
        pygame.draw.ellipse(self.screen, skin_tone, (x - size//2 - size//6, y + size//8, size//6, size//6))
        pygame.draw.circle(self.screen, skin_shadow, (x - size//2 - size//8, y + size//6), 2)

        # Right arm
        pygame.draw.polygon(self.screen, color, [
            (x + size//3, y - size//3),
            (x + size//2 + size//8, y + size//6),
            (x + size//2 + size//8 - size//8, y + size//6),
            (x + size//3 - size//8, y - size//3)
        ])
        pygame.draw.polygon(self.screen, darker_color, [
            (x + size//3 - size//16, y - size//3),
            (x + size//2 + size//8 - size//16, y + size//6),
            (x + size//2 + size//8 - size//8, y + size//6)
        ])
        # Right hand
        pygame.draw.ellipse(self.screen, skin_tone, (x + size//2, y + size//8, size//6, size//6))
        pygame.draw.circle(self.screen, skin_shadow, (x + size//2 + size//8, y + size//6), 2)

        # Legs - pants with detail
        leg_color = (50, 60, 90)
        leg_shadow = (30, 40, 60)

        # Left leg
        pygame.draw.rect(self.screen, leg_color, (x - size//4, y + size//2 + size//4, size//4 - 2, size//2))
        pygame.draw.rect(self.screen, leg_shadow, (x - size//4 + size//8, y + size//2 + size//4, size//8, size//2))
        # Right leg
        pygame.draw.rect(self.screen, leg_color, (x + 2, y + size//2 + size//4, size//4 - 2, size//2))
        pygame.draw.rect(self.screen, leg_shadow, (x + size//8, y + size//2 + size//4, size//8, size//2))

        # Boots - detailed
        boot_color = (80, 50, 30)
        boot_highlight = (120, 80, 50)
        # Left boot
        pygame.draw.ellipse(self.screen, boot_color, (x - size//3, y + size + size//6, size//3, size//6))
        pygame.draw.rect(self.screen, boot_color, (x - size//4, y + size, size//4 - 2, size//4))
        pygame.draw.ellipse(self.screen, boot_highlight, (x - size//3 + 2, y + size + size//6 + 1, size//6, size//12))
        # Right boot
        pygame.draw.ellipse(self.screen, boot_color, (x, y + size + size//6, size//3, size//6))
        pygame.draw.rect(self.screen, boot_color, (x + 2, y + size, size//4 - 2, size//4))
        pygame.draw.ellipse(self.screen, boot_highlight, (x + 2, y + size + size//6 + 1, size//6, size//12))

    def draw_tree(self, x, y, size=1.0):
        """Draw detailed Stardew Valley-style tree"""
        # Scale for variety
        s = int(60 * size)

        # Trunk colors - realistic bark
        trunk_base = (90, 60, 30)
        trunk_mid = (110, 75, 40)
        trunk_highlight = (130, 90, 50)
        trunk_shadow = (60, 40, 20)

        # Draw trunk with organic shape
        trunk_width = s // 4
        trunk_height = s

        # Main trunk - slightly tapered
        trunk_points = [
            (x - trunk_width//2 - 2, y),
            (x - trunk_width//2, y - trunk_height//2),
            (x - trunk_width//3, y - trunk_height),
            (x + trunk_width//3, y - trunk_height),
            (x + trunk_width//2, y - trunk_height//2),
            (x + trunk_width//2 + 2, y)
        ]
        pygame.draw.polygon(self.screen, trunk_base, trunk_points)

        # Bark texture - vertical lines and knots
        for i in range(6):
            bark_y = y - s//8 - i * (s//8)
            # Vertical bark lines
            pygame.draw.line(self.screen, trunk_shadow,
                           (x - trunk_width//3, bark_y),
                           (x - trunk_width//4, bark_y + s//10), 2)
            pygame.draw.line(self.screen, trunk_shadow,
                           (x + trunk_width//4, bark_y + 2),
                           (x + trunk_width//3, bark_y + s//10 + 2), 2)

        # Highlight on trunk
        pygame.draw.line(self.screen, trunk_highlight,
                        (x - trunk_width//4, y - s//2),
                        (x - trunk_width//4, y), 3)

        # Knots in wood
        for knot_y in [y - s//3, y - s*2//3]:
            pygame.draw.ellipse(self.screen, trunk_shadow,
                              (x - 4, knot_y, 8, 6))
            pygame.draw.ellipse(self.screen, trunk_base,
                              (x - 3, knot_y + 1, 6, 4))

        # Foliage - rich, layered
        leaf_shadow = (20, 80, 20)
        leaf_dark = (30, 110, 30)
        leaf_mid = (45, 140, 45)
        leaf_bright = (60, 170, 60)
        leaf_highlight = (100, 200, 100)

        # Back/shadow layer - largest
        for offset_x, offset_y, radius in [
            (-s//2, -s - s//6, s//2 + 4),
            (s//2, -s - s//6, s//2 + 4),
            (0, -s - s//4, s//2 + 6)
        ]:
            pygame.draw.circle(self.screen, leaf_shadow, (x + offset_x, y + offset_y), radius)

        # Mid-dark layer
        for offset_x, offset_y, radius in [
            (-s//3, -s - s//4, s//2),
            (s//3, -s - s//4, s//2),
            (-s//6, -s - s//3, s//2 + 2),
            (s//6, -s - s//3, s//2 + 2)
        ]:
            pygame.draw.circle(self.screen, leaf_dark, (x + offset_x, y + offset_y), radius)

        # Mid layer
        for offset_x, offset_y, radius in [
            (0, -s - s//2, s//2 + 4),
            (-s//4, -s - s//3, s//2 - 2),
            (s//4, -s - s//3, s//2 - 2)
        ]:
            pygame.draw.circle(self.screen, leaf_mid, (x + offset_x, y + offset_y), radius)

        # Bright layer - smaller clusters
        for offset_x, offset_y, radius in [
            (-s//6, -s - s//2 + 4, s//3),
            (s//6, -s - s//2 + 4, s//3),
            (0, -s - s//2 - 2, s//3 + 2),
            (-s//5, -s - s//3 + 2, s//4),
            (s//5, -s - s//3 + 2, s//4)
        ]:
            pygame.draw.circle(self.screen, leaf_bright, (x + offset_x, y + offset_y), radius)

        # Highlight clusters - sun catching leaves
        for offset_x, offset_y, radius in [
            (-s//8, -s - s//2, s//6),
            (s//8, -s - s//2 + 2, s//6),
            (s//12, -s - s//2 - 4, s//5),
            (0, -s - s//3, s//8)
        ]:
            pygame.draw.circle(self.screen, leaf_highlight, (x + offset_x, y + offset_y), radius)

        # Individual leaf details on edges
        import math
        for angle in range(0, 360, 40):
            leaf_x = x + int((s//2 + 8) * math.cos(math.radians(angle)))
            leaf_y = y - s - s//3 + int((s//2 + 8) * math.sin(math.radians(angle)))
            # Small leaf shapes
            pygame.draw.ellipse(self.screen, leaf_bright, (leaf_x - 3, leaf_y - 2, 6, 4))

    def draw_house(self, x, y, size=60, wall_color=(210, 180, 140)):
        """Draw a detailed house with custom colors"""
        # Base walls
        pygame.draw.rect(self.screen, wall_color, (x, y, size, size))

        # Wall trim/outline
        trim_color = tuple(max(0, c - 30) for c in wall_color)
        pygame.draw.rect(self.screen, trim_color, (x, y, size, size), 2)

        # Roof with shingles
        roof_colors = [(140, 60, 60), (120, 50, 50), (100, 40, 40)]
        roof_base = (130, 55, 55)
        pygame.draw.polygon(self.screen, roof_base, [(x - 5, y), (x + size + 5, y), (x + size // 2, y - size // 2)])
        # Shingle lines
        for i in range(3):
            y_offset = y - size // 6 + i * size // 8
            pygame.draw.line(self.screen, (110, 45, 45),
                           (x + size // 2 - size // 3 + i * 10, y_offset),
                           (x + size // 2 + size // 3 - i * 10, y_offset), 2)

        # Chimney
        chimney_color = (100, 50, 50)
        pygame.draw.rect(self.screen, chimney_color, (x + size * 0.7, y - size // 3, size // 6, size // 3))
        pygame.draw.rect(self.screen, (80, 40, 40), (x + size * 0.7 - 2, y - size // 3 - 3, size // 6 + 4, 3))

        # Door with frame and details
        door_color = (101, 67, 33)
        door_frame = (80, 50, 20)
        door_x = x + size // 3
        door_y = y + size // 2
        door_w = size // 3
        door_h = size // 2
        pygame.draw.rect(self.screen, door_frame, (door_x - 2, door_y, door_w + 4, door_h))
        pygame.draw.rect(self.screen, door_color, (door_x, door_y, door_w, door_h))
        # Door panels
        pygame.draw.rect(self.screen, (90, 60, 30), (door_x + 3, door_y + 3, door_w - 6, door_h // 2 - 5), 1)
        pygame.draw.rect(self.screen, (90, 60, 30), (door_x + 3, door_y + door_h // 2 + 2, door_w - 6, door_h // 2 - 5), 1)
        # Doorknob
        pygame.draw.circle(self.screen, (200, 180, 60), (door_x + door_w - 8, door_y + door_h // 2), 3)

        # Windows with panes
        window_color = (150, 200, 230)
        window_frame = (60, 40, 20)
        # Left window
        wx1, wy1 = x + 10, y + 15
        pygame.draw.rect(self.screen, window_frame, (wx1 - 2, wy1 - 2, 19, 19))
        pygame.draw.rect(self.screen, window_color, (wx1, wy1, 15, 15))
        pygame.draw.line(self.screen, window_frame, (wx1 + 7, wy1), (wx1 + 7, wy1 + 15), 2)
        pygame.draw.line(self.screen, window_frame, (wx1, wy1 + 7), (wx1 + 15, wy1 + 7), 2)
        # Right window
        wx2 = x + size - 25
        pygame.draw.rect(self.screen, window_frame, (wx2 - 2, wy1 - 2, 19, 19))
        pygame.draw.rect(self.screen, window_color, (wx2, wy1, 15, 15))
        pygame.draw.line(self.screen, window_frame, (wx2 + 7, wy1), (wx2 + 7, wy1 + 15), 2)
        pygame.draw.line(self.screen, window_frame, (wx2, wy1 + 7), (wx2 + 15, wy1 + 7), 2)

    def draw_building(self, x, y, size=60, color=GRAY):
        """Draw a realistic building with details"""
        # Main wall with brick texture
        pygame.draw.rect(self.screen, color, (x, y, size, size * 1.2))

        # Brick pattern
        brick_dark = tuple(max(0, c - 20) for c in color)
        for row in range(int(size * 1.2 // 8)):
            for col in range(size // 12):
                brick_x = x + col * 12 + (6 if row % 2 else 0)
                brick_y = y + row * 8
                if brick_x < x + size and brick_y < y + size * 1.2:
                    pygame.draw.rect(self.screen, brick_dark, (brick_x, brick_y, 11, 7), 1)

        # Door with frame
        door_color = (101, 67, 33)
        door_frame = (80, 50, 20)
        pygame.draw.rect(self.screen, door_frame, (x + size // 3 - 2, y + size // 2, size // 3 + 4, size * 0.7 + 2))
        pygame.draw.rect(self.screen, door_color, (x + size // 3, y + size // 2, size // 3, size * 0.7))
        # Door panels
        panel_w = size // 8
        panel_h = size // 5
        pygame.draw.rect(self.screen, door_frame, (x + size // 3 + 3, y + size // 2 + 5, panel_w, panel_h), 2)
        pygame.draw.rect(self.screen, door_frame, (x + size // 3 + 3, y + size // 2 + panel_h + 10, panel_w, panel_h), 2)
        # Doorknob
        pygame.draw.circle(self.screen, GOLD, (x + size * 2 // 3 - 5, y + size), 3)

        # Windows with frames
        window_color = (135, 206, 250)
        frame_color = WHITE
        # Left window
        pygame.draw.rect(self.screen, frame_color, (x + 8, y + 13, 18, 18))
        pygame.draw.rect(self.screen, window_color, (x + 10, y + 15, 14, 14))
        pygame.draw.line(self.screen, frame_color, (x + 17, y + 15), (x + 17, y + 29), 2)
        pygame.draw.line(self.screen, frame_color, (x + 10, y + 22), (x + 24, y + 22), 2)
        # Window reflection
        pygame.draw.rect(self.screen, WHITE, (x + 12, y + 17, 4, 4))

        # Right window
        pygame.draw.rect(self.screen, frame_color, (x + size - 26, y + 13, 18, 18))
        pygame.draw.rect(self.screen, window_color, (x + size - 24, y + 15, 14, 14))
        pygame.draw.line(self.screen, frame_color, (x + size - 17, y + 15), (x + size - 17, y + 29), 2)
        pygame.draw.line(self.screen, frame_color, (x + size - 24, y + 22), (x + size - 10, y + 22), 2)
        # Window reflection
        pygame.draw.rect(self.screen, WHITE, (x + size - 22, y + 17, 4, 4))

        # Roof edge shadow
        pygame.draw.line(self.screen, (40, 40, 40), (x, y), (x + size, y), 2)

    def draw_gem(self, x, y, color):
        """Draw a realistic gem with facets and shading"""
        # Shadow color
        shadow_color = tuple(max(0, c // 2) for c in color)
        dark_color = tuple(max(0, c - 40) for c in color)

        # Main gem shape (hexagonal)
        main_points = [
            (x, y - 10),      # Top
            (x + 7, y - 4),   # Upper right
            (x + 7, y + 4),   # Lower right
            (x, y + 10),      # Bottom
            (x - 7, y + 4),   # Lower left
            (x - 7, y - 4)    # Upper left
        ]
        pygame.draw.polygon(self.screen, color, main_points)

        # Darker facets for depth
        left_facet = [(x, y - 10), (x - 7, y - 4), (x, y)]
        pygame.draw.polygon(self.screen, shadow_color, left_facet)

        bottom_facet = [(x - 7, y + 4), (x, y + 10), (x, y)]
        pygame.draw.polygon(self.screen, dark_color, bottom_facet)

        right_bottom_facet = [(x, y), (x + 7, y + 4), (x, y + 10)]
        pygame.draw.polygon(self.screen, dark_color, right_bottom_facet)

        # Top facets (lighter)
        top_facet = [(x, y - 10), (x + 7, y - 4), (x, y)]
        pygame.draw.polygon(self.screen, color, top_facet)

        # Bright highlights
        pygame.draw.circle(self.screen, WHITE, (x - 3, y - 4), 3)
        pygame.draw.circle(self.screen, WHITE, (x + 2, y - 2), 2)

        # Outline for definition
        pygame.draw.polygon(self.screen, dark_color, main_points, 1)

    def draw_pet(self, x, y, pet_type):
        """Draw pet sprites"""
        if pet_type == "cat":
            # Cat body
            pygame.draw.ellipse(self.screen, (255, 140, 0), (x, y + 15, 40, 25))
            # Cat head
            pygame.draw.circle(self.screen, (255, 140, 0), (x + 35, y + 10), 12)
            # Ears
            pygame.draw.polygon(self.screen, (255, 140, 0), [(x + 30, y + 5), (x + 33, y), (x + 36, y + 5)])
            pygame.draw.polygon(self.screen, (255, 140, 0), [(x + 40, y + 5), (x + 43, y), (x + 46, y + 5)])
            # Eyes
            pygame.draw.circle(self.screen, BLACK, (x + 33, y + 10), 2)
            pygame.draw.circle(self.screen, BLACK, (x + 40, y + 10), 2)
            # Tail
            pygame.draw.arc(self.screen, (255, 140, 0), (x - 10, y + 10, 20, 30), 0, 3.14, 4)

        elif pet_type == "dog":
            # Dog body
            pygame.draw.ellipse(self.screen, (139, 90, 43), (x, y + 15, 45, 25))
            # Dog head
            pygame.draw.ellipse(self.screen, (139, 90, 43), (x + 35, y + 5, 20, 18))
            # Ears
            pygame.draw.ellipse(self.screen, (120, 70, 30), (x + 33, y + 8, 8, 15))
            pygame.draw.ellipse(self.screen, (120, 70, 30), (x + 47, y + 8, 8, 15))
            # Eyes
            pygame.draw.circle(self.screen, BLACK, (x + 40, y + 12), 2)
            pygame.draw.circle(self.screen, BLACK, (x + 47, y + 12), 2)
            # Nose
            pygame.draw.circle(self.screen, BLACK, (x + 52, y + 15), 3)
            # Tail
            pygame.draw.line(self.screen, (139, 90, 43), (x, y + 20), (x - 8, y + 10), 4)

        elif pet_type == "gecko":
            # Gecko body
            pygame.draw.ellipse(self.screen, (255, 200, 50), (x + 10, y + 20, 35, 15))
            # Head
            pygame.draw.ellipse(self.screen, (255, 200, 50), (x + 40, y + 18, 15, 12))
            # Eyes
            pygame.draw.circle(self.screen, BLACK, (x + 45, y + 22), 2)
            pygame.draw.circle(self.screen, BLACK, (x + 50, y + 22), 2)
            # Legs
            pygame.draw.line(self.screen, (255, 200, 50), (x + 15, y + 28), (x + 12, y + 35), 2)
            pygame.draw.line(self.screen, (255, 200, 50), (x + 25, y + 28), (x + 22, y + 35), 2)
            pygame.draw.line(self.screen, (255, 200, 50), (x + 35, y + 28), (x + 38, y + 35), 2)
            pygame.draw.line(self.screen, (255, 200, 50), (x + 40, y + 28), (x + 43, y + 35), 2)
            # Tail
            pygame.draw.line(self.screen, (255, 200, 50), (x + 10, y + 25), (x, y + 30), 3)
            # Spots
            pygame.draw.circle(self.screen, (200, 150, 0), (x + 20, y + 23), 2)
            pygame.draw.circle(self.screen, (200, 150, 0), (x + 30, y + 25), 2)

    def spawn_daily_items(self):
        """Generate random items for forest and town"""
        self.forest_items = random.sample(self.precious_items, random.randint(3, 5))
        self.town_items = random.sample(self.precious_items, random.randint(3, 5))

        # Check if pet returns with gifts
        if self.pet and self.pet_away and self.current_day >= self.pet_return_day:
            self.pet_away = False
            # Generate 2-4 gifts
            num_gifts = random.randint(2, 4)
            self.pet_gifts = random.sample(self.precious_items, num_gifts)
            self.show_message(f"Your {self.pet} has returned with gifts!")

    def start_menu_screen(self):
        """Draw start menu with new game / load game options"""
        self.screen.fill((50, 50, 100))

        title = self.large_font.render("AGATHA'S TREASURE HUNTER GAME", True, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 100))

        # Check if save exists
        save_exists = os.path.exists(self.save_file)

        new_game_text = self.large_font.render("1. New Game", True, WHITE if not save_exists else LIGHT_GRAY)
        self.screen.blit(new_game_text, (SCREEN_WIDTH // 2 - new_game_text.get_width() // 2, 250))

        if save_exists:
            load_game_text = self.large_font.render("2. Load Game", True, WHITE)
            self.screen.blit(load_game_text, (SCREEN_WIDTH // 2 - load_game_text.get_width() // 2, 320))

        instruction = self.font.render("Press 1 for New Game" + (" or 2 to Load" if save_exists else ""), True, YELLOW)
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 450))

    def character_selection_screen(self):
        """Draw character selection screen"""
        self.screen.fill(BLUE)

        title = self.large_font.render("Choose Your Character", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

        colors = [(220, 220, 220), (138, 43, 226), (34, 139, 34), (184, 134, 11)]

        for i, (char, color) in enumerate(zip(self.characters, colors)):
            x = 150 + (i % 2) * 300
            y = 200 + (i // 2) * 200

            # Draw character preview
            self.draw_character_sprite(x, y, color, 40)

            # Draw character name
            text = self.font.render(f"{i + 1}. {char}", True, WHITE)
            self.screen.blit(text, (x - text.get_width() // 2, y + 60))

        instruction = self.font.render("Press 1-4 to select", True, WHITE)
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 520))

    def pet_selection_screen(self):
        """Draw pet selection screen"""
        self.screen.fill((100, 180, 100))

        title = self.large_font.render("Choose Your Pet ($5000)", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 50))

        pets = ["cat", "dog", "gecko"]
        pet_names = ["Cat", "Dog", "Leopard Gecko"]

        for i, (pet, name) in enumerate(zip(pets, pet_names)):
            x = 150 + i * 200
            y = 250

            # Draw pet preview
            self.draw_pet(x - 30, y - 50, pet)

            # Draw pet name
            text = self.font.render(f"{i + 1}. {name}", True, WHITE)
            self.screen.blit(text, (x - text.get_width() // 2, y + 30))

        instruction = self.font.render("Press 1-3 to select pet", True, WHITE)
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 450))

        description = self.font.render("Your pet will travel and bring you precious items!", True, WHITE)
        self.screen.blit(description, (SCREEN_WIDTH // 2 - description.get_width() // 2, 480))

    def draw_grass_background(self):
        """Draw a realistic grassy background with texture"""
        # Base grass colors
        grass_colors = [
            (50, 140, 50),
            (45, 130, 45),
            (55, 150, 55),
            (40, 120, 40)
        ]

        for y in range(0, SCREEN_HEIGHT, TILE_SIZE):
            for x in range(0, SCREEN_WIDTH, TILE_SIZE):
                # Use position to seed random for consistent pattern
                random.seed(x * 1000 + y)
                base_color = random.choice(grass_colors)
                pygame.draw.rect(self.screen, base_color, (x, y, TILE_SIZE, TILE_SIZE))

                # Add grass blade details
                for _ in range(8):
                    blade_x = x + random.randint(2, TILE_SIZE - 2)
                    blade_y = y + random.randint(2, TILE_SIZE - 2)
                    blade_color = (min(255, base_color[0] + 20), min(255, base_color[1] + 30), min(255, base_color[2] + 20))
                    pygame.draw.line(self.screen, blade_color, (blade_x, blade_y), (blade_x, blade_y - 3), 1)

                # Occasional darker spots
                if random.random() > 0.8:
                    spot_color = (max(0, base_color[0] - 20), max(0, base_color[1] - 20), max(0, base_color[2] - 20))
                    pygame.draw.circle(self.screen, spot_color, (x + TILE_SIZE // 2, y + TILE_SIZE // 2), 4)

        random.seed()  # Reset random seed

    def draw_furniture_item(self, x, y, item_name):
        """Draw realistic furniture sprites"""
        if item_name == "Bed":
            # Bed frame
            pygame.draw.rect(self.screen, (80, 50, 30), (x, y + 30, 70, 50))
            # Mattress
            pygame.draw.rect(self.screen, (200, 200, 220), (x + 5, y + 25, 60, 40))
            # Pillow
            pygame.draw.ellipse(self.screen, (240, 240, 250), (x + 10, y + 20, 25, 15))
            # Blanket
            pygame.draw.rect(self.screen, (100, 150, 200), (x + 10, y + 40, 50, 30))

        elif item_name == "Table":
            # Table top
            pygame.draw.rect(self.screen, (139, 90, 43), (x, y + 20, 70, 10))
            # Table legs
            pygame.draw.rect(self.screen, (100, 60, 30), (x + 5, y + 30, 8, 30))
            pygame.draw.rect(self.screen, (100, 60, 30), (x + 57, y + 30, 8, 30))
            # Shadow on top
            pygame.draw.rect(self.screen, (120, 80, 40), (x + 5, y + 22, 60, 3))

        elif item_name == "Chair":
            # Seat
            pygame.draw.rect(self.screen, (139, 90, 43), (x + 10, y + 35, 40, 25))
            # Back
            pygame.draw.rect(self.screen, (139, 90, 43), (x + 15, y + 10, 30, 30))
            # Legs
            pygame.draw.rect(self.screen, (100, 60, 30), (x + 12, y + 60, 6, 20))
            pygame.draw.rect(self.screen, (100, 60, 30), (x + 42, y + 60, 6, 20))

        elif item_name == "Lamp":
            # Base
            pygame.draw.circle(self.screen, (80, 80, 80), (x + 30, y + 70), 12)
            # Pole
            pygame.draw.rect(self.screen, (100, 100, 100), (x + 28, y + 30, 4, 40))
            # Lampshade
            pygame.draw.polygon(self.screen, (255, 240, 200), [(x + 15, y + 30), (x + 45, y + 30), (x + 40, y + 15), (x + 20, y + 15)])
            # Light glow
            pygame.draw.circle(self.screen, (255, 255, 200), (x + 30, y + 25), 8)

        elif item_name == "Bookshelf":
            # Main frame
            pygame.draw.rect(self.screen, (101, 67, 33), (x, y, 60, 80))
            # Shelves
            for shelf in range(4):
                shelf_y = y + 15 + shelf * 20
                pygame.draw.rect(self.screen, (80, 50, 20), (x + 2, shelf_y, 56, 3))
                # Books
                for book in range(4):
                    book_color = random.choice([(200, 50, 50), (50, 100, 200), (50, 150, 50), (150, 100, 50)])
                    pygame.draw.rect(self.screen, book_color, (x + 5 + book * 13, shelf_y - 12, 10, 12))

        elif item_name == "Rug":
            # Rug base
            pygame.draw.ellipse(self.screen, (150, 50, 50), (x, y + 40, 80, 50))
            # Pattern
            for i in range(3):
                pygame.draw.ellipse(self.screen, (180, 80, 80), (x + 10 + i * 20, y + 50, 15, 10))

        elif item_name == "Painting":
            # Frame
            pygame.draw.rect(self.screen, (139, 90, 43), (x + 10, y + 10, 50, 40))
            # Canvas
            pygame.draw.rect(self.screen, (200, 220, 255), (x + 15, y + 15, 40, 30))
            # Simple landscape
            pygame.draw.rect(self.screen, (100, 200, 100), (x + 15, y + 30, 40, 15))  # Ground
            pygame.draw.circle(self.screen, (255, 200, 50), (x + 25, y + 22), 5)  # Sun

        elif item_name == "Couch":
            # Base
            pygame.draw.rect(self.screen, (100, 50, 150), (x, y + 30, 80, 40))
            # Back
            pygame.draw.rect(self.screen, (100, 50, 150), (x + 5, y + 15, 70, 20))
            # Armrests
            pygame.draw.rect(self.screen, (90, 40, 140), (x, y + 25, 15, 25))
            pygame.draw.rect(self.screen, (90, 40, 140), (x + 65, y + 25, 15, 25))
            # Cushions
            pygame.draw.rect(self.screen, (120, 70, 170), (x + 10, y + 32, 25, 15))
            pygame.draw.rect(self.screen, (120, 70, 170), (x + 45, y + 32, 25, 15))

    def draw_house_interior(self):
        """Draw house location"""
        holiday = self.get_holiday()

        # Floor with wood texture
        for y in range(0, SCREEN_HEIGHT, TILE_SIZE):
            for x in range(0, SCREEN_WIDTH, TILE_SIZE):
                random.seed(x * 1000 + y)
                wood_variation = random.randint(-10, 10)
                color = (160 + wood_variation, 120 + wood_variation, 80 + wood_variation)
                pygame.draw.rect(self.screen, color, (x, y, TILE_SIZE, TILE_SIZE))
                # Wood grain
                pygame.draw.line(self.screen, (140 + wood_variation, 100 + wood_variation, 60 + wood_variation),
                               (x, y + TILE_SIZE // 2), (x + TILE_SIZE, y + TILE_SIZE // 2), 1)
        random.seed()

        # Draw furniture with realistic sprites
        for i, item in enumerate(self.house_items):
            fx = 100 + (i % 3) * 200
            fy = 100 + (i // 3) * 150
            self.draw_furniture_item(fx, fy, item)
            # Label
            text = self.font.render(item, True, BLACK)
            self.screen.blit(text, (fx, fy + 90))

        if not self.house_items:
            text = self.large_font.render("Your house is empty", True, GRAY)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2))

        # Draw pet if owned and not away
        if self.pet and not self.pet_away:
            self.draw_pet(600, 400, self.pet)
            pet_status = self.font.render(f"Your {self.pet} is home. Press P to send traveling.", True, (100, 100, 255))
            self.screen.blit(pet_status, (550, 480))
        elif self.pet and self.pet_away:
            away_text = self.font.render(f"Your {self.pet} is traveling...", True, (200, 100, 50))
            self.screen.blit(away_text, (550, 450))
            return_text = self.font.render(f"Will return on Day {self.pet_return_day}", True, (200, 100, 50))
            self.screen.blit(return_text, (550, 475))

        # Show pet gifts if any
        if self.pet_gifts:
            gift_text = self.font.render("Pet brought gifts! Press P to collect", True, (255, 100, 100))
            self.screen.blit(gift_text, (SCREEN_WIDTH // 2 - gift_text.get_width() // 2, 80))

        # Show pet purchase option if eligible
        if self.money >= 5000 and not self.pet:
            purchase_text = self.font.render("Press P to buy a pet for $5000!", True, (100, 255, 100))
            self.screen.blit(purchase_text, (SCREEN_WIDTH // 2 - purchase_text.get_width() // 2, 520))

        # Draw holiday decorations
        if holiday:
            self.draw_holiday_decorations(holiday, "house")

    def draw_forest(self):
        """Draw forest location"""
        holiday = self.get_holiday()
        self.draw_grass_background()

        # Draw trees
        for i in range(15):
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(100, SCREEN_HEIGHT - 100)
            random.seed(i + self.current_day * 100)
            self.draw_tree(x, y)
        random.seed()

        # Draw items
        for i, (item_name, value, color) in enumerate(self.forest_items):
            x = 150 + (i % 3) * 200
            y = 200 + (i // 3) * 150
            self.draw_gem(x, y, color)
            text = self.font.render(f"{item_name} ${value}", True, WHITE)
            bg_rect = text.get_rect(center=(x, y + 25))
            bg_rect.inflate_ip(10, 5)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            self.screen.blit(text, (x - text.get_width() // 2, y + 15))

        # Draw holiday decorations
        if holiday:
            self.draw_holiday_decorations(holiday, "forest")

    def draw_car(self, x, y, color=(200, 50, 50)):
        """Draw a detailed car with realistic features"""
        # Car body main
        pygame.draw.rect(self.screen, color, (x, y, 60, 30))

        # Body highlights and shadows for 3D effect
        lighter = tuple(min(255, c + 30) for c in color)
        darker = tuple(max(0, c - 40) for c in color)
        pygame.draw.line(self.screen, lighter, (x, y), (x + 60, y), 2)  # Top highlight
        pygame.draw.rect(self.screen, darker, (x, y + 20, 60, 10))  # Bottom shadow

        # Hood/front grille detail
        pygame.draw.rect(self.screen, darker, (x + 52, y + 10, 7, 10))
        pygame.draw.line(self.screen, (30, 30, 30), (x + 53, y + 12), (x + 53, y + 18), 1)
        pygame.draw.line(self.screen, (30, 30, 30), (x + 57, y + 12), (x + 57, y + 18), 1)

        # Roof/cabin with rounded corners
        roof_color = tuple(max(0, c - 15) for c in color)
        pygame.draw.rect(self.screen, roof_color, (x + 12, y - 12, 36, 12))
        pygame.draw.line(self.screen, lighter, (x + 12, y - 12), (x + 48, y - 12), 2)  # Roof shine

        # Windows with frames
        window_color = (80, 120, 150)
        # Front windshield
        pygame.draw.polygon(self.screen, window_color, [(x + 14, y - 10), (x + 30, y - 10), (x + 30, y), (x + 16, y)])
        # Rear window
        pygame.draw.rect(self.screen, window_color, (x + 34, y - 10, 12, 10))
        # Window frames
        pygame.draw.rect(self.screen, darker, (x + 31, y - 10, 2, 10))  # Middle divider

        # Side mirror
        pygame.draw.circle(self.screen, darker, (x + 10, y + 5), 3)

        # Wheels with detailed rims
        wheel_positions = [(x + 12, y + 30), (x + 48, y + 30)]
        for wx, wy in wheel_positions:
            pygame.draw.circle(self.screen, BLACK, (wx, wy), 7)  # Tire
            pygame.draw.circle(self.screen, DARK_GRAY, (wx, wy), 5)  # Rim
            pygame.draw.circle(self.screen, (120, 120, 130), (wx, wy), 3)  # Hub
            # Rim spokes
            for angle in [0, 90, 180, 270]:
                spoke_x = wx + int(3 * math.cos(math.radians(angle)))
                spoke_y = wy + int(3 * math.sin(math.radians(angle)))
                pygame.draw.line(self.screen, (100, 100, 110), (wx, wy), (spoke_x, spoke_y), 1)

        # Headlights with glow effect
        pygame.draw.circle(self.screen, YELLOW, (x + 58, y + 8), 4)
        pygame.draw.circle(self.screen, (255, 255, 200), (x + 58, y + 8), 2)
        pygame.draw.circle(self.screen, YELLOW, (x + 58, y + 22), 4)
        pygame.draw.circle(self.screen, (255, 255, 200), (x + 58, y + 22), 2)

        # Taillights
        pygame.draw.circle(self.screen, (200, 0, 0), (x + 2, y + 8), 3)
        pygame.draw.circle(self.screen, (200, 0, 0), (x + 2, y + 22), 3)

        # Windshield shine/reflection
        pygame.draw.line(self.screen, WHITE, (x + 16, y - 8), (x + 22, y - 8), 2)
        pygame.draw.line(self.screen, (200, 200, 200), (x + 36, y - 8), (x + 40, y - 8), 1)

        # Door handle
        pygame.draw.line(self.screen, darker, (x + 25, y + 12), (x + 30, y + 12), 2)

    def draw_traffic_light(self, x, y):
        """Draw a detailed traffic light with realistic features"""
        # Pole with base
        pole_color = (60, 60, 60)
        pygame.draw.rect(self.screen, pole_color, (x + 12, y + 60, 6, 40))
        # Pole base
        pygame.draw.rect(self.screen, (50, 50, 50), (x + 8, y + 98, 14, 4))

        # Light box housing
        housing_color = (40, 40, 40)
        pygame.draw.rect(self.screen, housing_color, (x, y, 30, 60))
        pygame.draw.rect(self.screen, (70, 70, 70), (x + 2, y + 2, 26, 56))

        # Hood/visor for each light
        visor_color = (30, 30, 30)
        pygame.draw.rect(self.screen, visor_color, (x - 2, y + 3, 34, 3))  # Top visor
        pygame.draw.rect(self.screen, visor_color, (x - 2, y + 21, 34, 3))  # Middle visor
        pygame.draw.rect(self.screen, visor_color, (x - 2, y + 39, 34, 3))  # Bottom visor

        # Determine which light is active
        current_time = pygame.time.get_ticks()
        light_cycle = (current_time // 2000) % 3

        # Red light with glow
        if light_cycle == 0:
            pygame.draw.circle(self.screen, (255, 100, 100), (x + 15, y + 12), 10)  # Glow
            pygame.draw.circle(self.screen, (255, 0, 0), (x + 15, y + 12), 8)
            pygame.draw.circle(self.screen, (255, 150, 150), (x + 15, y + 12), 4)  # Bright center
        else:
            pygame.draw.circle(self.screen, (60, 0, 0), (x + 15, y + 12), 8)
            pygame.draw.circle(self.screen, (40, 0, 0), (x + 15, y + 12), 6)

        # Yellow light with glow
        if light_cycle == 1:
            pygame.draw.circle(self.screen, (255, 255, 100), (x + 15, y + 30), 10)  # Glow
            pygame.draw.circle(self.screen, (255, 255, 0), (x + 15, y + 30), 8)
            pygame.draw.circle(self.screen, (255, 255, 200), (x + 15, y + 30), 4)  # Bright center
        else:
            pygame.draw.circle(self.screen, (60, 60, 0), (x + 15, y + 30), 8)
            pygame.draw.circle(self.screen, (40, 40, 0), (x + 15, y + 30), 6)

        # Green light with glow
        if light_cycle == 2:
            pygame.draw.circle(self.screen, (100, 255, 100), (x + 15, y + 48), 10)  # Glow
            pygame.draw.circle(self.screen, (0, 255, 0), (x + 15, y + 48), 8)
            pygame.draw.circle(self.screen, (150, 255, 150), (x + 15, y + 48), 4)  # Bright center
        else:
            pygame.draw.circle(self.screen, (0, 60, 0), (x + 15, y + 48), 8)
            pygame.draw.circle(self.screen, (0, 40, 0), (x + 15, y + 48), 6)

    def draw_bicycle(self, x, y):
        """Draw a detailed bicycle with realistic features"""
        bike_color = (100, 150, 255)
        frame_shadow = (70, 110, 200)

        # Wheels with tires and rims
        wheel_positions = [(x + 10, y + 25), (x + 30, y + 25)]
        for wx, wy in wheel_positions:
            # Tire
            pygame.draw.circle(self.screen, BLACK, (wx, wy), 8, 2)
            pygame.draw.circle(self.screen, (40, 40, 40), (wx, wy), 7, 1)
            # Rim
            pygame.draw.circle(self.screen, (180, 180, 190), (wx, wy), 5, 1)
            # Hub
            pygame.draw.circle(self.screen, (150, 150, 160), (wx, wy), 2)
            # Spokes - more detailed
            for angle in range(0, 360, 45):
                ex = wx + int(6 * math.cos(math.radians(angle)))
                ey = wy + int(6 * math.sin(math.radians(angle)))
                pygame.draw.line(self.screen, (140, 140, 150), (wx, wy), (ex, ey), 1)

        # Frame tubes with shadows for 3D effect
        # Main triangle frame
        pygame.draw.line(self.screen, frame_shadow, (x + 11, y + 6), (x + 21, y + 16), 3)
        pygame.draw.line(self.screen, bike_color, (x + 10, y + 5), (x + 20, y + 15), 3)

        pygame.draw.line(self.screen, frame_shadow, (x + 21, y + 16), (x + 11, y + 26), 3)
        pygame.draw.line(self.screen, bike_color, (x + 20, y + 15), (x + 10, y + 25), 3)

        pygame.draw.line(self.screen, frame_shadow, (x + 21, y + 16), (x + 31, y + 26), 3)
        pygame.draw.line(self.screen, bike_color, (x + 20, y + 15), (x + 30, y + 25), 3)

        # Top tube to handlebars
        pygame.draw.line(self.screen, frame_shadow, (x + 11, y + 6), (x + 16, y + 3), 3)
        pygame.draw.line(self.screen, bike_color, (x + 10, y + 5), (x + 15, y + 2), 3)

        # Seat post
        pygame.draw.line(self.screen, frame_shadow, (x + 21, y + 16), (x + 21, y + 9), 2)
        pygame.draw.line(self.screen, bike_color, (x + 20, y + 15), (x + 20, y + 8), 2)

        # Seat with cushion detail
        seat_color = (60, 40, 20)
        pygame.draw.ellipse(self.screen, seat_color, (x + 16, y + 6, 12, 5))
        pygame.draw.line(self.screen, (80, 60, 40), (x + 17, y + 8), (x + 26, y + 8), 1)

        # Handlebars with grips
        handlebar_color = (80, 80, 90)
        pygame.draw.line(self.screen, handlebar_color, (x + 15, y + 2), (x + 12, y), 2)
        pygame.draw.line(self.screen, handlebar_color, (x + 15, y + 2), (x + 18, y), 2)
        # Handlebar grips
        pygame.draw.circle(self.screen, (50, 50, 50), (x + 12, y), 2)
        pygame.draw.circle(self.screen, (50, 50, 50), (x + 18, y), 2)

        # Pedal crank
        crank_color = (120, 120, 130)
        pygame.draw.line(self.screen, crank_color, (x + 20, y + 15), (x + 18, y + 20), 2)
        pygame.draw.rect(self.screen, (80, 80, 80), (x + 16, y + 19, 4, 2))  # Pedal

        # Chain (simplified)
        pygame.draw.line(self.screen, (100, 100, 100), (x + 20, y + 16), (x + 30, y + 24), 1)

        # Front fork
        pygame.draw.line(self.screen, bike_color, (x + 15, y + 2), (x + 10, y + 25), 2)

    def draw_playground(self, x, y):
        """Draw detailed playground equipment with realistic features"""
        # Swing set with metal frame
        swing_color = (180, 90, 40)
        metal_color = (120, 120, 130)

        # A-frame legs for stability
        # Left A-frame
        pygame.draw.line(self.screen, metal_color, (x - 5, y + 80), (x + 3, y + 30), 4)
        pygame.draw.line(self.screen, metal_color, (x + 11, y + 80), (x + 3, y + 30), 4)
        # Right A-frame
        pygame.draw.line(self.screen, metal_color, (x + 55, y + 80), (x + 63, y + 30), 4)
        pygame.draw.line(self.screen, metal_color, (x + 71, y + 80), (x + 63, y + 30), 4)

        # Top bar with support
        pygame.draw.rect(self.screen, metal_color, (x, y + 28, 66, 8))
        # Metal shine
        pygame.draw.line(self.screen, (160, 160, 170), (x + 2, y + 30), (x + 64, y + 30), 2)

        # Two swings
        for swing_offset in [0, 35]:
            swing_x = x + 15 + swing_offset
            # Chains with links
            chain_color = (100, 100, 100)
            for cy in range(int(y + 36), int(y + 60), 4):
                pygame.draw.line(self.screen, chain_color, (swing_x, cy), (swing_x, cy + 3), 2)
                pygame.draw.line(self.screen, chain_color, (swing_x + 6, cy), (swing_x + 6, cy + 3), 2)
            # Chain attachment at top
            pygame.draw.circle(self.screen, chain_color, (swing_x, y + 36), 3)
            pygame.draw.circle(self.screen, chain_color, (swing_x + 6, y + 36), 3)
            # Swing seat with contour
            seat_color = (200, 80, 80) if swing_offset == 0 else (80, 150, 200)
            pygame.draw.rect(self.screen, seat_color, (swing_x - 2, y + 60, 12, 5))
            pygame.draw.rect(self.screen, tuple(max(0, c - 40) for c in seat_color),
                           (swing_x - 2, y + 60, 12, 5), 1)
            # Seat highlight
            pygame.draw.line(self.screen, tuple(min(255, c + 30) for c in seat_color),
                           (swing_x - 1, y + 61), (swing_x + 9, y + 61), 1)

        # Slide with platform
        slide_x = x + 90
        slide_y = y + 40

        # Platform structure
        platform_color = swing_color
        # Platform floor
        pygame.draw.rect(self.screen, platform_color, (slide_x - 10, slide_y, 35, 6))
        # Platform railings
        for rx in [slide_x - 10, slide_x + 20]:
            pygame.draw.rect(self.screen, platform_color, (rx, slide_y - 15, 3, 15))
        pygame.draw.rect(self.screen, platform_color, (slide_x - 10, slide_y - 15, 33, 3))

        # Ladder with rungs
        ladder_color = metal_color
        # Side rails
        pygame.draw.rect(self.screen, ladder_color, (slide_x - 10, slide_y + 6, 4, 40))
        pygame.draw.rect(self.screen, ladder_color, (slide_x + 6, slide_y + 6, 4, 40))
        # Rungs
        for i in range(5):
            rung_y = slide_y + 10 + i * 8
            pygame.draw.rect(self.screen, ladder_color, (slide_x - 10, rung_y, 20, 3))
            # Rung shine
            pygame.draw.line(self.screen, (160, 160, 170), (slide_x - 9, rung_y + 1), (slide_x + 8, rung_y + 1), 1)

        # Slide surface with sides
        slide_surface_color = (255, 200, 50)
        slide_shadow = (200, 150, 30)
        # Slide bed
        slide_points = [(slide_x + 20, slide_y), (slide_x + 70, slide_y + 50),
                       (slide_x + 70, slide_y + 54), (slide_x + 20, slide_y + 4)]
        pygame.draw.polygon(self.screen, slide_surface_color, slide_points)
        # Slide shine
        shine_points = [(slide_x + 22, slide_y + 1), (slide_x + 72, slide_y + 51),
                       (slide_x + 70, slide_y + 50), (slide_x + 20, slide_y)]
        pygame.draw.polygon(self.screen, (255, 255, 150), shine_points)
        # Left side rail
        left_rail = [(slide_x + 20, slide_y - 8), (slide_x + 70, slide_y + 42),
                    (slide_x + 70, slide_y + 50), (slide_x + 20, slide_y)]
        pygame.draw.polygon(self.screen, slide_shadow, left_rail)
        # Right side rail
        right_rail = [(slide_x + 20, slide_y + 4), (slide_x + 70, slide_y + 54),
                     (slide_x + 70, slide_y + 62), (slide_x + 20, slide_y + 12)]
        pygame.draw.polygon(self.screen, slide_shadow, right_rail)

        # Sandbox area
        sandbox_x = x + 180
        sandbox_y = y + 50
        # Sandbox border
        border_color = (140, 90, 40)
        pygame.draw.rect(self.screen, border_color, (sandbox_x, sandbox_y, 60, 30), 4)
        # Sand
        sand_color = (230, 200, 150)
        pygame.draw.rect(self.screen, sand_color, (sandbox_x + 4, sandbox_y + 4, 52, 22))
        # Sand toys
        # Bucket
        pygame.draw.rect(self.screen, (200, 50, 50), (sandbox_x + 15, sandbox_y + 12, 8, 10))
        pygame.draw.rect(self.screen, (180, 40, 40), (sandbox_x + 14, sandbox_y + 10, 10, 2))
        # Shovel
        pygame.draw.line(self.screen, (100, 100, 100), (sandbox_x + 40, sandbox_y + 8),
                        (sandbox_x + 45, sandbox_y + 18), 2)
        pygame.draw.polygon(self.screen, (50, 100, 200),
                          [(sandbox_x + 45, sandbox_y + 18), (sandbox_x + 50, sandbox_y + 20),
                           (sandbox_x + 48, sandbox_y + 24), (sandbox_x + 43, sandbox_y + 22)])

    def draw_npc(self, x, y, color):
        """Draw a detailed NPC person with realistic features"""
        size = 32
        skin = (255, 220, 177)

        # Head with facial features
        pygame.draw.circle(self.screen, skin, (x, y), size // 6)
        # Head outline
        pygame.draw.circle(self.screen, (200, 180, 150), (x, y), size // 6, 1)

        # Hair (varied based on x position for variety)
        hair_styles = [(100, 70, 40), (200, 180, 100), (50, 40, 30), (150, 100, 50)]
        hair_color = hair_styles[int(x) % len(hair_styles)]
        # Hair top
        pygame.draw.arc(self.screen, hair_color, (x - size // 6, y - size // 6, size // 3, size // 4),
                       0, 3.14, 3)

        # Eyes
        eye_y = y - 1
        pygame.draw.circle(self.screen, (50, 50, 50), (x - 2, eye_y), 1)
        pygame.draw.circle(self.screen, (50, 50, 50), (x + 2, eye_y), 1)

        # Smile
        pygame.draw.arc(self.screen, (180, 100, 100), (x - 3, y - 2, 6, 6), 3.5, 5.9, 1)

        # Neck
        pygame.draw.rect(self.screen, skin, (x - size // 16, y + size // 6 - 2, size // 8, size // 12))

        # Body/torso with clothing detail
        body_y = y + size // 8
        body_height = size // 3
        pygame.draw.rect(self.screen, color, (x - size // 8, body_y, size // 4, body_height))
        # Clothing details
        darker_color = tuple(max(0, c - 30) for c in color)
        pygame.draw.rect(self.screen, darker_color, (x - size // 8, body_y, size // 4, body_height), 1)
        # Buttons
        for by in [body_y + 2, body_y + 7, body_y + 12]:
            pygame.draw.circle(self.screen, darker_color, (x, by), 1)

        # Arms with animated swing
        arm_swing = int((x + y) % 10 - 5)  # Simple animation based on position
        left_arm_color = color
        right_arm_color = color
        # Left arm
        pygame.draw.line(self.screen, left_arm_color,
                        (x - size // 8, body_y + 2),
                        (x - size // 4, body_y + size // 6 + arm_swing), 3)
        # Hand
        pygame.draw.circle(self.screen, skin, (x - size // 4, body_y + size // 6 + arm_swing), 2)
        # Right arm
        pygame.draw.line(self.screen, right_arm_color,
                        (x + size // 8, body_y + 2),
                        (x + size // 4, body_y + size // 6 - arm_swing), 3)
        # Hand
        pygame.draw.circle(self.screen, skin, (x + size // 4, body_y + size // 6 - arm_swing), 2)

        # Legs with pants
        pants_color = (50, 50, 80)
        leg_y_start = y + size // 2
        leg_y_end = y + size * 2 // 3
        # Left leg
        pygame.draw.line(self.screen, pants_color,
                        (x - size // 12, leg_y_start),
                        (x - size // 12, leg_y_end), 4)
        # Right leg
        pygame.draw.line(self.screen, pants_color,
                        (x + size // 12, leg_y_start),
                        (x + size // 12, leg_y_end), 4)

        # Shoes
        shoe_color = (80, 60, 40)
        pygame.draw.ellipse(self.screen, shoe_color,
                          (x - size // 12 - 2, leg_y_end - 1, 5, 3))
        pygame.draw.ellipse(self.screen, shoe_color,
                          (x + size // 12 - 2, leg_y_end - 1, 5, 3))

    def draw_town(self):
        """Draw bustling town with houses, cars, traffic lights, bikes, playground, and people"""
        holiday = self.get_holiday()

        # Draw roads first
        road_color = (60, 60, 70)
        sidewalk_color = (150, 150, 160)

        # Horizontal road
        pygame.draw.rect(self.screen, road_color, (0, SCREEN_HEIGHT // 2 - 50, SCREEN_WIDTH, 100))
        # Road lines
        for i in range(0, SCREEN_WIDTH, 60):
            pygame.draw.rect(self.screen, YELLOW, (i, SCREEN_HEIGHT // 2 - 5, 40, 3))

        # Sidewalks
        pygame.draw.rect(self.screen, sidewalk_color, (0, SCREEN_HEIGHT // 2 - 70, SCREEN_WIDTH, 20))
        pygame.draw.rect(self.screen, sidewalk_color, (0, SCREEN_HEIGHT // 2 + 50, SCREEN_WIDTH, 20))

        # Vertical road
        pygame.draw.rect(self.screen, road_color, (SCREEN_WIDTH // 2 - 50, 0, 100, SCREEN_HEIGHT // 2 - 50))
        pygame.draw.rect(self.screen, road_color, (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 + 50, 100, SCREEN_HEIGHT))
        # Vertical road lines
        for i in range(0, SCREEN_HEIGHT, 60):
            if i < SCREEN_HEIGHT // 2 - 50 or i > SCREEN_HEIGHT // 2 + 50:
                pygame.draw.rect(self.screen, YELLOW, (SCREEN_WIDTH // 2 - 5, i, 3, 40))

        # Grass areas
        grass_color = (80, 160, 80)
        # Top left quadrant
        pygame.draw.rect(self.screen, grass_color, (0, 0, SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 - 70))
        # Top right quadrant
        pygame.draw.rect(self.screen, grass_color, (SCREEN_WIDTH // 2 + 50, 0, SCREEN_WIDTH, SCREEN_HEIGHT // 2 - 70))
        # Bottom left quadrant
        pygame.draw.rect(self.screen, grass_color, (0, SCREEN_HEIGHT // 2 + 70, SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT))
        # Bottom right quadrant
        pygame.draw.rect(self.screen, grass_color, (SCREEN_WIDTH // 2 + 50, SCREEN_HEIGHT // 2 + 70, SCREEN_WIDTH, SCREEN_HEIGHT))

        # Draw houses - multiple residential homes
        house_positions = [
            (80, 120), (220, 120), (360, 120),  # Top left
            (800, 120), (940, 120), (1080, 120),  # Top right
            (80, 600), (220, 600), (360, 600),  # Bottom left
            (800, 600), (940, 600), (1080, 600)  # Bottom right
        ]
        house_colors = [
            (210, 180, 140), (200, 160, 120), (190, 170, 150),
            (180, 150, 130), (220, 190, 160), (200, 170, 140),
            (190, 160, 130), (210, 170, 140), (195, 165, 135),
            (205, 175, 145), (185, 155, 125), (215, 185, 155)
        ]
        for (hx, hy), hcolor in zip(house_positions, house_colors):
            self.draw_house(hx, hy, 100, hcolor)

        # Traffic lights at intersection
        self.draw_traffic_light(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 - 140)
        self.draw_traffic_light(SCREEN_WIDTH // 2 + 55, SCREEN_HEIGHT // 2 - 70)
        self.draw_traffic_light(SCREEN_WIDTH // 2 - 20, SCREEN_HEIGHT // 2 + 55)
        self.draw_traffic_light(SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 20)

        # Cars on roads - animated
        car_offset = (self.current_day * 10) % 300
        self.draw_car(100 + car_offset, SCREEN_HEIGHT // 2 - 35, (200, 50, 50))
        self.draw_car(600 + car_offset, SCREEN_HEIGHT // 2 + 10, (50, 100, 200))
        self.draw_car(900 - car_offset, SCREEN_HEIGHT // 2 - 35, (50, 200, 50))
        # Vertical road cars
        self.draw_car(SCREEN_WIDTH // 2 - 35, 200 + car_offset, (255, 200, 0))
        self.draw_car(SCREEN_WIDTH // 2 + 5, 700 - car_offset, (150, 50, 150))

        # Bicycles on sidewalks
        bike_offset = (self.current_day * 5) % 400
        self.draw_bicycle(200 + bike_offset, SCREEN_HEIGHT // 2 - 60)
        self.draw_bicycle(800 - bike_offset, SCREEN_HEIGHT // 2 + 55)

        # Playground in bottom left park area
        self.draw_playground(150, SCREEN_HEIGHT // 2 + 150)

        # NPCs walking around
        npc_colors = [(100, 150, 200), (200, 100, 150), (150, 200, 100), (200, 150, 100), (150, 100, 200)]
        npc_positions = [
            (300 + (self.current_day * 3) % 200, SCREEN_HEIGHT // 2 - 65),
            (500 - (self.current_day * 4) % 200, SCREEN_HEIGHT // 2 + 60),
            (150, 300 + (self.current_day * 2) % 100),
            (900, 250 + (self.current_day * 3) % 150),
            (1100 - (self.current_day * 2) % 100, 700)
        ]
        for (npx, npy), npc_color in zip(npc_positions, npc_colors):
            self.draw_npc(npx, npy, npc_color)

        # Draw treasure items on grass areas
        for i, (item_name, value, color) in enumerate(self.town_items):
            # Place items in grass areas away from roads
            if i % 2 == 0:
                x = 150 + (i % 3) * 150
                y = 250
            else:
                x = 850 + (i % 3) * 150
                y = 750
            self.draw_gem(x, y, color)
            text = self.font.render(f"{item_name} ${value}", True, WHITE)
            bg_rect = text.get_rect(center=(x, y + 30))
            bg_rect.inflate_ip(10, 5)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            self.screen.blit(text, (x - text.get_width() // 2, y + 20))

        # Draw holiday decorations
        if holiday:
            self.draw_holiday_decorations(holiday, "town")

    def draw_sell_store(self):
        """Draw selling store"""
        holiday = self.get_holiday()
        self.screen.fill(DARK_GRAY)

        title = self.large_font.render("Selling Store - Press Q to Sell", True, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))

        if self.inventory:
            for i, (item_name, value, color) in enumerate(self.inventory):
                y = 100 + i * 60
                self.draw_gem(100, y, color)
                text = self.font.render(f"{i + 1}. {item_name} - ${value}", True, WHITE)
                self.screen.blit(text, (150, y - 10))
        else:
            text = self.large_font.render("Your inventory is empty", True, GRAY)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2))

        # Draw holiday decorations
        if holiday:
            self.draw_holiday_decorations(holiday, "sell_store")

    def draw_furniture_store(self):
        """Draw furniture store"""
        holiday = self.get_holiday()
        self.screen.fill((100, 80, 60))

        title = self.large_font.render("Furniture Store - Press E to Buy", True, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 30))

        items = list(self.furniture_store_items.items())
        for i, (item_name, price) in enumerate(items):
            y = 100 + i * 50
            pygame.draw.rect(self.screen, BROWN, (100, y - 15, 30, 30))
            text = self.font.render(f"{i + 1}. {item_name} - ${price}", True, WHITE)
            self.screen.blit(text, (150, y - 10))

        # Draw holiday decorations
        if holiday:
            self.draw_holiday_decorations(holiday, "furniture_store")

    def calculate_garden_score(self):
        """Calculate garden score based on plots, tools, and items planted"""
        score = 0

        # Base score for having tools (10 points each)
        score += len(self.owned_tools) * 10

        # Score for items in garden plots (placeholder - will be used when planting is implemented)
        score += len(self.garden_plots) * 5

        # Bonus for having all three tools
        if len(self.owned_tools) >= 3:
            score += 20

        # Bonus for seeds/plants in inventory (ready to plant)
        seed_count = sum(1 for item in self.inventory if "Seed" in item[0] or "Plant" in item[0])
        score += seed_count * 3

        # Cap at 100
        return min(score, 100)

    def draw_garden(self):
        """Draw garden with realistic soil plots and environment"""
        holiday = self.get_holiday()

        # Sky with gradient
        for y in range(SCREEN_HEIGHT // 3):
            sky_color = (int(135 - y * 0.1), int(206 - y * 0.15), int(250 - y * 0.05))
            pygame.draw.line(self.screen, sky_color, (0, y), (SCREEN_WIDTH, y))

        # Clouds
        for cx, cy in [(200, 80), (600, 100), (1000, 70)]:
            pygame.draw.ellipse(self.screen, WHITE, (cx, cy, 80, 30))
            pygame.draw.ellipse(self.screen, WHITE, (cx + 20, cy - 10, 60, 30))
            pygame.draw.ellipse(self.screen, WHITE, (cx + 40, cy, 70, 25))

        # Background grass
        grass_base = (34, 139, 34)
        pygame.draw.rect(self.screen, grass_base, (0, SCREEN_HEIGHT // 3, SCREEN_WIDTH, SCREEN_HEIGHT * 2 // 3))

        # Grass texture with varied greens
        random.seed(12345)  # Consistent grass pattern
        for i in range(300):
            gx = random.randint(0, SCREEN_WIDTH)
            gy = random.randint(SCREEN_HEIGHT // 3, SCREEN_HEIGHT)
            grass_shade = (
                random.randint(20, 50),
                random.randint(120, 160),
                random.randint(20, 50)
            )
            # Grass blades
            blade_height = random.randint(3, 8)
            pygame.draw.line(self.screen, grass_shade, (gx, gy), (gx, gy - blade_height), 1)
            pygame.draw.line(self.screen, grass_shade, (gx, gy), (gx + 1, gy - blade_height + 2), 1)
        random.seed()

        # Wooden fence around garden area
        fence_color = (139, 90, 43)
        fence_dark = (100, 60, 30)
        plot_size = 150
        plot_margin = 50
        start_x = (SCREEN_WIDTH - (3 * plot_size + 2 * plot_margin)) // 2
        start_y = SCREEN_HEIGHT // 3 + 50

        # Fence posts and rails
        fence_x_start = start_x - 40
        fence_x_end = start_x + 3 * plot_size + 2 * plot_margin + 40
        fence_y_start = start_y - 40
        fence_y_end = start_y + 3 * plot_size + 2 * plot_margin + 40

        # Horizontal rails
        for fy in [fence_y_start, fence_y_start + 20, fence_y_end - 20, fence_y_end]:
            pygame.draw.rect(self.screen, fence_color, (fence_x_start, fy, fence_x_end - fence_x_start, 8))
            pygame.draw.line(self.screen, fence_dark, (fence_x_start, fy), (fence_x_end, fy), 2)

        # Vertical posts
        for fx in range(fence_x_start, fence_x_end, 80):
            pygame.draw.rect(self.screen, fence_color, (fx, fence_y_start, 12, fence_y_end - fence_y_start))
            pygame.draw.rect(self.screen, fence_dark, (fx, fence_y_start, 12, fence_y_end - fence_y_start), 2)
            # Post caps
            pygame.draw.polygon(self.screen, fence_dark, [
                (fx + 6, fence_y_start - 5), (fx, fence_y_start), (fx + 12, fence_y_start)
            ])

        # Draw garden plot grid (3x3 grid of plots)
        for row in range(3):
            for col in range(3):
                plot_x = start_x + col * (plot_size + plot_margin)
                plot_y = start_y + row * (plot_size + plot_margin)

                # Rich soil background
                soil_base = (90, 60, 30)
                pygame.draw.rect(self.screen, soil_base, (plot_x, plot_y, plot_size, plot_size))

                # Soil texture with depth
                for i in range(40):
                    random.seed(plot_x + plot_y + i)
                    sx = plot_x + random.randint(5, plot_size - 5)
                    sy = plot_y + random.randint(5, plot_size - 5)
                    soil_shade = (
                        random.randint(70, 100),
                        random.randint(45, 65),
                        random.randint(20, 35)
                    )
                    size = random.randint(2, 5)
                    pygame.draw.circle(self.screen, soil_shade, (sx, sy), size)
                random.seed()

                # Raised bed border with wood planks
                border_color = (120, 80, 40)
                border_highlight = (150, 100, 50)
                pygame.draw.rect(self.screen, border_color, (plot_x - 5, plot_y - 5, plot_size + 10, 8))
                pygame.draw.line(self.screen, border_highlight, (plot_x - 5, plot_y - 5), (plot_x + plot_size + 5, plot_y - 5), 2)
                pygame.draw.rect(self.screen, border_color, (plot_x - 5, plot_y + plot_size - 3, plot_size + 10, 8))
                pygame.draw.rect(self.screen, border_color, (plot_x - 5, plot_y, 8, plot_size))
                pygame.draw.line(self.screen, border_highlight, (plot_x - 5, plot_y), (plot_x - 5, plot_y + plot_size), 2)
                pygame.draw.rect(self.screen, border_color, (plot_x + plot_size - 3, plot_y, 8, plot_size))

                # Realistic furrows with depth
                for i in range(6):
                    furrow_y = plot_y + 20 + i * 22
                    # Dark shadow in furrow
                    pygame.draw.line(self.screen, (60, 40, 20),
                                   (plot_x + 15, furrow_y - 1),
                                   (plot_x + plot_size - 15, furrow_y - 1), 3)
                    # Main furrow
                    pygame.draw.line(self.screen, (80, 50, 25),
                                   (plot_x + 15, furrow_y),
                                   (plot_x + plot_size - 15, furrow_y), 4)
                    # Highlight edge
                    pygame.draw.line(self.screen, (100, 65, 35),
                                   (plot_x + 15, furrow_y + 2),
                                   (plot_x + plot_size - 15, furrow_y + 2), 2)

        # Title
        title = self.large_font.render("Garden", True, WHITE)
        title_bg = pygame.Rect(SCREEN_WIDTH // 2 - title.get_width() // 2 - 10, 10,
                               title.get_width() + 20, title.get_height() + 10)
        pygame.draw.rect(self.screen, BLACK, title_bg)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 15))

        # Instructions
        instruction = self.font.render("Go south to Garden Shop to buy seeds and tools", True, WHITE)
        inst_bg = pygame.Rect(SCREEN_WIDTH // 2 - instruction.get_width() // 2 - 10, 50,
                             instruction.get_width() + 20, instruction.get_height() + 10)
        pygame.draw.rect(self.screen, BLACK, inst_bg)
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 55))

        # Draw holiday decorations
        if holiday:
            self.draw_holiday_decorations(holiday, "garden")

    def draw_garden_shop(self):
        """Draw realistic garden shop interior"""
        holiday = self.get_holiday()

        # Wooden floor
        floor_color = (139, 90, 43)
        for y in range(0, SCREEN_HEIGHT, 48):
            for x in range(0, SCREEN_WIDTH, 200):
                pygame.draw.rect(self.screen, floor_color, (x, y, 198, 46))
                # Wood grain
                grain_color = (120, 75, 35)
                for gx in range(x, x + 198, 20):
                    pygame.draw.line(self.screen, grain_color, (gx, y), (gx, y + 46), 1)

        # Wall shelves background
        shelf_bg = (101, 67, 33)
        pygame.draw.rect(self.screen, shelf_bg, (0, 0, SCREEN_WIDTH, 80))

        # Store sign at top
        sign_bg = (34, 139, 34)
        pygame.draw.rect(self.screen, sign_bg, (SCREEN_WIDTH // 2 - 300, 10, 600, 60))
        pygame.draw.rect(self.screen, (25, 100, 25), (SCREEN_WIDTH // 2 - 300, 10, 600, 60), 4)
        title = self.large_font.render("Garden Shop - Press E to Buy", True, GOLD)
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 25))

        # Divide items into two columns with shelves
        items = list(self.garden_shop_items.items())
        col_width = SCREEN_WIDTH // 2

        for i, (item_name, price) in enumerate(items):
            col = i // 6  # 6 items per column
            row = i % 6
            x = 100 + col * col_width
            y = 120 + row * 80

            # Display shelf/box
            shelf_color = (160, 120, 80)
            shelf_shadow = (120, 90, 60)
            pygame.draw.rect(self.screen, shelf_shadow, (x - 10, y + 25, 280, 50))
            pygame.draw.rect(self.screen, shelf_color, (x - 10, y + 20, 280, 50))
            pygame.draw.rect(self.screen, shelf_shadow, (x - 10, y + 20, 280, 50), 2)

            # Draw detailed icon based on item type
            if "Seed" in item_name:
                # Seed packet
                packet_colors = {
                    "Tomato": (200, 50, 50),
                    "Carrot": (255, 140, 0),
                    "Potato": (210, 180, 140),
                    "Corn": (255, 215, 0),
                    "Sunflower": (255, 200, 50)
                }
                packet_color = next((c for k, c in packet_colors.items() if k in item_name), (100, 180, 100))
                pygame.draw.rect(self.screen, packet_color, (x, y, 35, 45))
                pygame.draw.rect(self.screen, (80, 80, 80), (x, y, 35, 45), 2)
                # Seeds inside packet visual
                for sx, sy in [(x+10, y+15), (x+20, y+15), (x+15, y+25), (x+10, y+30), (x+20, y+30)]:
                    pygame.draw.circle(self.screen, (60, 40, 20), (sx, sy), 2)
            elif "Plant" in item_name:
                # Potted plant
                pot_color = (160, 82, 45)
                pygame.draw.polygon(self.screen, pot_color, [(x+5, y+35), (x+30, y+35), (x+25, y+10), (x+10, y+10)])
                pygame.draw.rect(self.screen, (120, 60, 30), (x+5, y+35), (25, 8))
                # Plant leaves
                leaf_color = (34, 139, 34)
                pygame.draw.circle(self.screen, leaf_color, (x+17, y+15), 8)
                pygame.draw.circle(self.screen, leaf_color, (x+12, y+8), 6)
                pygame.draw.circle(self.screen, leaf_color, (x+22, y+8), 6)
            else:
                # Tool icons - more detailed
                tool_metal = (169, 169, 169)
                tool_handle = (101, 67, 33)
                if "Hoe" in item_name:
                    pygame.draw.rect(self.screen, tool_handle, (x + 15, y + 5, 5, 30))
                    pygame.draw.rect(self.screen, tool_metal, (x + 5, y + 30, 25, 8))
                    pygame.draw.line(self.screen, (140, 140, 140), (x + 7, y + 32), (x + 28, y + 32), 2)
                elif "Watering" in item_name:
                    pygame.draw.ellipse(self.screen, tool_metal, (x + 5, y + 20, 25, 18))
                    pygame.draw.rect(self.screen, tool_metal, (x + 25, y + 25, 8, 3))
                    pygame.draw.rect(self.screen, tool_handle, (x, y + 23, 8, 10))
                else:  # Shovel
                    pygame.draw.rect(self.screen, tool_handle, (x + 15, y + 5, 5, 25))
                    pygame.draw.polygon(self.screen, tool_metal, [(x+10, y+30), (x+25, y+30), (x+17, y+42)])
                    pygame.draw.line(self.screen, (140, 140, 140), (x + 17, y + 30), (x + 17, y + 40), 2)

            # Item name and price with better formatting
            name_text = self.font.render(f"{i + 1}. {item_name}", True, BLACK)
            price_text = self.font.render(f"${price}", True, (34, 139, 34))
            self.screen.blit(name_text, (x + 45, y + 15))
            self.screen.blit(price_text, (x + 45, y + 40))

        # Draw holiday decorations
        if holiday:
            self.draw_holiday_decorations(holiday, "garden_shop")

    def draw_ui(self):
        """Draw UI overlay (money, location, day)"""
        # Top bar background
        pygame.draw.rect(self.screen, BLACK, (0, 0, SCREEN_WIDTH, 40))

        # Money display
        money_text = self.font.render(f"Money: ${self.money}", True, GOLD)
        self.screen.blit(money_text, (10, 10))

        # Location
        location_text = self.font.render(f"Location: {self.location.upper()}", True, WHITE)
        self.screen.blit(location_text, (SCREEN_WIDTH // 2 - location_text.get_width() // 2, 10))

        # Date (calendar)
        date_text = self.font.render(f"{self.month_names[self.current_month - 1]} {self.current_date}, Year {self.year}", True, WHITE)
        self.screen.blit(date_text, (SCREEN_WIDTH - 160, 10))

        # Message display (center of screen)
        if self.message_timer > 0:
            message_surface = self.large_font.render(self.message, True, WHITE)
            bg_rect = message_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            bg_rect.inflate_ip(20, 10)
            pygame.draw.rect(self.screen, BLACK, bg_rect)
            pygame.draw.rect(self.screen, GOLD, bg_rect, 3)
            self.screen.blit(message_surface, message_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
            self.message_timer -= 1

        # Controls hint
        if self.pet:
            controls = self.font.render("WASD: Move | Q: Sell | E: Collect/Buy | P: Pet | X: Camera | N: Next Day", True, WHITE)
        else:
            controls = self.font.render("WASD: Move | Q: Sell | E: Collect/Buy | X: Camera | N: Next Day | 1-8: Buy", True, WHITE)
        self.screen.blit(controls, (SCREEN_WIDTH // 2 - controls.get_width() // 2, SCREEN_HEIGHT - 25))

    def handle_start_menu(self, key):
        """Handle start menu input"""
        if key == pygame.K_1:
            # New game
            self.game_state = "character_select"
        elif key == pygame.K_2 and os.path.exists(self.save_file):
            # Load game
            if self.load_game():
                self.game_state = "playing"
                self.spawn_daily_items()
                self.show_message("Game loaded!")

    def handle_character_selection(self, key):
        """Handle character selection input"""
        if key == pygame.K_1:
            self.player = self.characters[0]
            self.game_state = "playing"
            self.spawn_daily_items()
        elif key == pygame.K_2:
            self.player = self.characters[1]
            self.game_state = "playing"
            self.spawn_daily_items()
        elif key == pygame.K_3:
            self.player = self.characters[2]
            self.game_state = "playing"
            self.spawn_daily_items()
        elif key == pygame.K_4:
            self.player = self.characters[3]
            self.game_state = "playing"
            self.spawn_daily_items()

    def handle_pet_selection(self, key):
        """Handle pet selection input"""
        pets = ["cat", "dog", "gecko"]
        if key == pygame.K_1 and self.money >= 5000:
            self.pet = pets[0]
            self.money -= 5000
            self.game_state = "playing"
            self.show_message(f"You bought a {self.pet}!")
        elif key == pygame.K_2 and self.money >= 5000:
            self.pet = pets[1]
            self.money -= 5000
            self.game_state = "playing"
            self.show_message(f"You bought a {self.pet}!")
        elif key == pygame.K_3 and self.money >= 5000:
            self.pet = pets[2]
            self.money -= 5000
            self.game_state = "playing"
            self.show_message(f"You bought a {self.pet}!")

    def show_message(self, text):
        """Show a temporary message"""
        self.message = text
        self.message_timer = 120  # Show for 2 seconds at 60 FPS

    def check_item_proximity(self):
        """Check if player is near any items and collect them"""
        collection_distance = 50  # pixels

        if self.location == "forest":
            items_to_remove = []
            for i, (item_name, value, color) in enumerate(self.forest_items):
                # Calculate item position (same as drawing logic)
                item_x = 150 + (i % 3) * 200
                item_y = 200 + (i // 3) * 150

                # Check distance to player
                distance = math.sqrt((self.player_x - item_x)**2 + (self.player_y - item_y)**2)
                if distance < collection_distance:
                    self.inventory.append((item_name, value, color))
                    items_to_remove.append(i)
                    self.show_message(f"Collected {item_name}!")

            # Remove collected items (in reverse to maintain indices)
            for i in reversed(items_to_remove):
                self.forest_items.pop(i)

        elif self.location == "town":
            items_to_remove = []
            for i, (item_name, value, color) in enumerate(self.town_items):
                # Calculate item position (same as drawing logic)
                if i % 2 == 0:
                    item_x = 150 + (i % 3) * 150
                    item_y = 250
                else:
                    item_x = 850 + (i % 3) * 150
                    item_y = 750

                # Check distance to player
                distance = math.sqrt((self.player_x - item_x)**2 + (self.player_y - item_y)**2)
                if distance < collection_distance:
                    self.inventory.append((item_name, value, color))
                    items_to_remove.append(i)
                    self.show_message(f"Collected {item_name}!")

            # Remove collected items (in reverse to maintain indices)
            for i in reversed(items_to_remove):
                self.town_items.pop(i)

    def collect_item(self):
        """Collect item from current location (legacy method for 'E' key)"""
        if self.location == "forest" and self.forest_items:
            item = self.forest_items.pop(0)
            self.inventory.append(item)
            self.show_message(f"Collected {item[0]}!")
        elif self.location == "town" and self.town_items:
            item = self.town_items.pop(0)
            self.inventory.append(item)
            self.show_message(f"Collected {item[0]}!")

    def sell_item(self):
        """Sell item from inventory"""
        if self.inventory and self.location == "sell_store":
            item = self.inventory.pop(0)
            self.money += item[1]
            self.show_message(f"Sold {item[0]} for ${item[1]}!")
        elif self.location != "sell_store":
            self.show_message("Go to the selling store to sell items!")
        else:
            self.show_message("No items to sell!")

    def buy_furniture(self, item_number=None):
        """Buy furniture item"""
        if self.location == "furniture_store":
            items = list(self.furniture_store_items.items())
            if items:
                # If no specific item number, buy the first item
                index = (item_number - 1) if item_number and 1 <= item_number <= len(items) else 0
                item_name, price = items[index]
                if self.money >= price:
                    self.money -= price
                    self.house_items.append(item_name)
                    self.show_message(f"Bought {item_name} for ${price}!")
                else:
                    self.show_message(f"Not enough money! Need ${price}, have ${self.money}")
        else:
            self.show_message("Go to the furniture store to buy items!")

    def buy_garden_item(self, item_number=None):
        """Buy garden shop item (tools, seeds, plants)"""
        if self.location == "garden_shop":
            items = list(self.garden_shop_items.items())
            if items:
                # If no specific item number, buy the first item
                index = (item_number - 1) if item_number and 1 <= item_number <= len(items) else 0
                item_name, price = items[index]
                if self.money >= price:
                    self.money -= price
                    # Add to appropriate inventory
                    if any(tool in item_name for tool in ["Hoe", "Watering Can", "Shovel"]):
                        if item_name not in self.owned_tools:
                            self.owned_tools.append(item_name)
                            self.show_message(f"Bought {item_name} for ${price}!")
                        else:
                            self.show_message(f"You already own a {item_name}!")
                            self.money += price  # Refund
                    else:
                        # Seeds or plants go to inventory
                        self.inventory.append((item_name, price, GREEN))
                        self.show_message(f"Bought {item_name} for ${price}!")
                else:
                    self.show_message(f"Not enough money! Need ${price}, have ${self.money}")
        else:
            self.show_message("Go to the garden shop to buy items!")

    def handle_game_input(self, key):
        """Handle gameplay input"""
        # Movement handled in update() via key presses
        if key == pygame.K_q:
            self.sell_item()
        elif key == pygame.K_e:
            if self.location in ["forest", "town"]:
                self.collect_item()
            elif self.location == "furniture_store":
                self.buy_furniture()
            elif self.location == "garden_shop":
                self.buy_garden_item()
        elif key == pygame.K_p:
            # Handle pet interactions
            if self.location == "house":
                if self.pet_gifts:
                    # Collect pet gifts
                    for gift in self.pet_gifts:
                        self.inventory.append(gift)
                    self.show_message(f"Collected {len(self.pet_gifts)} gifts from your {self.pet}!")
                    self.pet_gifts = []
                elif self.money >= 5000 and not self.pet:
                    # Buy pet
                    self.game_state = "pet_select"
                elif self.pet and not self.pet_away:
                    # Send pet away
                    self.pet_away = True
                    self.pet_return_day = self.current_day + random.randint(2, 5)
                    self.show_message(f"Your {self.pet} is traveling! Will return Day {self.pet_return_day}")
        elif key == pygame.K_x:
            self.camera_view = "first_person" if self.camera_view == "third_person" else "third_person"
        elif key == pygame.K_n:
            self.advance_date()
            self.spawn_daily_items()

            # Check for holidays
            holiday = self.get_holiday()
            if holiday == "christmas":
                self.show_message("Merry Christmas! 🎄")
                self.play_holiday_music(holiday)
            elif holiday == "new_years_eve":
                # Garden Competition!
                garden_score = self.calculate_garden_score()
                if garden_score >= 50:  # Winning threshold
                    self.money += 1000
                    self.show_message(f"🎉 NEW YEAR'S EVE! You WON the garden competition! Score: {garden_score}/100. Prize: $1000!")
                else:
                    self.show_message(f"🎆 Happy New Year's Eve! Garden score: {garden_score}/100. Need 50+ to win $1000 prize!")
                self.play_holiday_music(holiday)
            elif holiday == "agatha_birthday":
                self.show_message("Happy Birthday Agatha! 🎂")
                self.money += 500  # Birthday bonus
                self.play_holiday_music(holiday)
            elif holiday == "halloween":
                self.show_message("Happy Halloween! 🎃")
                self.play_holiday_music(holiday)
            elif holiday == "valentines":
                self.show_message("Happy Valentine's Day! 💝")
                self.play_holiday_music(holiday)
            elif holiday == "easter":
                self.show_message("Happy Easter! 🐰")
                self.play_holiday_music(holiday)
            elif holiday == "april_fools":
                self.show_message("April Fools! 🤪")
                self.play_holiday_music(holiday)

            # Check for bonus every 5-10 days
            days_since_bonus = self.current_day - self.last_bonus_day
            bonus_interval = random.randint(5, 10)
            if days_since_bonus >= bonus_interval:
                self.money += 1000
                self.last_bonus_day = self.current_day
                self.show_message("BONUS! You received $1000!")
        # F5 to save game
        elif key == pygame.K_F5:
            self.save_game()
        # Number keys for buying specific items
        elif key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8, pygame.K_9, pygame.K_0]:
            item_num = key - pygame.K_0  # Convert key to number
            if self.location == "furniture_store":
                self.buy_furniture(item_num)
            elif self.location == "garden_shop":
                self.buy_garden_item(item_num)

    def get_character_color(self):
        """Get color for selected character"""
        colors = {
            "Knight": (220, 220, 220),
            "Wizard": (138, 43, 226),
            "Archer": (34, 139, 34),
            "Explorer": (184, 134, 11)
        }
        return colors.get(self.player, (220, 220, 220))

    def check_location_transition(self):
        """Check if player has moved to screen edge and transition to adjacent location"""
        # Define location connections (like a map grid)
        location_map = {
            "house": {"north": "forest", "west": "sell_store", "east": "furniture_store", "south": "garden"},
            "forest": {"north": None, "west": "town", "east": None, "south": "house"},
            "town": {"north": None, "west": None, "east": "forest", "south": None},
            "sell_store": {"north": None, "west": None, "east": "house", "south": None},
            "furniture_store": {"north": None, "west": "house", "east": None, "south": None},
            "garden": {"north": "house", "west": None, "east": None, "south": "garden_shop"},
            "garden_shop": {"north": "garden", "west": None, "east": None, "south": None}
        }

        transition_margin = 30
        new_location = None

        # Check if player is at edge of screen
        if self.player_y < transition_margin:  # North edge
            new_location = location_map.get(self.location, {}).get("north")
            if new_location:
                self.location = new_location
                self.player_y = SCREEN_HEIGHT - 100  # Appear at bottom of new location
        elif self.player_y > SCREEN_HEIGHT - transition_margin:  # South edge
            new_location = location_map.get(self.location, {}).get("south")
            if new_location:
                self.location = new_location
                self.player_y = 100  # Appear at top of new location
        elif self.player_x < transition_margin:  # West edge
            new_location = location_map.get(self.location, {}).get("west")
            if new_location:
                self.location = new_location
                self.player_x = SCREEN_WIDTH - 100  # Appear at right of new location
        elif self.player_x > SCREEN_WIDTH - transition_margin:  # East edge
            new_location = location_map.get(self.location, {}).get("east")
            if new_location:
                self.location = new_location
                self.player_x = 100  # Appear at left of new location

    def update_player_movement(self):
        """Update player position based on key presses"""
        keys = pygame.key.get_pressed()
        old_x, old_y = self.player_x, self.player_y

        if keys[pygame.K_w]:
            self.player_y -= self.player_speed
            self.player_direction = "up"
        if keys[pygame.K_s]:
            self.player_y += self.player_speed
            self.player_direction = "down"
        if keys[pygame.K_a]:
            self.player_x -= self.player_speed
            self.player_direction = "left"
        if keys[pygame.K_d]:
            self.player_x += self.player_speed
            self.player_direction = "right"

        # Check for location transitions at screen edges
        self.check_location_transition()

        # Keep player within screen bounds (with small margin for transition detection)
        self.player_x = max(10, min(SCREEN_WIDTH - 10, self.player_x))
        self.player_y = max(10, min(SCREEN_HEIGHT - 10, self.player_y))

    def run(self):
        """Main game loop"""
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.game_state == "playing":
                            # Save before quitting
                            self.save_game()
                        self.running = False
                    elif self.game_state == "start_menu":
                        self.handle_start_menu(event.key)
                    elif self.game_state == "character_select":
                        self.handle_character_selection(event.key)
                    elif self.game_state == "pet_select":
                        self.handle_pet_selection(event.key)
                    elif self.game_state == "playing":
                        self.handle_game_input(event.key)

            # Update player movement in playing state
            if self.game_state == "playing":
                self.update_player_movement()
                self.check_item_proximity()

            # Draw
            if self.game_state == "start_menu":
                self.start_menu_screen()
            elif self.game_state == "character_select":
                self.character_selection_screen()
            elif self.game_state == "pet_select":
                self.pet_selection_screen()
            elif self.game_state == "playing":
                if self.location == "house":
                    self.draw_house_interior()
                elif self.location == "forest":
                    self.draw_forest()
                elif self.location == "town":
                    self.draw_town()
                elif self.location == "sell_store":
                    self.draw_sell_store()
                elif self.location == "furniture_store":
                    self.draw_furniture_store()
                elif self.location == "garden":
                    self.draw_garden()
                elif self.location == "garden_shop":
                    self.draw_garden_shop()

                # Draw player character on top of everything
                char_color = self.get_character_color()
                self.draw_character_sprite(self.player_x, self.player_y, char_color, size=48)

                self.draw_ui()

            pygame.display.flip()
            self.clock.tick(FPS)

        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
