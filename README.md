# ASCII Fractal Mind-Meld

[![CI](https://github.com/agorevski/CopilotCreations/actions/workflows/ci.yml/badge.svg)](https://github.com/agorevski/CopilotCreations/actions/workflows/ci.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An interactive console-based fractal generator that creates mind-bending ASCII art patterns that evolve dynamically based on your typing behavior.

![ASCII Fractal Demo](docs/demo.gif)

## ✨ Features

- **Real-time Fractal Generation**: Watch fractals evolve as you type
- **Input-Driven Evolution**: Your typing speed, repeated keys, and errors shape the fractal
- **Multiple Patterns**: Mandelbrot, Julia, Burning Ship, Tricorn, and custom patterns
- **Customizable Palettes**: Multiple ASCII character palettes for different visual effects
- **Flicker-free Display**: Smooth rendering using ANSI escape codes
- **Cross-platform**: Works on Windows, macOS, and Linux

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- Terminal with ANSI escape code support

### Installation

```bash
# Clone the repository
git clone https://github.com/agorevski/CopilotCreations.git
cd CopilotCreations/projects/keystroke-kaleidoscope

# Install dependencies
pip install -r requirements.txt

# Run the application
python run.py
```

### Basic Usage

```bash
# Start interactive mode
python run.py

# Run demo mode (non-interactive)
python run.py --demo

# Start with a specific pattern
python run.py --pattern 2  # Julia set

# Show help
python run.py --help
```

## 🎮 Controls

| Key | Action |
|-----|--------|
| `1-5` | Switch fractal patterns |
| `p` | Cycle through color palettes |
| `r` | Reset fractal to default |
| `h` or `?` | Show help screen |
| `q` or `ESC` | Quit application |
| Any other key | Type to influence the fractal! |

## 🔢 Fractal Patterns

1. **Mandelbrot Set** - The classic fractal, defined by z = z² + c
2. **Julia Set** - Related to Mandelbrot, with a fixed c constant
3. **Burning Ship** - Creates distinctive ship-like patterns
4. **Tricorn (Mandelbar)** - Three-cornered fractal variation
5. **Custom** - Unique pattern that blends quadratic and cubic terms

## 🎨 How Input Affects the Fractal

Your typing patterns directly influence the fractal visualization:

| Input Behavior | Fractal Effect |
|---------------|----------------|
| **Fast typing** | Increased zoom and detail |
| **Repeated keys** | Rotation and spiral effects |
| **Typing errors** | Simplified, less complex patterns |
| **Total keystrokes** | Slow panning motion |

## 📁 Project Structure

```
keystroke-kaleidoscope/
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
├── .env.example             # Example environment file
├── .gitignore               # Git ignore patterns
├── README.md                # This file
│
├── .github/workflows/       # CI/CD configuration
│   └── ci.yml              # GitHub Actions workflow
│
├── src/                     # Source code
│   ├── __init__.py         # Package initialization
│   ├── ascii_fractal.py    # Fractal renderer
│   ├── input_tracker.py    # Input behavior tracking
│   ├── fractal_patterns.py # Fractal algorithms
│   └── main.py             # Main application logic
│
├── tests/                   # Test suite
│   ├── __init__.py
│   ├── test_ascii_fractal.py
│   ├── test_fractal_patterns.py
│   ├── test_input_tracker.py
│   └── test_main.py
│
└── docs/                    # Documentation
    ├── ARCHITECTURE.md     # Technical architecture
    ├── USAGE.md            # Detailed usage guide
    └── SUGGESTIONS.md      # Future improvements
```

## 🧪 Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage report
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_fractal_patterns.py -v
```

## 📖 Documentation

- [Architecture Guide](docs/ARCHITECTURE.md) - Technical design and implementation details
- [Usage Guide](docs/USAGE.md) - Comprehensive usage instructions
- [Suggestions](docs/SUGGESTIONS.md) - Ideas for future improvements

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by the mathematical beauty of fractals
- Built with Python's standard library for maximum compatibility
- ASCII art tradition in computing history
