import pygame
import os, sys

def resource_path(rel_path):
    """Get absolute path to resource (works for dev and PyInstaller exe)"""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, rel_path)

# --- Initialization ---
pygame.init()
pygame.font.init()

# --- Screen Setup ---
SCREEN_WIDTH = 900
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Hangman!")

# --- Colors ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

# --- Fonts ---
FONT = pygame.font.Font(None, 62)

# --- Gallows Geometry ---
FOUNDATION = pygame.Rect((60, 650, 300, 10))
POLE = pygame.Rect((110, 250, 10, 400))
SHAFT = pygame.Rect((110, 250, 150, 10))
ROPE = pygame.Rect((260, 250, 10, 50))

# --- UI Elements ---
input_word = "Input Secret Word Here:"
input_box = pygame.Rect((60, 70, 660, 70))
reset_button = pygame.Rect((130, 680, 160, 60))
label = "RESET"

# --- Game State ---
show_start_screen = True
run = True
game_over = False
submitted = False
reset = False
reset_active = False
active = False
text = ""
MAX_CHAR = 18

# --- Guessing State ---
guessed_letters = set()
wrong_letters = []

# --- Timer ---
TIMER_START = 13  # seconds
guess_timer = TIMER_START
last_timer_tick = pygame.time.get_ticks()
timer_active = False

# --- Clock ---
clock = pygame.time.Clock()



def draw_gallows_and_hangman(screen, BLACK, FOUNDATION, POLE, SHAFT, ROPE):
    """Draws the gallows structure."""
    pygame.draw.rect(screen, BLACK, FOUNDATION)
    pygame.draw.rect(screen, BLACK, POLE)
    pygame.draw.rect(screen, BLACK, SHAFT)
    pygame.draw.rect(screen, BLACK, ROPE)

# --- Hangman Drawing Functions ---
def draw_head(screen, BLACK):
    pygame.draw.circle(screen, BLACK, (265, 340), 40, 5)

def draw_body(screen, BLACK):
    pygame.draw.line(screen, BLACK, (264, 380), (264, 560), 5)

def draw_left_arm(screen, BLACK):
    pygame.draw.line(screen, BLACK, (265, 400), (210, 450), 5)

def draw_right_arm(screen, BLACK):
    pygame.draw.line(screen, BLACK, (265, 400), (310, 450), 5)

def draw_left_leg(screen, BLACK):
    pygame.draw.line(screen, BLACK, (265, 559), (210, 610), 5)

def draw_right_leg(screen, BLACK):
    pygame.draw.line(screen, BLACK, (265, 559), (310, 610), 5)

hangman_parts = [
    draw_head,
    draw_body,
    draw_left_arm,
    draw_right_arm,
    draw_left_leg,
    draw_right_leg
]

