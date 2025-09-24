# Hangman Game

A simple Hangman game built with Python and Pygame.

## Features
- Play classic Hangman with a graphical interface
- Help popup and instructions screen
- Standalone executable for easy distribution

## How to Run

### From Source
1. Install Python 3.x
2. Install dependencies:
   ```bash
   pip install pygame
   ```
3. Run the game:
   ```bash
   python pygameHANGMAN.py
   ```

### Standalone Executable (Linux)
1. Go to the `dist` folder:
   ```bash
   cd dist
   ```
2. If you downloaded the executable from GitHub, make it runnable:
   ```bash
   chmod +x pygameHANGMAN
   ```
3. Run the game:
   ```bash
   ./pygameHANGMAN
   ```

## Building the Executable
1. Make sure you have Python and pip installed.
2. Create a virtual environment and activate it:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install pygame pyinstaller
   ```
4. Build the executable:
   ```bash
   pyinstaller --onefile pygameHANGMAN.py
   ```

## License
MIT License. See LICENSE file for details.
