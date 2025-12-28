# Architecture Guide

This document provides a comprehensive technical overview of the ASCII Fractal Mind-Meld application architecture.

## Table of Contents

1. [System Overview](#system-overview)
2. [Component Architecture](#component-architecture)
3. [Data Flow](#data-flow)
4. [Module Details](#module-details)
5. [Threading Model](#threading-model)
6. [Design Patterns](#design-patterns)
7. [Extension Points](#extension-points)

## System Overview

ASCII Fractal Mind-Meld is a real-time console application that generates fractal patterns influenced by user input behavior. The system follows a modular architecture with clear separation of concerns.

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                           │
│                    (Terminal / Console)                         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Main Application                           │
│                    (FractalMindMeld)                           │
│  ┌──────────────────┐  ┌──────────────┐  ┌─────────────────┐   │
│  │   Input Thread   │  │ Render Thread│  │  State Manager  │   │
│  └──────────────────┘  └──────────────┘  └─────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  InputTracker   │  │ ASCIIFractal   │  │ FractalPatterns │
│                 │  │   Renderer      │  │                 │
│ • Speed calc    │  │ • Frame render  │  │ • Mandelbrot    │
│ • Repeat detect │  │ • ASCII mapping │  │ • Julia         │
│ • Error count   │  │ • ANSI codes    │  │ • Burning Ship  │
└─────────────────┘  └─────────────────┘  │ • Tricorn       │
                                          │ • Custom        │
                                          └─────────────────┘
```

## Component Architecture

### Core Components

#### 1. FractalMindMeld (main.py)

The central orchestrator that coordinates all application components.

**Responsibilities:**
- Application lifecycle management
- Input processing and dispatching
- Render thread coordination
- State transitions

**Key Attributes:**
```python
class FractalMindMeld:
    tracker: InputTracker        # Monitors typing behavior
    renderer: ASCIIFractalRenderer  # Renders fractals
    state: AppState              # Current application state
    _render_thread: Thread       # Background rendering
    _stop_event: Event           # Shutdown coordination
```

#### 2. InputTracker (input_tracker.py)

Tracks and analyzes user input patterns in real-time.

**Responsibilities:**
- Keystroke recording with timestamps
- Typing speed calculation (sliding window)
- Repeated character detection
- Error tracking (backspace/delete)
- Character frequency analysis

**Metrics Computed:**
| Metric | Description | Impact on Fractal |
|--------|-------------|-------------------|
| `typing_speed` | Characters per second | Zoom level |
| `repeated_chars` | Consecutive repeats | Rotation |
| `error_count` | Backspace/delete count | Complexity |
| `total_chars` | Session total | Panning |

#### 3. ASCIIFractalRenderer (ascii_fractal.py)

Converts fractal calculations to terminal-displayable ASCII art.

**Responsibilities:**
- Screen-to-complex coordinate mapping
- Escape value to ASCII character conversion
- ANSI escape code management
- Flicker-free terminal updates

**Rendering Pipeline:**
```
Screen Coordinates → Complex Plane → Escape Calculation → ASCII Mapping → Terminal Output
     (col, row)    →   (x, y)     →     (0-max_iter)  →   (' '...'@') →    stdout
```

#### 4. FractalPatterns (fractal_patterns.py)

Mathematical implementations of various fractal algorithms.

**Pattern Hierarchy:**
```
FractalPattern (ABC)
├── MandelbrotPattern
├── JuliaPattern
├── BurningShipPattern
├── TricornPattern
└── CustomPattern
```

**Each Pattern Implements:**
- `calculate_escape(x, y, params)` - Core iteration algorithm
- `name` property - Display name
- `pattern_type` property - Enum identifier

## Data Flow

### Input Processing Flow

```
User Keystroke
     │
     ▼
┌─────────────────┐
│ _read_single_   │
│     char()      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌─────────────────┐
│ _process_input()│─────▶│ Control Command │
└────────┬────────┘      │ (q, h, r, p, 1-5)│
         │               └─────────────────┘
         ▼
┌─────────────────┐
│ InputTracker.   │
│record_keystroke()│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  InputMetrics   │
│ (speed, repeats,│
│  errors, total) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ renderer.update_│
│ from_metrics()  │
└─────────────────┘
```

### Rendering Flow

```
┌─────────────────┐
│  Render Loop    │
│  (15 FPS)       │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ For each pixel: │
│ (row, col)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ _screen_to_     │
│ complex()       │
│ → (x, y)        │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ pattern.        │
│ calculate_      │
│ escape()        │
│ → iterations    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ config.get_     │
│ palette_char()  │
│ → ASCII char    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Terminal Output │
│ (with ANSI)     │
└─────────────────┘
```

## Module Details

### input_tracker.py

**Classes:**
- `InputMetrics` - Dataclass holding computed metrics
- `InputTracker` - Base tracker with sliding window algorithm
- `SimulatedInputTracker` - Extended tracker with enhanced error detection

**Key Algorithms:**

1. **Typing Speed (Sliding Window)**
```python
def _calculate_speed(self) -> float:
    """
    Uses a deque of timestamps (max 20 entries).
    Speed = (num_timestamps - 1) / time_span
    Provides smoothed, responsive speed metric.
    """
```

2. **Repeated Character Detection**
```python
def record_keystroke(self, char):
    if char == self._last_char:
        self._repeated_count += 1
    else:
        self._repeated_count = 0
```

### fractal_patterns.py

**Classes:**
- `PatternType` - Enumeration of pattern types
- `FractalParams` - Dataclass for fractal generation parameters
- `FractalPattern` - Abstract base class for all patterns
- `PatternFactory` - Factory for creating pattern instances

**Parameter Mapping (FractalParams.apply_input_metrics):**

| Metric | Parameter | Formula |
|--------|-----------|---------|
| typing_speed | zoom | `zoom * (1 + min(speed, 10) * 0.05)` |
| repeated_chars | rotation | `rotation + (repeats * 0.1)` |
| error_count | max_iterations | `max(10, max_iter - errors * 2)` |
| total_chars | center_x/y | Sinusoidal pan based on total |

**Fractal Algorithms:**

| Pattern | Iteration Formula |
|---------|-------------------|
| Mandelbrot | z = z² + c (c = point, z₀ = 0) |
| Julia | z = z² + c (z₀ = point, c = constant) |
| Burning Ship | z = (\|Re(z)\| + i\|Im(z)\|)² + c |
| Tricorn | z = conj(z)² + c |
| Custom | z = (1-mix)z² + mix·z³ + c |

### ascii_fractal.py

**Classes:**
- `RenderConfig` - Configuration for rendering
- `ASCIIFractalRenderer` - Main rendering engine
- `TerminalUtils` - Terminal utility functions

**Coordinate Transformation:**
```python
def _screen_to_complex(self, col, row):
    # Normalize to [-1, 1]
    norm_x = (col - width/2) / (width/2)
    norm_y = (row - height/2) / (height/2)
    
    # Apply aspect ratio correction
    norm_y *= (height/width) * aspect_ratio
    
    # Apply zoom and center
    scale = 2.0 / zoom
    x = norm_x * scale + center_x
    y = norm_y * scale + center_y
    
    return x, y
```

**ANSI Escape Codes:**
| Code | Purpose |
|------|---------|
| `\033[2J` | Clear screen |
| `\033[H` | Move cursor home |
| `\033[?25l` | Hide cursor |
| `\033[?25h` | Show cursor |

### main.py

**Classes:**
- `AppState` - Enumeration of application states
- `FractalMindMeld` - Main application class

**Application States:**
```
RUNNING ──┬──▶ HELP ──▶ RUNNING
          │
          └──▶ EXITING
```

## Threading Model

The application uses a dual-thread architecture:

```
┌─────────────────────────────────────────┐
│              Main Thread                 │
│  • Input reading (blocking)              │
│  • Input processing                      │
│  • State management                      │
│  • Application lifecycle                 │
└─────────────────────────────────────────┘
                    │
                    │ Shared State (with lock)
                    │ • renderer
                    │ • tracker
                    │ • params
                    ▼
┌─────────────────────────────────────────┐
│            Render Thread                 │
│  • Continuous frame rendering            │
│  • Terminal output                       │
│  • Frame rate control (15 FPS)           │
└─────────────────────────────────────────┘
```

**Synchronization:**
- `threading.Lock` protects shared renderer state
- `threading.Event` signals shutdown
- Daemon thread for render loop (auto-terminates on main exit)

## Design Patterns

### 1. Factory Pattern (PatternFactory)
Creates fractal pattern instances based on type enumeration.

### 2. Strategy Pattern (FractalPattern hierarchy)
Each pattern implements a different escape calculation algorithm.

### 3. Observer Pattern (implicit)
Render loop observes input metrics changes.

### 4. Template Method (FractalPattern.calculate_escape)
Common structure with varying implementation.

### 5. Dataclass Pattern (InputMetrics, FractalParams, RenderConfig)
Immutable-style value objects for passing data.

## Extension Points

### Adding a New Fractal Pattern

1. Create new class extending `FractalPattern`
2. Implement `calculate_escape()`, `name`, and `pattern_type`
3. Add to `PatternType` enum
4. Register in `PatternFactory._patterns`

```python
class MyPattern(FractalPattern):
    @property
    def name(self) -> str:
        return "My Custom Pattern"
    
    @property
    def pattern_type(self) -> PatternType:
        return PatternType.MY_PATTERN
    
    def calculate_escape(self, x, y, params) -> int:
        # Your implementation
        pass
```

### Adding a New Palette

Add to `PALETTES` dictionary in `ascii_fractal.py`:

```python
PALETTES = {
    # ... existing palettes
    "my_palette": " .,;:!?#@",
}
```

### Adding New Input Metrics

1. Add field to `InputMetrics` dataclass
2. Update `InputTracker.record_keystroke()` to compute
3. Add to `InputMetrics.to_dict()` if needed for params
4. Update `FractalParams.apply_input_metrics()` for effect

### Customizing Metric-to-Parameter Mapping

Modify `FractalParams.apply_input_metrics()` to change how input affects the fractal:

```python
def apply_input_metrics(self, metrics: dict) -> 'FractalParams':
    # Customize mappings here
    new_zoom = custom_zoom_function(metrics["typing_speed"])
    # ...
```