def draw_word_input(screen, FONT, BLACK, input_box, input_word, text, active, submitted, guessed_letters, wrong_letters):
    """Draws the input box and the current state of the guessed word."""
    start_x = input_box.x + 10
    y = input_box.y + 10
    spacing = 34

    if not submitted:
        # Show character limit warning if at limit
        if len(text) == MAX_CHAR:
            limit_font = pygame.font.Font(None, 40)
            limit_label = limit_font.render("Character limit reached", True, (200, 0, 0))
            limit_x = input_box.x + (input_box.width // 2) - (limit_label.get_width() // 2)
            limit_y = input_box.y - 30
            screen.blit(limit_label, (limit_x, limit_y))
        # Show input box for secret word before game starts
        input_wordlabel = FONT.render(input_word, True, BLACK)
        screen.blit(input_wordlabel, (input_box.x + 10, input_box.y + 10))
        pygame.draw.rect(screen, BLACK, input_box, 2)
        # Mask the input with '*' characters
        masked_text = '*' * len(text)
        txt_surface = FONT.render(masked_text, True, BLACK)
        text_surface = txt_surface.get_rect(center=input_box.center)
        screen.blit(txt_surface, text_surface)
    else:
        # Show wrong guesses and display the word with guessed letters/underscores
        wrong_text = ", ".join(wrong_letters[:6])
        wrong_label = FONT.render(f"Wrong: {wrong_text}", True, BLACK)
        screen.blit(wrong_label, (320, 685))
        for secret_letter in text:
            # Show guessed letter or underscore
            if secret_letter == " ":
                start_x += spacing  # skip a space
            else:
                if secret_letter.upper() in [guessed_letter.upper() for guessed_letter in guessed_letters]:
                    guess = FONT.render(secret_letter, True, BLACK)
                    screen.blit(guess, (start_x, y))
                    start_x += guess.get_width() + 10  # add letter width + small gap
                else:
                    underscore = FONT.render("_", True, BLACK)
                    screen.blit(underscore, (start_x, y))
                    start_x += underscore.get_width() + 10  # add underscore width + small gap


# --- Main Game Loop ---
while run:
    # --- Show Start Screen ---
    if show_start_screen:
        screen.fill(WHITE)
        box_width, box_height = 650, 350
        box_x = (SCREEN_WIDTH - box_width) // 2
        box_y = (SCREEN_HEIGHT - box_height) // 2

        # Warning message
        warning_font = pygame.font.Font(None, 44)
        warning_text = "READ INSTRUCTIONS CAREFULLY BEFORE PLAYING"
        warning_surf = warning_font.render(warning_text, True, (200, 0, 0))
        warning_x = (SCREEN_WIDTH - warning_surf.get_width()) // 2
        warning_y = box_y - 50
        screen.blit(warning_surf, (warning_x, warning_y))

        # Instructions box
        pygame.draw.rect(screen, WHITE, (box_x, box_y, box_width, box_height), border_radius=18)
        pygame.draw.rect(screen, BLACK, (box_x, box_y, box_width, box_height), 2, border_radius=18)

        # Instructions text
        instructions = [
            "WELCOME TO HANGMAN!",
            "",
            "How to play:",
            "- Enter a secret word.",
            "- Guess letters one by one.",
            "- Each wrong guess draws a hangman part.",
            "- 6 wrong guesses = game over.",
            "- Guess all letters to win!",
            "- Click RESET to play again.",
            "- Time is limited for each guess.",
            "",
            "Click anywhere to begin."
        ]
        font = pygame.font.Font(None, 40)
        for i, line in enumerate(instructions):
            text_surf = font.render(line, True, BLACK)
            screen.blit(text_surf, (box_x + 40, box_y + 15 + i * 32))
        pygame.display.flip()

        # Wait for click to continue
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                show_start_screen = False
        continue

    # --- Main Game Drawing ---
    screen.fill(WHITE)

    # Draw reset button
    label_reset = FONT.render(label, True, BLACK)
    resettext_rect = label_reset.get_rect(center=reset_button.center)
    screen.blit(label_reset, resettext_rect)
    pygame.draw.rect(screen, BLACK, reset_button, 2)

    # Draw gallows
    draw_gallows_and_hangman(screen, BLACK, FOUNDATION, POLE, SHAFT, ROPE)

    # Draw hangman parts for each wrong guess
    for i in range(len(wrong_letters)):
        if i < len(hangman_parts):
            hangman_parts[i](screen, BLACK)

    # --- Timer Logic ---
    if submitted and not game_over:
        timer_active = True
        now = pygame.time.get_ticks()
        elapsed = (now - last_timer_tick) / 1000.0
        guess_timer -= elapsed
        last_timer_tick = now
        if guess_timer <= 0:
            # Timer ran out, add a mistake and reset timer
            if len(wrong_letters) < len(hangman_parts):
                wrong_letters.append('*')
            guess_timer = TIMER_START
    else:
        timer_active = False
        guess_timer = TIMER_START
        last_timer_tick = pygame.time.get_ticks()

    # Draw timer
    if submitted and not game_over:
        timer_font = pygame.font.Font(None, 54)
        timer_color = (200, 0, 0) if guess_timer <= 3 else (0, 0, 0)
        timer_label = timer_font.render(f"Time: {int(guess_timer)}", True, timer_color)
        screen.blit(timer_label, (710, 30))

    # --- Event Handling ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            # Reset button
            if reset_button.collidepoint(event.pos):
                reset = True
                active = False
                submitted = False
                text = ""
                input_word = "Input Secret Word Here:"
                guessed_letters.clear()
                wrong_letters.clear()
                game_over = False
            # Input box
            elif input_box.collidepoint(event.pos) and not game_over:
                active = True
                input_word = ""
            else:
                active = False

        # Keyboard input (only if game not over)
        if not game_over:
            if event.type == pygame.KEYDOWN and active and not submitted:
                # Secret word input
                if event.key == pygame.K_RETURN:
                    submitted = True
                    active = False
                    guess_timer = TIMER_START
                    last_timer_tick = pygame.time.get_ticks()
                elif event.key == pygame.K_BACKSPACE:
                    text = text[:-1]
                else:
                    if len(text) < MAX_CHAR and (event.unicode.isalpha() or event.unicode == " "):
                        text += event.unicode

            if event.type == pygame.KEYDOWN and submitted:
                # Letter guessing
                guessed_letter = event.unicode
                if guessed_letter.isalpha():
                    # Check if letter was already guessed (correct or wrong)
                    already_guessed = (
                        guessed_letter.lower() in [g.lower() for g in guessed_letters] or
                        guessed_letter.upper() in [w.upper() for w in wrong_letters]
                    )
                    if not already_guessed:
                        if guessed_letter.lower() in [secret_letter.lower() for secret_letter in text if secret_letter.isalpha()]:
                            guessed_letters.add(guessed_letter)
                            guess_timer = TIMER_START
                            last_timer_tick = pygame.time.get_ticks()
                        else:
                            if len(wrong_letters) < len(hangman_parts):
                                wrong_letters.append(guessed_letter)
                                guess_timer = TIMER_START
                                last_timer_tick = pygame.time.get_ticks()

    # --- Win/Lose Logic ---
    if submitted:
        secret_letters = set(secret_letter.lower() for secret_letter in text if secret_letter.isalpha())
        guessed_letters_lower = set(guessed_letter.lower() for guessed_letter in guessed_letters)
        label_x = 450
        label_y = 450
        if secret_letters.issubset(guessed_letters_lower):
            win_label = FONT.render("You Win!", True, (0, 128, 0))
            screen.blit(win_label, (label_x, label_y - win_label.get_height() // 2))
            game_over = True
        elif len(wrong_letters) >= len(hangman_parts):
            lose_label = FONT.render("You Lose!", True, (255, 0, 0))
            screen.blit(lose_label, (label_x, label_y - lose_label.get_height() // 2))
            reveal_label = FONT.render(f"The secret word was: {text}", True, (128, 0, 0))
            screen.blit(reveal_label, (40, input_box.y + input_box.height + 20))
            game_over = True

    # Draw word and wrong guesses
    draw_word_input(screen, FONT, BLACK, input_box, input_word, text, active, submitted, guessed_letters, wrong_letters)

    pygame.display.flip()
    clock.tick(30)

# --- Quit Pygame ---
pygame.quit()
