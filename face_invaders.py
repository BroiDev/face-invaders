import random
import pygame
import sqlite3
import json
import os
import math
from enum import Enum

pygame.init()

# ==================== STAŁE ====================
VERSION = "4.0"
WIDTH, HEIGHT = 1920, 1080
FPS = 60

PLAYER_SIZE = 100
ENEMY_SIZE = 75
BULLET_SIZE = 10
PLAYER_SPEED_INCREASE = 0.6
BULLET_SPEED = 10
ENEMY_SPAWN_INTERVAL_DEFAULT = 300
ENEMY_SPAWN_INTERVAL_DECREASE_DEFAULT = 100
LEVEL_INCREASE = 900
ENEMY_SPEED_INCREASE = 0.4
POWERUP_SIZE = 60
MISSILE_SIZE = 50
MISSILE_SPEED = 12
EXPLOSION_RADIUS = 500
POWERUP_DURATION = 500  # Czas trwania power-upa (w klatkach)
POWERUP_SPAWN_INTERVAL = 900  # Co ile klatek pojawia się nowy power-up

# Kolory zdefiniowane jako krotki RGB
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
DARK_GRAY = (50, 50, 50)
LIGHT_GRAY = (150, 150, 150)
GREEN = (0, 255, 0)
ORANGE = (255, 165, 0)
BRONZE = (205, 127, 50)
SILVER = (192, 192, 192)

# ==================== TŁUMACZENIA ====================
TRANSLATIONS = {
    'PL': {
        'title': 'Face Invaders',
        'play': 'Graj',
        'player_name': 'Nazwa gracza',
        'player': 'Gracz',
        'highscores': 'Tabela wyników',
        'settings': 'Ustawienia',
        'quit': 'Wyjdź',
        'back': 'Powrót',
        'score': 'Wynik',
        'language': 'Język',
        'music_volume': 'Głośność muzyki',
        'sfx_volume': 'Głośność efektów',
        'particles': 'Efekty cząsteczkowe',
        'on': 'WŁ',
        'off': 'WYŁ',
        'enter_name': 'Wpisz swoją nazwę:',
        'save': 'Zapisz',
        'rank': 'Poz.',
        'name': 'Nazwa',
        'date': 'Data',
        'no_scores': 'Brak wyników',
        'press_any_key': 'Naciśnij dowolny klawisz...',
        'game_over': 'KONIEC GRY!',
        'play_again': 'Zagraj ponownie',
        'back_to_menu': 'Wróć do menu',
        'paused': 'PAUZA',
        'resume': 'Wznów',
        'restart': 'Restartuj',
        'level': 'Poziom',
        'time_stop_active': 'ZATRZYMANIE CZASU',
    },
    'EN': {
        'title': 'Face Invaders',
        'play': 'Play',
        'player_name': 'Player Name',
        'player': 'Player',
        'highscores': 'High Scores',
        'settings': 'Settings',
        'quit': 'Quit',
        'back': 'Back',
        'score': 'Score',
        'language': 'Language',
        'music_volume': 'Music Volume',
        'sfx_volume': 'SFX Volume',
        'particles': 'Particle Effects',
        'on': 'ON',
        'off': 'OFF',
        'enter_name': 'Enter your name:',
        'save': 'Save',
        'rank': 'Rank',
        'name': 'Name',
        'date': 'Date',
        'no_scores': 'No scores yet',
        'press_any_key': 'Press any key...',
        'game_over': 'GAME OVER!',
        'play_again': 'Play Again',
        'back_to_menu': 'Back to Menu',
        'paused': 'PAUSED',
        'resume': 'Resume',
        'restart': 'Restart',
        'level': 'Level',
        'time_stop_active': 'TIME STOP ACTIVE',
    }
}


# ==================== STANY GRY ====================
class GameState(Enum):
    """
    Wyliczenie reprezentujące możliwe stany gry.
    Pozwala na łatwe zarządzanie przejściami między ekranami (menu, gra, ustawienia itp.).
    """
    INTRO = 1  # Ekran powitalny
    MENU = 2  # Menu główne
    SETTINGS = 3  # Ekran ustawień
    HIGHSCORES = 4  # Tabela wyników
    ENTER_NAME = 5  # Ekran wpisywania nazwy gracza
    PLAYING = 6  # Właściwa rozgrywka
    GAME_OVER = 7  # Ekran końcowy po przegranej
    PAUSED = 8  # Ekran pauzy


# ==================== BAZA DANYCH ====================
def init_database():
    """
    Inicjalizuje bazę danych SQLite.
    Tworzy tabelę 'highscores', jeśli ta jeszcze nie istnieje.
    Tabela przechowuje historię wyników graczy.
    """
    conn = sqlite3.connect('face_invaders.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS highscores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def save_score(player_name, score):
    """
    Zapisuje wynik gracza do bazy danych.

    Args:
        player_name (str): Nazwa gracza.
        score (int): Uzyskany wynik punktowy.
    """
    from datetime import datetime
    conn = sqlite3.connect('face_invaders.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO highscores (player_name, score, date)
        VALUES (?, ?, ?)
    ''', (player_name, score, datetime.now().strftime('%Y-%m-%d %H:%M')))
    conn.commit()
    conn.close()

def get_highscores(limit=10):
    """
    Pobiera listę najlepszych wyników z bazy danych.

    Args:
        limit (int): Maksymalna liczba wyników do pobrania (domyślnie 10).

    Returns:
        list: Lista krotek (player_name, score, date) posortowana malejąco według wyniku.
    """
    conn = sqlite3.connect('face_invaders.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT player_name, score, date FROM highscores
        ORDER BY score DESC
        LIMIT ?
    ''', (limit,))
    results = cursor.fetchall()
    conn.close()
    return results

# ==================== USTAWIENIA ====================
SETTINGS_FILE = 'settings.json'

def load_settings():
    """
    Wczytuje ustawienia gry z pliku JSON.
    Jeśli plik nie istnieje lub wystąpi błąd, zwraca ustawienia domyślne.

    Returns:
        dict: Słownik zawierający ustawienia gry.
    """
    default_settings = {
        'language': 'PL',
        'music_volume': 0.15,
        'sfx_volume': 0.15,
        'particles': True,
        'player_name': ''  # Pusta nazwa = użyj zlokalizowanej domyślnej
    }
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                loaded = json.load(f)
                default_settings.update(loaded)
        except:
            pass
    return default_settings

def save_settings(settings):
    """
    Zapisuje ustawienia gry do pliku JSON.

    Args:
        settings (dict): Słownik z ustawieniami do zapisania.
    """
    with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)

