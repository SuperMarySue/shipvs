# Space Explorer - 2D Space Exploration Game

A cross-platform 2D space exploration game built with both JavaScript (Phaser.js/HTML5 Canvas) and Python (Tkinter).

## Game Features

- **Cross-platform**: Play on web (JavaScript) or desktop (Python)
- **3 Galaxies to explore**: Progress through increasing difficulty
- **Multiple enemy types**: Scouts, Fighters, and Bosses
- **Resource collection**: Collect ore, fuel, and energy to upgrade
- **Combat system**: Laser weapons, shield, and health system
- **State machine AI**: Enemies switch between patrol, chase, attack, and flee states
- **Particle effects**: Thruster flames, explosions, and weapon effects

## Controls

| Action | Key |
|--------|-----|
| Move Up | W / Up Arrow |
| Move Down | S / Down Arrow |
| Move Left | A / Left Arrow |
| Move Right | D / Right Arrow |
| Boost | Shift |
| Brake | Ctrl |
| Fire Weapon | Space |
| Pause | Escape |

## Running the Game

### JavaScript Version (Web)

1. Navigate to the javascript directory:
   ```bash
   cd javascript
   ```

2. Start a web server:
   ```bash
   python -m http.server 8000
   ```

3. Open your browser and visit: `http://localhost:8000`

### Python Version (Desktop)

1. Navigate to the python directory:
   ```bash
   cd python
   ```

2. Run the game:
   ```bash
   python game.py
   ```

## Game Objective

1. Explore 3 different galaxies
2. Collect 1000 units of resources in each galaxy
3. Defeat the BOSS enemy in each galaxy
4. Reach the "Unknown Border" and complete your exploration

## Project Structure

```
shipvs/
├── javascript/
│   ├── index.html          # Main HTML file
│   ├── src/
│   │   └── game.js         # Main game logic
│   └── node_modules/       # Dependencies (Phaser.js)
├── python/
│   └── game.py             # Python/Tkinter implementation
├── assets/
│   ├── images/             # Game images (placeholder)
│   └── sounds/             # Game sounds (placeholder)
└── README.md               # This file
```

## Technologies Used

### JavaScript Version
- HTML5 Canvas for rendering
- Phaser.js game framework
- CSS3 for UI styling

### Python Version
- Tkinter for GUI and rendering
- Built-in Python libraries only (no external dependencies needed)

## Development Notes

- The JavaScript version uses Canvas 2D API directly for rendering (not Phaser's rendering)
- Both versions implement the same game logic and features
- The Python version uses Tkinter's canvas for cross-platform desktop support
- Game state is managed using a state machine pattern
- Enemy AI uses behavior trees for decision making

## License

MIT License - Feel free to use and modify this game for your own projects.