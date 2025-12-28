"""
ASCII Fractal Mind-Meld - Main Entry Point

This module provides the main game loop and input handling for the
interactive ASCII fractal experience. It coordinates between the
input tracker, fractal patterns, and renderer to create a dynamic
visualization that responds to user typing behavior.
"""

import sys
import time
import threading
import signal
from typing import Optional, Callable
from enum import Enum, auto

from .input_tracker import InputTracker, SimulatedInputTracker, InputMetrics
from .fractal_patterns import PatternType, PatternFactory, FractalParams
from .ascii_fractal import (
    ASCIIFractalRenderer,
    RenderConfig,
    TerminalUtils,
    PALETTES,
)


class AppState(Enum):
    """Application state enumeration."""
    RUNNING = auto()
    PAUSED = auto()
    HELP = auto()
    EXITING = auto()


class FractalMindMeld:
    """
    Main application class for ASCII Fractal Mind-Meld.
    
    Coordinates all components to create an interactive fractal
    experience that evolves based on user input patterns.
    
    The application runs two threads:
    - Main thread: Handles input and application state
    - Render thread: Continuously updates the fractal display
    
    User input affects the fractal in real-time:
    - Typing speed: Changes zoom and complexity
    - Repeated keys: Adds rotation effects
    - Errors: Simplifies the pattern
    """
    
    # Refresh rate for rendering (frames per second)
    TARGET_FPS = 15
    
    # Help text displayed when user presses 'h' or '?'
    HELP_TEXT = """
╔══════════════════════════════════════════════════════════════════╗
║              ASCII FRACTAL MIND-MELD - Controls                 ║
╠══════════════════════════════════════════════════════════════════╣
║  Just type anything! Your typing patterns shape the fractal.    ║
║                                                                  ║
║  CONTROLS:                                                       ║
║    1-5     : Switch fractal patterns                            ║
║              1=Mandelbrot 2=Julia 3=BurningShip                 ║
║              4=Tricorn 5=Custom                                  ║
║    p       : Cycle through color palettes                       ║
║    r       : Reset fractal to default state                     ║
║    h or ?  : Show/hide this help                                ║
║    q or ESC: Quit application                                   ║
║                                                                  ║
║  HOW IT WORKS:                                                  ║
║    • Fast typing → Zoom in, more detail                         ║
║    • Repeated keys → Rotation effects                           ║
║    • Typing errors → Simpler patterns                           ║
║    • Total keystrokes → Panning motion                          ║
╚══════════════════════════════════════════════════════════════════╝
    Press any key to continue...
"""
    
    def __init__(self, use_simulated_errors: bool = True):
        """
        Initialize the Mind-Meld application.
        
        Args:
            use_simulated_errors: Use enhanced error detection
        """
        # Create components
        if use_simulated_errors:
            self.tracker = SimulatedInputTracker()
        else:
            self.tracker = InputTracker()
        
        self.config = TerminalUtils.create_config_for_terminal()
        self.renderer = ASCIIFractalRenderer(config=self.config)
        
        # Application state
        self.state = AppState.RUNNING
        self._render_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._lock = threading.Lock()
        
        # Pattern cycling
        self._pattern_index = 0
        self._patterns = PatternFactory.get_available_patterns()
        
        # Palette cycling
        self._palette_names = list(PALETTES.keys())
        self._palette_index = 0
        
        # Setup signal handlers for clean exit
        self._setup_signal_handlers()
    
    def _setup_signal_handlers(self) -> None:
        """Setup handlers for clean shutdown on signals."""
        def signal_handler(sig, frame):
            self.state = AppState.EXITING
            self._stop_event.set()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def _render_loop(self) -> None:
        """
        Continuous rendering loop running in separate thread.
        
        Updates the display at TARGET_FPS while the application runs.
        """
        frame_time = 1.0 / self.TARGET_FPS
        
        while not self._stop_event.is_set():
            start_time = time.time()
            
            if self.state == AppState.RUNNING:
                with self._lock:
                    try:
                        self.renderer.render_to_terminal(show_metrics=True)
                        # Add status bar
                        status = self.renderer.get_status_bar()
                        sys.stdout.write(f"\n{status}")
                        sys.stdout.flush()
                    except Exception:
                        pass  # Ignore rendering errors
            
            # Maintain target frame rate
            elapsed = time.time() - start_time
            sleep_time = frame_time - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def _process_input(self, char: str) -> None:
        """
        Process a single input character.
        
        Handles both control commands and regular typing.
        
        Args:
            char: Character received from user input
        """
        # Control commands
        if char == 'q' or char == '\x1b':  # q or ESC
            self.state = AppState.EXITING
            self._stop_event.set()
            return
        
        if char == 'h' or char == '?':
            self._show_help()
            return
        
        if char == 'r':
            self._reset_fractal()
            return
        
        if char == 'p':
            self._cycle_palette()
            return
        
        # Pattern switching (1-5)
        if char in '12345':
            pattern_idx = int(char) - 1
            if pattern_idx < len(self._patterns):
                self._switch_pattern(pattern_idx)
            return
        
        # Regular typing - track and update fractal
        with self._lock:
            metrics = self.tracker.record_keystroke(char)
            self.renderer.update_from_metrics(metrics)
    
    def _switch_pattern(self, index: int) -> None:
        """
        Switch to a different fractal pattern.
        
        Args:
            index: Index into pattern list
        """
        self._pattern_index = index
        pattern_type = self._patterns[index]
        with self._lock:
            self.renderer.set_pattern_by_type(pattern_type)
    
    def _cycle_palette(self) -> None:
        """Cycle to the next color palette."""
        self._palette_index = (self._palette_index + 1) % len(self._palette_names)
        palette_name = self._palette_names[self._palette_index]
        with self._lock:
            self.renderer.set_palette(palette_name)
    
    def _reset_fractal(self) -> None:
        """Reset fractal and tracker to initial state."""
        with self._lock:
            self.tracker.reset()
            self.renderer.reset()
    
    def _show_help(self) -> None:
        """Display help screen."""
        self.state = AppState.HELP
        self.renderer.clear_screen()
        print(self.HELP_TEXT)
        
        # Wait for any key to continue
        self._read_single_char()
        
        self.state = AppState.RUNNING
        self.renderer.clear_screen()
    
    def _read_single_char(self) -> str:
        """
        Read a single character from input.
        
        Platform-independent implementation.
        
        Returns:
            str: Single character read
        """
        try:
            # Try Windows-specific approach first
            import msvcrt
            return msvcrt.getch().decode('utf-8', errors='ignore')
        except ImportError:
            # Unix/Linux approach
            import tty
            import termios
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                char = sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            return char
    
    def run(self) -> None:
        """
        Main entry point - start the application.
        
        Sets up terminal, starts render thread, and enters input loop.
        """
        # Initial setup
        self.renderer.clear_screen()
        self.renderer.hide_cursor()
        
        try:
            # Start render thread
            self._render_thread = threading.Thread(target=self._render_loop)
            self._render_thread.daemon = True
            self._render_thread.start()
            
            # Main input loop
            while self.state != AppState.EXITING:
                try:
                    char = self._read_single_char()
                    if char:
                        self._process_input(char)
                except Exception:
                    pass  # Ignore input errors
        
        finally:
            # Cleanup
            self._stop_event.set()
            if self._render_thread:
                self._render_thread.join(timeout=1.0)
            self.renderer.show_cursor()
            self.renderer.clear_screen()
            print("Thanks for using ASCII Fractal Mind-Meld!")


def create_demo_renderer() -> ASCIIFractalRenderer:
    """
    Create a renderer for demo/testing purposes.
    
    Returns:
        ASCIIFractalRenderer: Configured renderer
    """
    config = RenderConfig(width=60, height=20)
    return ASCIIFractalRenderer(config=config)


def run_demo() -> None:
    """
    Run a non-interactive demo of the fractal renderer.
    
    Useful for testing and showcasing without requiring input.
    """
    renderer = create_demo_renderer()
    
    print("ASCII Fractal Mind-Meld - Demo Mode")
    print("=" * 40)
    
    # Demo each pattern
    for pattern_type in PatternFactory.get_available_patterns():
        renderer.set_pattern_by_type(pattern_type)
        print(f"\n{renderer.pattern.name}:")
        print(renderer.render_frame())
        time.sleep(0.5)


def main() -> None:
    """Main entry point for the application."""
    print("Starting ASCII Fractal Mind-Meld...")
    print("Press 'h' for help, 'q' to quit")
    time.sleep(1)
    
    app = FractalMindMeld()
    app.run()


if __name__ == "__main__":
    main()