# ==================== CZĄSTECZKI ====================
class Particle:
    """
    Klasa reprezentująca pojedynczą cząsteczkę efektu wizualnego.
    """
    def __init__(self, x, y, color, size_range=(3, 8), life_range=(20, 40)):
        """
        Inicjalizuje nową cząsteczkę.

        Args:
            x (int): Pozycja początkowa X.
            y (int): Pozycja początkowa Y.
            color (tuple): Kolor cząsteczki (R, G, B).
            size_range (tuple): Zakres losowej wielkości (min, max).
            life_range (tuple): Zakres losowego czasu życia (min, max).
        """
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-5, 5)
        self.lifetime = random.randint(*life_range)
        self.size = random.randint(*size_range)

    def update(self):
        """Aktualizuje stan cząsteczki (pozycja, czas życia, wielkość)."""
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1
        self.size = max(0.1, self.size - 0.2)

    def draw(self, surface):
        """
        Rysuje cząsteczkę na podanej powierzchni.

        Args:
            surface (pygame.Surface): Powierzchnia do rysowania.
        """
        if self.lifetime > 0:
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), int(self.size))

class Explosion:
    """
    Klasa obsługująca wizualny efekt fali uderzeniowej eksplozji.
    """
    def __init__(self, x, y, radius):
        """
        Inicjalizuje efekt eksplozji.

        Args:
            x (int): Centrum X eksplozji.
            y (int): Centrum Y eksplozji.
            radius (int): Maksymalny promień eksplozji.
        """
        self.x = x
        self.y = y
        self.radius = radius
        self.lifetime = 15 # Liczba klatek

    def update(self):
        """Aktualizuje licznik czasu trwania efektu."""
        self.lifetime -= 1

    def draw(self, surface):
        """
        Rysuje efekt eksplozji (zanikający okrąg).

        Args:
            surface (pygame.Surface): Powierzchnia do rysowania.
        """
        if self.lifetime > 0:
            # Alpha fade
            alpha = int(255 * (self.lifetime / 15))
            s = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*RED, alpha), (self.radius, self.radius), self.radius)
            # Inner yellow
            pygame.draw.circle(s, (*YELLOW, alpha), (self.radius, self.radius), int(self.radius * 0.7))
            surface.blit(s, (self.x - self.radius, self.y - self.radius))

# ==================== PRZYCISK ====================
class Button:
    """
    Klasa reprezentująca interaktywny przycisk w menu.
    """
    def __init__(self, x, y, width, height, text, font_size=48):
        """
        Inicjalizuje przycisk.

        Args:
            x (int): Współrzędna X środka przycisku.
            y (int): Współrzędna Y środka przycisku.
            width (int): Szerokość przycisku.
            height (int): Wysokość przycisku.
            text (str): Tekst wyświetlany na przycisku.
            font_size (int): Rozmiar czcionki tekstu.
        """
        self.rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
        self.text = text
        self.font = pygame.font.SysFont('consolas', font_size)
        self.hovered = False
        self.base_color = DARK_GRAY
        self.hover_color = GRAY
        self.text_color = WHITE
    
    def draw(self, surface):
        """
        Rysuje przycisk na ekranie.

        Args:
            surface (pygame.Surface): Powierzchnia do rysowania.
        """
        color = self.hover_color if self.hovered else self.base_color
        pygame.draw.rect(surface, color, self.rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, self.rect, 3, border_radius=10)
        
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
    
    def update(self, mouse_pos):
        """
        Aktualizuje stan przycisku (podświetlenie) w zależności od pozycji myszy.

        Args:
            mouse_pos (tuple): Aktualna pozycja kursora myszy (x, y).
        """
        self.hovered = self.rect.collidepoint(mouse_pos)
    
    def is_clicked(self, mouse_pos, mouse_click):
        """
        Sprawdza, czy przycisk został kliknięty.

        Args:
            mouse_pos (tuple): Pozycja myszy.
            mouse_click (bool): Czy przycisk myszy jest wciśnięty.

        Returns:
            bool: True jeśli przycisk został kliknięty, w przeciwnym razie False.
        """
        return self.rect.collidepoint(mouse_pos) and mouse_click


