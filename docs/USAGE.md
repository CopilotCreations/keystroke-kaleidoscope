# Usage Guide

This comprehensive guide covers all aspects of using ASCII Fractal Mind-Meld.

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Command Line Options](#command-line-options)
4. [Interactive Controls](#interactive-controls)
5. [Understanding the Display](#understanding-the-display)
6. [Fractal Patterns](#fractal-patterns)
7. [Color Palettes](#color-palettes)
8. [How Input Affects Fractals](#how-input-affects-fractals)
9. [Tips and Tricks](#tips-and-tricks)
10. [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites

- **Python 3.9+**: Download from [python.org](https://www.python.org/downloads/)
- **Terminal**: Any terminal supporting ANSI escape codes
  - Windows: Windows Terminal, PowerShell, cmd.exe
  - macOS: Terminal.app, iTerm2
  - Linux: Any terminal emulator

### Step-by-Step Installation

```bash
# 1. Clone or download the repository
git clone https://github.com/agorevski/CopilotCreations.git

# 2. Navigate to the project directory
cd CopilotCreations/projects/keystroke-kaleidoscope

# 3. (Optional) Create a virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt
```

### Verifying Installation

```bash
# Run tests to verify everything works
pytest tests/ -v

# Try demo mode
python run.py --demo
```

## Quick Start

### Starting the Application

```bash
python run.py
```

Upon launch, you'll see:
1. A fractal pattern filling most of the terminal
2. Metrics display at the bottom (speed, repeats, errors)
3. Status bar with pattern name and settings

### Your First Interaction

1. **Just start typing!** Any keys you press will affect the fractal
2. Press `h` to see the help screen
3. Press `1-5` to switch between different fractal patterns
4. Press `q` to quit when done

## Command Line Options

```bash
python run.py [OPTIONS]
```

### Available Options

| Option | Description | Default |
|--------|-------------|---------|
| `--demo` | Run non-interactive demo mode | Off |
| `--pattern N` | Start with pattern N (1-5) | 1 |
| `--no-simulated-errors` | Disable enhanced error detection | Off |
| `--width N` | Override terminal width | Auto-detect |
| `--height N` | Override terminal height | Auto-detect |
| `--help` | Show help message | - |

### Examples

```bash
# Start with Julia set pattern
python run.py --pattern 2

# Run in demo mode to see all patterns
python run.py --demo

# Use specific terminal dimensions
python run.py --width 100 --height 40

# Disable simulated error detection
python run.py --no-simulated-errors
```

## Interactive Controls

### Keyboard Commands

| Key | Action | Notes |
|-----|--------|-------|
| `q` | Quit application | Also: ESC key |
| `h` | Show help screen | Also: `?` key |
| `r` | Reset fractal | Returns to default state |
| `p` | Change palette | Cycles through available palettes |
| `1` | Mandelbrot Set | Classic fractal |
| `2` | Julia Set | Related to Mandelbrot |
| `3` | Burning Ship | Ship-shaped patterns |
| `4` | Tricorn | Three-cornered fractal |
| `5` | Custom | Unique blended pattern |

### Regular Typing

Any key not listed above is treated as regular input that affects the fractal:

- Letters, numbers, symbols all work
- Typing speed influences zoom
- Repeated keys cause rotation
- The more you type, the more the view pans

## Understanding the Display

### Screen Layout

```
┌─────────────────────────────────────────────────────┐
│                                                     │
│                  Fractal Display                    │
│               (ASCII characters)                    │
│                                                     │
├─────────────────────────────────────────────────────┤
│ Speed: 3.5 cps | Repeats: 0 | Errors: 1 | Total: 42│
│ Pattern: Mandelbrot Set | Iterations: 50 | Zoom: 1.2│
└─────────────────────────────────────────────────────┘
```

### Metrics Explained

| Metric | Meaning | Range |
|--------|---------|-------|
| **Speed** | Typing rate (chars/second) | 0.0 - 20.0+ |
| **Repeats** | Consecutive same keys | 0 - ∞ |
| **Errors** | Detected typing errors | 0 - ∞ |
| **Total** | Total keystrokes | 0 - ∞ |
| **Zoom** | Current zoom level | 0.5 - 100.0 |
| **Iterations** | Fractal detail level | 10 - 50 |

### ASCII Characters

The fractal uses ASCII characters to represent intensity:

- **Sparse characters** (` `, `.`, `:`) = Points that "escape" quickly
- **Dense characters** (`#`, `%`, `@`) = Points that escape slowly or never

## Fractal Patterns

### 1. Mandelbrot Set (Press `1`)

The most famous fractal, featuring the distinctive "snowman" shape.

**Mathematical Formula:** z = z² + c

**Best For:** Classic fractal exploration, recognizable patterns

### 2. Julia Set (Press `2`)

Related to Mandelbrot but uses a fixed constant, producing varied connected shapes.

**Mathematical Formula:** z = z² + c (where c is constant)

**Best For:** Swirling, flowing patterns

### 3. Burning Ship (Press `3`)

Uses absolute values in the iteration, creating ship-like appearances.

**Mathematical Formula:** z = (|Re(z)| + i|Im(z)|)² + c

**Best For:** Asymmetric, dramatic patterns

### 4. Tricorn (Press `4`)

Uses complex conjugate, producing three-cornered shapes.

**Mathematical Formula:** z = conj(z)² + c

**Best For:** Angular, geometric patterns

### 5. Custom Mind-Meld (Press `5`)

Unique pattern blending quadratic and cubic terms with rotation effects.

**Mathematical Formula:** z = (1-mix)z² + mix·z³ + c

**Best For:** Experimental, evolving patterns

## Color Palettes

Cycle through palettes with `p`:

| Name | Characters | Style |
|------|------------|-------|
| default | ` .:-=+*#%@` | Balanced visibility |
| dense | Long ASCII gradient | High detail |
| simple | ` .oO@` | Minimal |
| blocks | ` ░▒▓█` | Block graphics |
| binary | ` █` | High contrast |
| dots | ` ·•●` | Dot pattern |
| matrix | ` 01` | Digital style |

## How Input Affects Fractals

### Typing Speed → Zoom

| Speed (cps) | Zoom Effect |
|-------------|-------------|
| 0-2 | Minimal zoom |
| 2-5 | Moderate zoom in |
| 5-10 | Significant zoom |
| 10+ | Maximum zoom effect |

**Tip:** Type quickly in bursts to zoom into interesting areas!

### Repeated Keys → Rotation

Each consecutive repeated key adds rotation:

- 1 repeat = 0.1 radians
- 5 repeats = 0.5 radians
- 10 repeats = 1.0 radian

**Tip:** Hold a key for spiral effects!

### Errors → Simplicity

Detected errors reduce iteration depth:

- More errors = Simpler, less detailed patterns
- Minimum of 10 iterations maintained

**What counts as errors:**
- Backspace/Delete keys
- Very fast typing (>15 cps) - may indicate key mashing
- Rapid key repetition (>3 consecutive)

### Total Keystrokes → Panning

Your total session keystrokes create a slow panning effect:

- View slowly drifts based on sinusoidal function
- Creates evolving exploration of the fractal
- Reset with `r` to return to center

## Tips and Tricks

### Getting the Best Visuals

1. **Maximize your terminal** for more detail
2. **Use monospace fonts** for proper character alignment
3. **Adjust font size** - smaller fonts = more resolution

### Exploration Techniques

1. **Speed zoom**: Type quickly to zoom into interesting areas
2. **Spiral dive**: Hold a key to rotate while typing occasionally
3. **Reset and retry**: Press `r` to start fresh exploration
4. **Pattern hop**: Try the same typing style on different patterns

### Performance Tips

1. **Reduce terminal size** if rendering is slow
2. **Close other applications** for smoother rendering
3. **Use simpler palettes** (binary, simple) for fastest rendering

## Troubleshooting

### Common Issues

#### Flickering Display

**Cause:** Terminal doesn't fully support ANSI codes

**Solutions:**
- Use Windows Terminal instead of legacy cmd.exe
- Try a different terminal emulator
- Reduce terminal size

#### Characters Don't Align

**Cause:** Non-monospace font

**Solution:** Switch to a monospace font (Consolas, Courier New, etc.)

#### No Response to Input

**Cause:** Input not being captured

**Solutions:**
- Click in the terminal window to focus it
- Try running with administrator privileges
- Check if another program is capturing input

#### Application Crashes on Start

**Cause:** Missing dependencies or Python version

**Solutions:**
```bash
# Verify Python version
python --version  # Should be 3.9+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Run with verbose errors
python -c "from src.main import main; main()"
```

#### Fractal Looks Wrong

**Cause:** Terminal aspect ratio issues

**Solutions:**
- Adjust terminal window proportions
- Use `--width` and `--height` to override dimensions
- Try different terminals

### Getting Help

If you encounter issues not covered here:

1. Check the [GitHub Issues](https://github.com/agorevski/CopilotCreations/issues)
2. Run tests to verify installation: `pytest tests/ -v`
3. Create a new issue with:
   - Python version
   - Operating system
   - Terminal application
   - Error message or description