# ==================== SLIDER ====================
class Slider:
    """
    Klasa reprezentująca suwak do wyboru wartości z zakresu (np. głośność).
    """
    def __init__(self, x, y, width, height, min_val, max_val, current_val, label):
        """
        Inicjalizuje suwak.

        Args:
            x (int): Współrzędna X lewego górnego rogu.
            y (int): Współrzędna Y lewego górnego rogu.
            width (int): Szerokość suwaka.
            height (int): Wysokość suwaka.
            min_val (float): Wartość minimalna.
            max_val (float): Wartość maksymalna.
            current_val (float): Aktualna wartość początkowa.
            label (str): Etykieta opisująca suwak.
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.value = current_val
        self.label = label
        self.font = pygame.font.SysFont('consolas', 32)
        self.dragging = False

    def draw(self, surface):
        """
        Rysuje suwak na ekranie.

        Args:
            surface (pygame.Surface): Powierzchnia do rysowania.
        """
        # Etykieta
        label_surf = self.font.render(self.label, True, WHITE)
        surface.blit(label_surf, (self.rect.x, self.rect.y - 35))

        # Tło slidera
        pygame.draw.rect(surface, DARK_GRAY, self.rect, border_radius=5)

        # Wypełnienie
        fill_width = int((self.value - self.min_val) / (self.max_val - self.min_val) * self.rect.width)
        fill_rect = pygame.Rect(self.rect.x, self.rect.y, fill_width, self.rect.height)
        pygame.draw.rect(surface, GREEN, fill_rect, border_radius=5)

        # Ramka
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=5)

        # Wartość procentowa
        percent = int(round(self.value * 100))
        val_surf = self.font.render(f'{percent}%', True, WHITE)
        surface.blit(val_surf, (self.rect.right + 15, self.rect.y))

    def update(self, mouse_pos, mouse_pressed):
        """
        Aktualizuje wartość suwaka na podstawie interakcji użytkownika.

        Args:
            mouse_pos (tuple): Pozycja myszy.
            mouse_pressed (tuple): Stan przycisków myszy.

        Returns:
            float: Zaktualizowana wartość suwaka.
        """
        if mouse_pressed[0]:
            # Powiększamy obszar kliknięcia, żeby łatwiej było złapać krawędzie
            hit_rect = self.rect.inflate(20, 20)
            if hit_rect.collidepoint(mouse_pos) or self.dragging:
                self.dragging = True
                rel_x = mouse_pos[0] - self.rect.x
                rel_x = max(0, min(rel_x, self.rect.width))
                self.value = self.min_val + (rel_x / self.rect.width) * (self.max_val - self.min_val)
        else:
            self.dragging = False
        return self.value

# ==================== TŁO ANIMOWANE ====================
class AnimatedBackground:
    """
    Klasa zarządzająca animowanym tłem (spadające twarze przeciwników).
    """
    def __init__(self, screen, enemy_img):
        """
        Inicjalizuje animowane tło.

        Args:
            screen (pygame.Surface): Główna powierzchnia ekranu.
            enemy_img (pygame.Surface): Obrazek przeciwnika używany w tle.
        """
        self.screen = screen
        self.enemy_img = enemy_img
        self.falling_faces = []
        
        # Generuj spadające twarze
        for _ in range(30):
            self.falling_faces.append({
                'x': random.randint(0, WIDTH),
                'y': random.randint(-HEIGHT, HEIGHT),
                'speed': random.uniform(2, 6),
                'size': random.randint(30, 60),
                'rot': random.randint(0, 360),
                'rot_speed': random.uniform(-3, 3)
            })
    
    def update(self):
        """Aktualizuje pozycje i rotacje elementów tła."""
        for face in self.falling_faces:
            face['y'] += face['speed']
            face['rot'] += face['rot_speed']
            if face['y'] > HEIGHT + 100:
                face['y'] = random.randint(-200, -50)
                face['x'] = random.randint(0, WIDTH)
    
    def draw(self, alpha=100):
        """
        Rysuje animowane tło.

        Args:
            alpha (int): Przezroczystość elementów tła (0-255).
        """
        self.screen.fill(BLACK)
        
        for face in self.falling_faces:
            scaled = pygame.transform.scale(self.enemy_img, (face['size'], face['size']))
            rotated = pygame.transform.rotate(scaled, face['rot'])
            rotated.set_alpha(alpha)
            rect = rotated.get_rect(center=(face['x'], face['y']))
            self.screen.blit(rotated, rect)

# ==================== INTRO ====================
class IntroAnimation:
    """
    Klasa zarządzająca animacją powitalną gry (tytuł + tło).
    """
    def __init__(self, screen, background):
        """
        Inicjalizuje animację intro.

        Args:
            screen (Surface): Powierzchnia do rysowania.
            background (AnimatedBackground): Obiekt tła.
        """
        self.screen = screen
        self.background = background
        self.timer = 0
        self.duration = 300  # 5 sekund przy 60 FPS
        self.title_font = pygame.font.SysFont('consolas', 120, bold=True)
        self.sub_font = pygame.font.SysFont('consolas', 36)
        self.finished = False
    
    def update(self):
        """Aktualizuje licznik czasu i stan tła."""
        self.timer += 1
        self.background.update()
    
    def draw(self):
        """
        Rysuje animację intro:
        - Tło z spadającymi elementami.
        - Pulsujący tytuł "FACE INVADERS".
        - Napis zachęcający do naciśnięcia klawisza.
        """
        # Rysuj tło
        self.background.draw(alpha=100)
        
        # Animacja tytułu
        progress = min(1.0, self.timer / 120)
        
        # Efekt fade-in dla tytułu
        alpha = int(255 * progress)
        
        # Efekt pulsowania
        pulse = 1.0 + 0.05 * math.sin(self.timer * 0.1)
        
        title_text = "FACE INVADERS"
        title_surf = self.title_font.render(title_text, True, YELLOW)
        
        # Skalowanie z pulsowaniem
        scaled_size = (int(title_surf.get_width() * pulse), int(title_surf.get_height() * pulse))
        title_scaled = pygame.transform.scale(title_surf, scaled_size)
        title_scaled.set_alpha(alpha)
        
        title_rect = title_scaled.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        self.screen.blit(title_scaled, title_rect)
        
        # Podtytuł po pewnym czasie
        if self.timer > 150:
            sub_alpha = int(255 * min(1.0, (self.timer - 150) / 60))
            sub_text = self.sub_font.render(get_text('press_any_key'), True, WHITE)
            sub_text.set_alpha(sub_alpha)
            sub_rect = sub_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 80))
            self.screen.blit(sub_text, sub_rect)
    
    def skip(self):
        """Pomiń animację i zakończ intro."""
        self.finished = True

# ==================== INICJALIZACJA ====================
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Face Invaders")
clock = pygame.time.Clock()

# Inicjalizacja bazy danych
init_database()

# Wczytaj ustawienia
settings = load_settings()

# Dźwięki
# Inicjalizacja i wczytywanie plików audio
pygame.mixer.music.load("sounds/menu.mp3")
pygame.mixer.music.set_volume(settings['music_volume'])
pygame.mixer.music.play(-1)

MUSIC_END = pygame.USEREVENT + 1
pygame.mixer.music.set_endevent(MUSIC_END)
queued_music = None

# Efekty dźwiękowe
hit_sound = pygame.mixer.Sound("sounds/hit.wav")
shoot_sound = pygame.mixer.Sound("sounds/shoot.wav")
miss_sound = pygame.mixer.Sound("sounds/miss.wav")
oof_sound = pygame.mixer.Sound("sounds/oof.wav")
error_sound = pygame.mixer.Sound("sounds/error.wav")
rocket_shoot_sound = pygame.mixer.Sound("sounds/rocket_shoot.wav")
explosion_sound = pygame.mixer.Sound("sounds/explosion.wav")
rocket_acquisition_sound = pygame.mixer.Sound("sounds/rocket_acquisition.wav")
heart_acquisition_sound = pygame.mixer.Sound("sounds/heart_acquisition.wav")
flash_acquisition_sound = pygame.mixer.Sound("sounds/flash_acquisition.mp3")

# Ustawienie głośności efektów
rocket_shoot_sound.set_volume(settings['sfx_volume'] * 0.7)
explosion_sound.set_volume(settings['sfx_volume'])
rocket_acquisition_sound.set_volume(settings['sfx_volume'])
heart_acquisition_sound.set_volume(settings['sfx_volume'])
flash_acquisition_sound.set_volume(settings['sfx_volume'])

def update_sfx_volume(vol):
    """
    Aktualizuje głośność wszystkich efektów dźwiękowych.

    Args:
        vol (float): Nowy poziom głośności (0.0 - 1.0).
    """
    hit_sound.set_volume(vol)
    shoot_sound.set_volume(vol * 0.7)
    miss_sound.set_volume(vol)
    oof_sound.set_volume(vol)
    error_sound.set_volume(vol)
    rocket_shoot_sound.set_volume(vol * 0.7)
    explosion_sound.set_volume(vol)
    rocket_acquisition_sound.set_volume(vol)
    heart_acquisition_sound.set_volume(vol)
    flash_acquisition_sound.set_volume(vol)

update_sfx_volume(settings['sfx_volume'])

# Wczytywanie i skalowanie tekstur gracza i przeciwników
player_img = pygame.image.load("img/happy.png")
player_img = pygame.transform.scale(player_img, (PLAYER_SIZE, PLAYER_SIZE))

enemy_prefab = pygame.image.load("img/angry.png")
enemy_prefab = pygame.transform.scale(enemy_prefab, (ENEMY_SIZE, ENEMY_SIZE))

bubble_img = pygame.image.load("img/bubble.png")
bubble_img = pygame.transform.scale(bubble_img, (POWERUP_SIZE, POWERUP_SIZE))
missile_img = pygame.image.load("img/missile.png")
missile_img = pygame.transform.scale(missile_img, (MISSILE_SIZE, MISSILE_SIZE))

# Wczytywanie ikon i efektów wizualnych dla power-upów
powerup_icons = {
    'rockets': pygame.image.load("img/rockets.png"),
    'time_stop': pygame.image.load("img/time_stop.png"),
    'heart': pygame.image.load("img/heart.png"),
    'flash': pygame.image.load("img/flash.png")
}
powerup_acquisitions = {
    'rockets': pygame.image.load("img/rockets_acquisition.png"),
    'time_stop': pygame.image.load("img/time_stop_acquisition.png"),
    'heart': pygame.image.load("img/heart_acquisition.png"),
    'flash': pygame.image.load("img/flash_acquisition.jpg")
}

# Generowanie gotowych grafik power-upów (bąbelek + ikona w środku)
powerup_images = {}
for p_type, icon in powerup_icons.items():
    # Padding 40-50% -> Rozmiar ikony: ~50-60% rozmiaru bąbelka
    icon_size = int(POWERUP_SIZE * 0.55)
    scaled_icon = pygame.transform.scale(icon, (icon_size, icon_size))

    # Stwórz złożony obraz
    surf = bubble_img.copy()
    # Wyśrodkuj ikonę
    offset = (POWERUP_SIZE - icon_size) // 2
    surf.blit(scaled_icon, (offset, offset))
    powerup_images[p_type] = surf

# ==================== POWER-UPY ====================
class PowerUp(pygame.sprite.Sprite):
    """
    Klasa reprezentująca obiekt power-upa spadający z góry.
    """
    def __init__(self, x, y, p_type):
        """
        Inicjalizuje power-upa.

        Args:
            x (int): Pozycja X.
            y (int): Pozycja Y.
            p_type (str): Typ power-upa (klucz w słowniku powerup_icons).
        """
        super().__init__()
        self.type = p_type
        self.image = powerup_images[p_type]
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = 3

    def update(self):
        """Aktualizuje pozycję power-upa (spadanie)."""
        self.rect.y += self.speed

# Efekt wizualny po zebraniu power-upa
class AcquisitionEffect:
    """
    Efekt wizualny wyświetlany po zebraniu power-upa (np. powiększona ikona na środku).
    """
    def __init__(self, p_type):
        """
        Inicjalizuje efekt zebrania.

        Args:
            p_type (str): Typ zebranego power-upa.
        """
        self.image = powerup_acquisitions[p_type]
        self.timer = 0
        self.max_duration = 120 # 2 sekundy

    def update(self):
        """
        Aktualizuje licznik czasu trwania efektu.
        Returns:
            bool: True jeśli efekt nadal trwa, False jeśli się zakończył.
        """
        self.timer += 1
        return self.timer < self.max_duration

    def draw(self, surface):
        """Obsługuje rysowanie efektu z fade-in i fade-out."""
        if self.timer < self.max_duration:
            alpha = 0
            if self.timer < 20:
                alpha = int(255 * (self.timer / 20))
            elif self.timer > self.max_duration - 40:
                alpha = int(255 * ((self.max_duration - self.timer) / 40))
            else:
                alpha = 255

            alpha = min(alpha, 180)

            temp_img = self.image.copy()
            temp_img.set_alpha(alpha)
            rect = temp_img.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            surface.blit(temp_img, rect)

# ==================== FUNKCJE POMOCNICZE ====================
def get_text(key):
    """
    Pobiera przetłumaczony tekst dla danego klucza.
    Używa ustawionego języka gry.
    """
    return TRANSLATIONS[settings['language']].get(key, key)

def get_player_name():
    """Zwraca nazwę gracza lub zlokalizowaną domyślną nazwę, jeśli pusta."""
    if settings['player_name']:
        return settings['player_name']
    return get_text('player')

def reset_game():
    """
    Resetuje stan gry do początkowego (poziom 1, zerowy wynik itd.).
    Wywoływana przy rozpoczęciu nowej gry.
    """
    global player_x, player_y, player_speed, enemies, bullets, score, level
    global enemy_speed, enemy_timer, max_bullets, decrease_timer
    global enemy_spawn_interval, enemy_spawn_interval_decrease, ammo_flash_timer
    global lives, life_lost_timer
    global powerups, active_powerups, acquisition_fx, powerup_timer, explosions

    level = 1
    player_x = WIDTH // 2 - PLAYER_SIZE // 2
    player_y = HEIGHT - PLAYER_SIZE - 10
    player_speed = WIDTH // 400 + 1
    enemies = []
    bullets = []
    score = 0
    enemy_speed = 1.5
    enemy_timer = ENEMY_SPAWN_INTERVAL_DEFAULT
    max_bullets = 1
    decrease_timer = 0
    ammo_flash_timer = 0
    lives = 3
    life_lost_timer = 0
    enemy_spawn_interval = ENEMY_SPAWN_INTERVAL_DEFAULT
    enemy_spawn_interval_decrease = ENEMY_SPAWN_INTERVAL_DECREASE_DEFAULT

    # Zmienne power-upów
    powerups = pygame.sprite.Group()
    active_powerups = {k: 0 for k in powerup_icons.keys()}
    acquisition_fx = None
    explosions = []
    powerup_timer = POWERUP_SPAWN_INTERVAL

def spawn_bullet(x, y):
    """
    Tworzy nowy pocisk gracza.
    Obsługuje różne typy pocisków (zwykłe, rakiety) i limit amunicji.

    Args:
        x (int): Pozycja X startu pocisku.
        y (int): Pozycja Y startu pocisku.
    """
    global bullets, ammo_flash_timer
    if len(bullets) < max_bullets:
        bullet_type = 'rocket' if active_powerups.get('rockets', 0) > 0 else 'normal'
        bullets.append({'x': x, 'y': y, 'type': bullet_type})

        if bullet_type == 'rocket':
            rocket_shoot_sound.play()
        else:
            shoot_sound.play()
    else:
        error_sound.play()
        ammo_flash_timer = 30  # Miganie przez 0.5 sekundy (30 klatek)

def spawn_particles(x, y, color, count=15, large=False):
    """
    Tworzy grupę cząsteczek (efekt wizualny).

    Args:
        x (int): Pozycja X.
        y (int): Pozycja Y.
        color (tuple): Kolor cząsteczek.
        count (int): Liczba cząsteczek.
        large (bool): Czy cząsteczki mają być duże (np. do eksplozji).
    """
    size_r = (5, 12) if large else (3, 8)
    life_r = (30, 60) if large else (20, 40)
    for _ in range(count):
        particles.append(Particle(x, y, color, size_r, life_r))

# ==================== ZMIENNE GRY ====================
background = AnimatedBackground(screen, enemy_prefab)
game_state = GameState.INTRO
intro = IntroAnimation(screen, background)

running = True
score = 0
level = 1
particles = []

player_speed = WIDTH // 400 + 1
player_x, player_y = WIDTH // 2 - PLAYER_SIZE // 2, HEIGHT - PLAYER_SIZE - 10

enemy_speed = 1.5
enemies = []
enemy_timer = ENEMY_SPAWN_INTERVAL_DEFAULT
enemy_spawn_interval = ENEMY_SPAWN_INTERVAL_DEFAULT
enemy_spawn_interval_decrease = ENEMY_SPAWN_INTERVAL_DECREASE_DEFAULT

# Inicjalizacja zmiennych globalnych power-upów
powerups = pygame.sprite.Group()
active_powerups = {k: 0 for k in powerup_icons.keys()}
acquisition_fx = None
explosions = []
powerup_timer = POWERUP_SPAWN_INTERVAL

max_bullets = 1
bullets = []
decrease_timer = 0
ammo_flash_timer = 0
lives = 3
life_lost_timer = 0

# Pole tekstowe dla nazwy gracza
input_text = settings['player_name']
input_active = False

# Zmienna do śledzenia poprzedniego stanu (dla powrotu z ustawień)
previous_state = GameState.MENU

# ==================== GŁÓWNA PĘTLA ====================
while running:
    if game_state == GameState.PLAYING:
        pygame.mouse.set_visible(False)
    else:
        pygame.mouse.set_visible(True)

    mouse_pos = pygame.mouse.get_pos()
    mouse_click = False
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == MUSIC_END:
            if queued_music:
                try:
                    pygame.mixer.music.load(queued_music)
                    pygame.mixer.music.set_volume(settings['music_volume'])
                    pygame.mixer.music.play(-1)
                except Exception as e:
                    print("Błąd podczas odtwarzania kolejnej ścieżki:", e)
                queued_music = None
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_click = True
        
        # Obsługa stanów
        if game_state == GameState.INTRO:
            if event.type == pygame.KEYDOWN or (event.type == pygame.MOUSEBUTTONDOWN):
                intro.skip()
        
        elif game_state == GameState.ENTER_NAME:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    settings['player_name'] = input_text  # Pusta = użyje zlokalizowanej domyślnej
                    save_settings(settings)
                    game_state = GameState.MENU
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                elif event.key == pygame.K_ESCAPE:
                    game_state = GameState.MENU
                else:
                    if len(input_text) < 20 and event.unicode.isprintable():
                        input_text += event.unicode
        
        elif game_state == GameState.PLAYING:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                previous_state = GameState.PLAYING
                game_state = GameState.PAUSED
                pygame.mixer.pause()
            elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1) or \
               (event.type == pygame.KEYDOWN and event.key in [pygame.K_SPACE, pygame.K_w, pygame.K_UP]):
                spawn_bullet(player_x + PLAYER_SIZE // 2, player_y)
        
        elif game_state == GameState.PAUSED:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                game_state = GameState.PLAYING
                pygame.mixer.unpause()

    # ==================== INTRO ====================
    if game_state == GameState.INTRO:
        intro.update()
        intro.draw()
        if intro.finished:
            game_state = GameState.MENU
    
    # ==================== MENU ====================
    elif game_state == GameState.MENU:
        # Animowane tło
        background.update()
        background.draw(alpha=80)
        
        # Tytuł
        title_font = pygame.font.SysFont('consolas', 96, bold=True)
        title_text = title_font.render(get_text('title'), True, YELLOW)
        title_rect = title_text.get_rect(center=(WIDTH // 2, 150))
        screen.blit(title_text, title_rect)
        
        # Przyciski menu
        btn_y_start = 350
        btn_spacing = 100
        btn_width = 400
        btn_height = 70
        
        play_btn = Button(WIDTH // 2, btn_y_start, btn_width, btn_height, get_text('play'))
        name_btn = Button(WIDTH // 2, btn_y_start + btn_spacing, btn_width, btn_height, get_text('player_name'))
        scores_btn = Button(WIDTH // 2, btn_y_start + btn_spacing * 2, btn_width, btn_height, get_text('highscores'))
        settings_btn = Button(WIDTH // 2, btn_y_start + btn_spacing * 3, btn_width, btn_height, get_text('settings'))
        quit_btn = Button(WIDTH // 2, btn_y_start + btn_spacing * 4, btn_width, btn_height, get_text('quit'))
        
        buttons = [play_btn, name_btn, scores_btn, settings_btn, quit_btn]
        
        for btn in buttons:
            btn.update(mouse_pos)
            btn.draw(screen)
        
        if play_btn.is_clicked(mouse_pos, mouse_click):
            reset_game()
            queued_music = "sounds/bgm.mp3"
            pygame.mixer.music.fadeout(1000)
            game_state = GameState.PLAYING
        elif name_btn.is_clicked(mouse_pos, mouse_click):
            input_text = get_player_name()
            game_state = GameState.ENTER_NAME
        elif scores_btn.is_clicked(mouse_pos, mouse_click):
            game_state = GameState.HIGHSCORES
        elif settings_btn.is_clicked(mouse_pos, mouse_click):
            previous_state = GameState.MENU
            game_state = GameState.SETTINGS
        elif quit_btn.is_clicked(mouse_pos, mouse_click):
            running = False
        
        # Aktualna nazwa gracza
        name_font = pygame.font.SysFont('consolas', 28)
        name_text = name_font.render(f"{get_text('player_name')}: {get_player_name()}", True, LIGHT_GRAY)
        screen.blit(name_text, (20, HEIGHT - 40))

        # Autor i wersja
        version_text = name_font.render(f"© BroiDev  v{VERSION}", True, LIGHT_GRAY)
        screen.blit(version_text, (WIDTH - version_text.get_width() - 20, HEIGHT - 40))
    
    # ==================== USTAWIENIA ====================
    elif game_state == GameState.SETTINGS:
        # Animowane tło
        background.update()
        background.draw(alpha=50)
        
        # Tytuł
        title_font = pygame.font.SysFont('consolas', 72, bold=True)
        title_text = title_font.render(get_text('settings'), True, YELLOW)
        title_rect = title_text.get_rect(center=(WIDTH // 2, 100))
        screen.blit(title_text, title_rect)
        
        # Slidery
        slider_x = WIDTH // 2 - 200
        slider_y = 250
        slider_width = 400
        slider_height = 30
        
        music_slider = Slider(slider_x, slider_y, slider_width, slider_height, 
                             0, 1, settings['music_volume'], get_text('music_volume'))
        sfx_slider = Slider(slider_x, slider_y + 100, slider_width, slider_height,
                           0, 1, settings['sfx_volume'], get_text('sfx_volume'))
        
        mouse_pressed = pygame.mouse.get_pressed()
        settings['music_volume'] = music_slider.update(mouse_pos, mouse_pressed)
        settings['sfx_volume'] = sfx_slider.update(mouse_pos, mouse_pressed)
        
        pygame.mixer.music.set_volume(settings['music_volume'])
        update_sfx_volume(settings['sfx_volume'])
        
        music_slider.draw(screen)
        sfx_slider.draw(screen)
        
        # Język
        buttons_x = WIDTH // 2 + 130
        lang_font = pygame.font.SysFont('consolas', 32)
        lang_label = lang_font.render(get_text('language') + ':', True, WHITE)
        screen.blit(lang_label, (slider_x, slider_y + 180))
        
        pl_btn = Button(buttons_x, slider_y + 200, 80, 50, 'PL', 28)
        en_btn = Button(buttons_x + 100, slider_y + 200, 80, 50, 'EN', 28)
        
        if settings['language'] == 'PL':
            pl_btn.base_color = GREEN
        else:
            en_btn.base_color = GREEN
        
        pl_btn.update(mouse_pos)
        en_btn.update(mouse_pos)
        pl_btn.draw(screen)
        en_btn.draw(screen)
        
        if pl_btn.is_clicked(mouse_pos, mouse_click):
            settings['language'] = 'PL'
        elif en_btn.is_clicked(mouse_pos, mouse_click):
            settings['language'] = 'EN'
        
        # Cząsteczki
        particles_label = lang_font.render(get_text('particles') + ':', True, WHITE)
        screen.blit(particles_label, (slider_x, slider_y + 270))
        
        particles_status = get_text('on') if settings['particles'] else get_text('off')
        particles_btn = Button(buttons_x + 90, slider_y + 290, 100, 50, particles_status, 28)
        particles_btn.base_color = GREEN if settings['particles'] else RED
        particles_btn.update(mouse_pos)
        particles_btn.draw(screen)
        
        if particles_btn.is_clicked(mouse_pos, mouse_click):
            settings['particles'] = not settings['particles']
        
        # Przycisk powrotu
        back_btn = Button(WIDTH // 2, HEIGHT - 100, 300, 60, get_text('back'))
        back_btn.update(mouse_pos)
        back_btn.draw(screen)
        
        if back_btn.is_clicked(mouse_pos, mouse_click):
            save_settings(settings)
            game_state = previous_state
    
    # ==================== TABELA WYNIKÓW ====================
    elif game_state == GameState.HIGHSCORES:
        # Animowane tło
        background.update()
        background.draw(alpha=50)
        
        # Tytuł
        title_font = pygame.font.SysFont('consolas', 72, bold=True)
        title_text = title_font.render(get_text('highscores'), True, YELLOW)
        title_rect = title_text.get_rect(center=(WIDTH // 2, 80))
        screen.blit(title_text, title_rect)
        
        # Nagłówki tabeli
        header_font = pygame.font.SysFont('consolas', 36, bold=True)
        row_font = pygame.font.SysFont('consolas', 32)
        
        table_y = 180
        col_rank = WIDTH // 2 - 500
        col_name = WIDTH // 2 - 350
        col_score = WIDTH // 2 + 50
        col_date = WIDTH // 2 + 200
        
        rank_header = header_font.render(get_text('rank'), True, ORANGE)
        name_header = header_font.render(get_text('name'), True, ORANGE)
        score_header = header_font.render(get_text('score'), True, ORANGE)
        date_header = header_font.render(get_text('date'), True, ORANGE)
        
        screen.blit(rank_header, (col_rank, table_y))
        screen.blit(name_header, (col_name, table_y))
        screen.blit(score_header, (col_score, table_y))
        screen.blit(date_header, (col_date, table_y))
        
        # Linia pod nagłówkami
        pygame.draw.line(screen, WHITE, (col_rank, table_y + 45), (col_date + 290, table_y + 45), 2)
        
        # Wyniki
        scores = get_highscores(10)
        
        if scores:
            for i, (name, sc, date) in enumerate(scores):
                row_y = table_y + 60 + i * 45
                if i == 0:
                    color = YELLOW
                elif i == 1:
                    color = SILVER
                elif i == 2:
                    color = BRONZE
                else:
                    color = WHITE
                
                rank_text = row_font.render(f'{i + 1}.', True, color)
                name_text = row_font.render(name[:15], True, color)
                score_text = row_font.render(str(sc), True, color)
                date_text = row_font.render(date, True, color)
                
                screen.blit(rank_text, (col_rank, row_y))
                screen.blit(name_text, (col_name, row_y))
                screen.blit(score_text, (col_score, row_y))
                screen.blit(date_text, (col_date, row_y))
        else:
            no_scores = row_font.render(get_text('no_scores'), True, GRAY)
            no_rect = no_scores.get_rect(center=(WIDTH // 2, table_y + 150))
            screen.blit(no_scores, no_rect)
        
        # Przycisk powrotu
        back_btn = Button(WIDTH // 2, HEIGHT - 80, 300, 60, get_text('back'))
        back_btn.update(mouse_pos)
        back_btn.draw(screen)
        
        if back_btn.is_clicked(mouse_pos, mouse_click):
            game_state = GameState.MENU
    
    # ==================== WPISYWANIE NAZWY ====================
    elif game_state == GameState.ENTER_NAME:
        # Animowane tło
        background.update()
        background.draw(alpha=50)
        
        # Tytuł
        title_font = pygame.font.SysFont('consolas', 56)
        title_text = title_font.render(get_text('enter_name'), True, WHITE)
        title_rect = title_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
        screen.blit(title_text, title_rect)
        
        # Pole tekstowe
        input_rect = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 25, 500, 60)
        pygame.draw.rect(screen, WHITE, input_rect, 3, border_radius=10)
        
        input_font = pygame.font.SysFont('consolas', 40)
        input_surf = input_font.render(input_text + '|', True, WHITE)
        input_text_rect = input_surf.get_rect(center=input_rect.center)
        screen.blit(input_surf, input_text_rect)
        
        # Przycisk zapisz
        save_btn = Button(WIDTH // 2, HEIGHT // 2 + 100, 200, 60, get_text('save'))
        save_btn.update(mouse_pos)
        save_btn.draw(screen)
        
        if save_btn.is_clicked(mouse_pos, mouse_click):
            settings['player_name'] = input_text  # Pusta = użyje zlokalizowanej domyślnej
            save_settings(settings)
            game_state = GameState.MENU
        
        # Przycisk powrotu
        back_btn = Button(WIDTH // 2, HEIGHT // 2 + 180, 200, 60, get_text('back'))
        back_btn.update(mouse_pos)
        back_btn.draw(screen)
        
        if back_btn.is_clicked(mouse_pos, mouse_click):
            game_state = GameState.MENU
    
    # ==================== GRA ====================
    elif game_state == GameState.PLAYING:
        # Tło (Time Stop Effect)
        screen.fill(BLACK)

        if active_powerups['time_stop'] > 0:
            active_powerups['time_stop'] -= 1
            # Rysujemy efekt tła
            bg_overlay = pygame.Surface((WIDTH, HEIGHT))
            bg_overlay.fill((0, 0, 50)) # Ciemny granat
            bg_overlay.set_alpha(100)
            screen.blit(bg_overlay, (0, 0))

            # Dodatkowy napis
            effect_font = pygame.font.SysFont('consolas', 24)
            effect_text = effect_font.render(get_text('time_stop_active'), True, (100, 100, 255))
            screen.blit(effect_text, (WIDTH//2 - effect_text.get_width()//2, 100))

        if active_powerups['rockets'] > 0:
             active_powerups['rockets'] -= 1

        if active_powerups['flash'] > 0:
             active_powerups['flash'] -= 1

        screen.blit(player_img, (player_x, player_y))
        player_rect = pygame.Rect(player_x, player_y, PLAYER_SIZE, PLAYER_SIZE)

        # Logika power-upów
        powerup_timer -= 1
        if powerup_timer <= 0:
            available_powerups = list(powerup_icons.keys())
            if lives >= 3 and 'heart' in available_powerups:
                available_powerups.remove('heart')

            if available_powerups:
                p_type = random.choice(available_powerups)
                p_x = random.randint(50, WIDTH - 50)
                powerups.add(PowerUp(p_x, -POWERUP_SIZE, p_type))
                powerup_timer = POWERUP_SPAWN_INTERVAL

        powerups.update()
        powerups.draw(screen)

        # Kolizja Gracz <-> PowerUp
        hits = [p for p in powerups if player_rect.colliderect(p.rect)]
        for p in hits:
            if p.type == 'heart':
                lives = min(3, lives + 1)
                heart_acquisition_sound.play()
            else:
                active_powerups[p.type] = POWERUP_DURATION
                if p.type == 'rockets':
                    rocket_acquisition_sound.play()
                elif p.type == 'flash':
                    flash_acquisition_sound.play()

            # Efekt zebrania dla wszystkich power-upów
            if p.type in powerup_acquisitions:
                acquisition_fx = AcquisitionEffect(p.type)

            p.kill()

        # UI: Pasek trwania power-upów
        ui_y = 120
        for p_name, duration in active_powerups.items():
            if duration > 0 and p_name != 'heart':
                # Ikona
                icon = pygame.transform.scale(powerup_icons[p_name], (30, 30))
                screen.blit(icon, (WIDTH - 150, ui_y))

                # Pasek
                bar_width = 100
                bar_height = 10
                fill_width = int(bar_width * (duration / POWERUP_DURATION))

                pygame.draw.rect(screen, DARK_GRAY, (WIDTH - 110, ui_y + 10, bar_width, bar_height))

                bar_color = YELLOW
                if p_name == 'rockets': bar_color = ORANGE
                elif p_name == 'time_stop': bar_color = (100, 100, 255)
                elif p_name == 'flash': bar_color = (255, 255, 100)

                pygame.draw.rect(screen, bar_color, (WIDTH - 110, ui_y + 10, fill_width, bar_height))

                ui_y += 40

        # Aktualizacja pocisków
        for b in bullets:
            speed = MISSILE_SPEED if b['type'] == 'rocket' else BULLET_SPEED
            b['y'] -= speed

        bullets = [b for b in bullets if b['y'] + MISSILE_SIZE >= 0]

        # Rysowanie pocisków
        for b in bullets:
            if b['type'] == 'rocket':
                # Centrujemy rakietę względem współrzędnych pocisku
                r_rect = missile_img.get_rect(center=(int(b['x']), int(b['y'])))
                screen.blit(missile_img, r_rect)
            else:
                pygame.draw.circle(screen, WHITE, (int(b['x']), int(b['y'])), BULLET_SIZE)

        # Aktualizacja wrogów
        enemy_radius = ENEMY_SIZE / 2

        # Logika zatrzymania czasu (spowolnienie wrogów)
        current_enemy_speed = enemy_speed
        if active_powerups['time_stop'] > 0:
            current_enemy_speed *= 0.3 # Spowolnienie do 30%

        for e in enemies[:]:
            e[1] += current_enemy_speed
            if e[1] >= HEIGHT:
                lives -= 1
                life_lost_timer = 30  # Animacja przez 0.5 sekundy
                enemies.remove(e)
                if lives <= 0:
                    save_score(get_player_name(), score)
                    queued_music = "sounds/game_over.mp3"
                    pygame.mixer.stop() # Zatrzymaj wszystkie efekty
                    miss_sound.play()
                    pygame.mixer.music.fadeout(1000)
                    game_state = GameState.GAME_OVER
                    break
                else:
                    miss_sound.play()
                continue
            screen.blit(enemy_prefab, (e[0], e[1]))
        
        # Kolizje pocisk <-> wróg
        for b in bullets[:]:
            bx, by = b['x'], b['y']
            b_radius = MISSILE_SIZE/2 if b['type'] == 'rocket' else BULLET_SIZE

            for e in enemies[:]:
                ex = e[0] + enemy_radius
                ey = e[1] + enemy_radius
                dx = bx - ex
                dy = by - ey
                rsum = b_radius + enemy_radius

                if dx * dx + dy * dy <= rsum * rsum:
                    if b in bullets:
                        bullets.remove(b)
                    if e in enemies:
                        enemies.remove(e)
                        if settings['particles']:
                            spawn_particles(ex, ey, ORANGE)

                    score += 1
                    if b['type'] == 'rocket':
                        explosion_sound.play()
                        # Wybuch obszarowy
                        explosions.append(Explosion(ex, ey, EXPLOSION_RADIUS))

                        # Sprawdź innych wrogów w zasięgu
                        for other_e in enemies[:]:
                             o_cx = other_e[0] + ENEMY_SIZE/2
                             o_cy = other_e[1] + ENEMY_SIZE/2
                             dist = math.hypot(o_cx - ex, o_cy - ey)
                             if dist < EXPLOSION_RADIUS + ENEMY_SIZE/2:
                                 if other_e in enemies:
                                     enemies.remove(other_e)
                                     score += 1  # Bonus za każdego trafionego
                                     if settings['particles']:
                                         spawn_particles(other_e[0] + ENEMY_SIZE/2, other_e[1] + ENEMY_SIZE/2, RED, count=20, large=True)

                        # Wybuch wizualny (cząsteczki)
                        if settings['particles']:
                            spawn_particles(ex, ey, RED, count=50, large=True)
                            spawn_particles(ex, ey, YELLOW, count=30, large=True)
                    else:
                        hit_sound.play()
                    break
        
        # Kolizja wróg <-> gracz
        player_radius = (PLAYER_SIZE - 10) / 2
        player_cx = player_x + 10 + player_radius
        player_cy = player_y + 10 + player_radius
        for e in enemies[:]:
            ex = e[0] + enemy_radius
            ey = e[1] + enemy_radius
            dx = ex - player_cx
            dy = ey - player_cy
            if dx * dx + dy * dy <= (enemy_radius + player_radius) ** 2:
                save_score(get_player_name(), score)
                queued_music = "sounds/game_over.mp3"
                pygame.mixer.stop() # Zatrzymaj wszystkie efekty
                oof_sound.play()
                pygame.mixer.music.fadeout(1000)
                game_state = GameState.GAME_OVER
                break
        
        # Sterowanie graczem
        current_player_speed = player_speed
        if active_powerups['flash'] > 0:
            current_player_speed *= 1.5

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            if player_x - current_player_speed > 0:
                player_x -= current_player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            if player_x + current_player_speed < WIDTH - PLAYER_SIZE:
                player_x += current_player_speed

        # Spawn wrogów
        if enemy_timer >= enemy_spawn_interval:
            enemy_timer = 0
            enemies.append([random.randint(ENEMY_SIZE, WIDTH - ENEMY_SIZE), -ENEMY_SIZE])
        
        # Zwiększanie trudności
        if decrease_timer >= LEVEL_INCREASE:
            level += 1
            decrease_timer = 0
            enemy_spawn_interval -= enemy_spawn_interval_decrease
            enemy_spawn_interval_decrease /= 2
            enemy_speed += ENEMY_SPEED_INCREASE
            player_speed += PLAYER_SPEED_INCREASE
            max_bullets += 1
        
        # Aktualizacja i rysowanie cząsteczek
        if settings['particles']:
            for p in particles[:]:
                p.update()
                if p.lifetime <= 0:
                    particles.remove(p)
                else:
                    p.draw(screen)

        # Aktualizacja wybuchów
        for ex in explosions[:]:
            ex.update()
            ex.draw(screen)
            if ex.lifetime <= 0:
                explosions.remove(ex)

        # Rysowanie efektu zdobycia power-upa
        if acquisition_fx:
            keep_alive = acquisition_fx.update()
            acquisition_fx.draw(screen)
            if not keep_alive:
                acquisition_fx = None

        # Wynik
        score_font = pygame.font.SysFont('consolas', 36)
        score_text = score_font.render(f'{get_text("score")}: {score}', True, WHITE)
        screen.blit(score_text, (10, 18))

        # Wyświetlanie poziomu trudności
        level_text = score_font.render(f'{get_text("level")}: {level}', True, WHITE)
        screen.blit(level_text, (10, HEIGHT - 50))

        # Naboje w magazynku
        ammo_available = max_bullets - len(bullets)
        ammo_icon_x = 10
        ammo_icon_y = 65
        
        # Efekt migania na czerwono gdy brak nabojów
        if ammo_flash_timer > 0:
            ammo_flash_timer -= 1
            # Miganie co 6 klatek
            if (ammo_flash_timer // 6) % 2 == 0:
                ammo_color = RED
            else:
                ammo_color = WHITE
        else:
            ammo_color = WHITE
        
        pygame.draw.circle(screen, ammo_color, (ammo_icon_x + 12, ammo_icon_y + 12), BULLET_SIZE)
        ammo_text = score_font.render(f'{ammo_available}/{max_bullets}', True, ammo_color)
        screen.blit(ammo_text, (ammo_icon_x + 30, ammo_icon_y - 2))
        
        # Serduszka (życia)
        heart_size = 30
        heart_spacing = 40
        heart_y = 18
        heart_start_x = WIDTH - 20 - (3 * heart_spacing)
        
        # Aktualizacja animacji utraty życia
        if life_lost_timer > 0:
            life_lost_timer -= 1
        
        for i in range(3):
            heart_x = heart_start_x + i * heart_spacing
            if i < lives:
                # Pełne serduszko - czerwone
                heart_color = RED
                current_size = heart_size
            else:
                # Puste serduszko - szare
                heart_color = DARK_GRAY
                current_size = heart_size
                # Animacja znikającego serduszka
                if life_lost_timer > 0 and i == lives:
                    # Miganie na czerwono
                    if (life_lost_timer // 4) % 2 == 0:
                        heart_color = RED
                    else:
                        heart_color = DARK_GRAY
            
            # Rysowanie serduszka (prosty kształt z dwóch kół i trójkąta)
            offset = (heart_size - current_size) // 2
            hx = heart_x + offset
            hy = heart_y + offset
            r = current_size // 4
            # Dwa górne kółka
            pygame.draw.circle(screen, heart_color, (hx + r, hy + r), r)
            pygame.draw.circle(screen, heart_color, (hx + current_size - r, hy + r), r)
            # Dolny trójkąt - jako wielokąt
            points = [
                (hx, hy + r),
                (hx + current_size, hy + r),
                (hx + current_size // 2, hy + current_size)
            ]
            pygame.draw.polygon(screen, heart_color, points)
        
        enemy_timer += 1
        decrease_timer += 1
    
    # ==================== PAUZA ====================
    elif game_state == GameState.PAUSED:
        # Animowane tło
        background.update()
        background.draw(alpha=40)
        
        # Tytuł
        pause_font = pygame.font.SysFont('consolas', 96, bold=True)
        pause_text = pause_font.render(get_text('paused'), True, YELLOW)
        pause_rect = pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 180))
        screen.blit(pause_text, pause_rect)
        
        # Przyciski
        resume_btn = Button(WIDTH // 2, HEIGHT // 2 - 50, 350, 70, get_text('resume'))
        restart_btn = Button(WIDTH // 2, HEIGHT // 2 + 40, 350, 70, get_text('restart'))
        pause_settings_btn = Button(WIDTH // 2, HEIGHT // 2 + 130, 350, 70, get_text('settings'))
        pause_menu_btn = Button(WIDTH // 2, HEIGHT // 2 + 220, 350, 70, get_text('back_to_menu'))
        
        pause_buttons = [resume_btn, restart_btn, pause_settings_btn, pause_menu_btn]
        
        for btn in pause_buttons:
            btn.update(mouse_pos)
            btn.draw(screen)
        
        if resume_btn.is_clicked(mouse_pos, mouse_click):
            game_state = GameState.PLAYING
            pygame.mixer.unpause()

        if restart_btn.is_clicked(mouse_pos, mouse_click):
            reset_game()
            game_state = GameState.PLAYING
            pygame.mixer.unpause()

        if pause_settings_btn.is_clicked(mouse_pos, mouse_click):
            previous_state = GameState.PAUSED
            game_state = GameState.SETTINGS
        
        if pause_menu_btn.is_clicked(mouse_pos, mouse_click):
            queued_music = "menu.mp3"
            pygame.mixer.music.fadeout(1000)
            game_state = GameState.MENU
    
    # ==================== KONIEC GRY ====================
    elif game_state == GameState.GAME_OVER:
        # Animowane tło
        background.update()
        background.draw(alpha=60)
        
        # Tytuł
        over_font = pygame.font.SysFont('consolas', 128, bold=True)
        over_text = over_font.render(get_text('game_over'), True, RED)
        over_rect = over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 150))
        screen.blit(over_text, over_rect)
        
        # Wynik
        score_font = pygame.font.SysFont('consolas', 72)
        score_text = score_font.render(f'{get_text("score")}: {score}', True, WHITE)
        score_rect = score_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(score_text, score_rect)
        
        # Nazwa gracza
        name_font = pygame.font.SysFont('consolas', 36)
        name_text = name_font.render(get_player_name(), True, YELLOW)
        name_rect = name_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 70))
        screen.blit(name_text, name_rect)
        
        # Przyciski
        play_again_btn = Button(WIDTH // 2, HEIGHT // 2 + 180, 450, 70, get_text('play_again'))
        menu_btn = Button(WIDTH // 2, HEIGHT // 2 + 270, 450, 70, get_text('back_to_menu'))
        
        play_again_btn.update(mouse_pos)
        menu_btn.update(mouse_pos)
        play_again_btn.draw(screen)
        menu_btn.draw(screen)
        
        if play_again_btn.is_clicked(mouse_pos, mouse_click):
            reset_game()
            queued_music = "sounds/bgm.mp3"
            pygame.mixer.music.fadeout(1000)
            game_state = GameState.PLAYING
        
        if menu_btn.is_clicked(mouse_pos, mouse_click):
            queued_music = "sounds/menu.mp3"
            pygame.mixer.music.fadeout(1000)
            game_state = GameState.MENU
    
    pygame.display.flip()
    clock.tick(FPS)

# Zapisz ustawienia przy wyjściu
save_settings(settings)
pygame.quit()
