"""
ASCII Fractal Generator and Rendering Engine

This module provides the core fractal rendering functionality, converting
mathematical fractal calculations into ASCII art suitable for terminal display.
It supports ANSI escape codes for flicker-free updates and provides multiple
character palettes for different visual effects.
"""

import math
import os
import sys
from dataclasses import dataclass
from typing import List, Optional, Tuple

from .fractal_patterns import (
    FractalPattern,
    FractalParams,
    PatternType,
    PatternFactory,
    MandelbrotPattern,
)
from .input_tracker import InputMetrics


@dataclass
class RenderConfig:
    """
    Configuration for ASCII fractal rendering.
    
    Attributes:
        width: Console width in characters
        height: Console height in characters
        aspect_ratio: Character aspect ratio correction (height/width of char)
        palette: ASCII character palette from low to high intensity
    """
    width: int = 80
    height: int = 24
    aspect_ratio: float = 2.0  # Console chars are ~2x taller than wide
    palette: str = " .:-=+*#%@"

    def get_palette_char(self, intensity: float) -> str:
        """
        Map intensity value (0-1) to palette character.
        
        Lower intensity (points that escape quickly) map to sparse
        characters, while higher intensity (slower escape or set
        membership) map to dense characters.
        
        Args:
            intensity: Value from 0.0 to 1.0
            
        Returns:
            str: Single character from palette
        """
        index = int(intensity * (len(self.palette) - 1))
        index = max(0, min(index, len(self.palette) - 1))
        return self.palette[index]


# Predefined palettes for different visual effects
PALETTES = {
    "default": " .:-=+*#%@",
    "dense": " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$",
    "simple": " .oO@",
    "blocks": " ░▒▓█",
    "binary": " █",
    "dots": " ·•●",
    "matrix": " 01",
}


class ASCIIFractalRenderer:
    """
    Renders fractal patterns as ASCII art in the terminal.
    
    This renderer converts complex plane coordinates to screen coordinates,
    applies fractal calculations, and maps the results to ASCII characters.
    It supports ANSI escape codes for smooth updates without flicker.
    
    The renderer maintains state about the current view and can be
    dynamically updated based on user input metrics.
    """
    
    # ANSI escape codes for terminal control
    CLEAR_SCREEN = "\033[2J"
    MOVE_HOME = "\033[H"
    HIDE_CURSOR = "\033[?25l"
    SHOW_CURSOR = "\033[?25h"
    
    def __init__(
        self,
        config: Optional[RenderConfig] = None,
        pattern: Optional[FractalPattern] = None,
    ):
        """
        Initialize the ASCII fractal renderer.
        
        Args:
            config: Rendering configuration (uses defaults if None)
            pattern: Initial fractal pattern (defaults to Mandelbrot)
        """
        self.config = config or RenderConfig()
        self.pattern = pattern or MandelbrotPattern()
        self.params = FractalParams()
        self._frame_buffer: List[str] = []
        self._last_metrics: Optional[InputMetrics] = None
    
    def set_pattern(self, pattern: FractalPattern) -> None:
        """
        Change the active fractal pattern.
        
        Args:
            pattern: New pattern to use for rendering
        """
        self.pattern = pattern
    
    def set_pattern_by_type(self, pattern_type: PatternType) -> None:
        """
        Change pattern by type enumeration.
        
        Args:
            pattern_type: Type of pattern to switch to
        """
        self.pattern = PatternFactory.create(pattern_type)
    
    def set_params(self, params: FractalParams) -> None:
        """
        Update fractal generation parameters.
        
        Args:
            params: New parameters to use
        """
        self.params = params
    
    def set_palette(self, palette_name: str) -> None:
        """
        Change the ASCII character palette.
        
        Args:
            palette_name: Name of palette from PALETTES dict
        """
        if palette_name in PALETTES:
            self.config.palette = PALETTES[palette_name]
    
    def update_from_metrics(self, metrics: InputMetrics) -> None:
        """
        Update rendering parameters based on input metrics.
        
        This is the core of the "mind-meld" functionality - input
        behavior directly influences how the fractal appears.
        
        Args:
            metrics: Current input metrics from tracker
        """
        self._last_metrics = metrics
        self.params = self.params.apply_input_metrics(metrics.to_dict())
    
    def render_frame(self) -> str:
        """
        Render a single frame of the fractal.
        
        Converts the current fractal state to an ASCII art string
        suitable for terminal display.
        
        Returns:
            str: Complete frame as a string with newlines
        """
        lines = []
        
        for row in range(self.config.height):
            line_chars = []
            for col in range(self.config.width):
                # Convert screen coordinates to complex plane coordinates
                x, y = self._screen_to_complex(col, row)
                
                # Calculate escape value using current pattern
                escape = self.pattern.calculate_escape(x, y, self.params)
                
                # Map escape value to intensity (0-1)
                intensity = escape / self.params.max_iterations
                
                # Convert intensity to ASCII character
                char = self.config.get_palette_char(intensity)
                line_chars.append(char)
            
            lines.append("".join(line_chars))
        
        self._frame_buffer = lines
        return "\n".join(lines)
    
    def _screen_to_complex(self, col: int, row: int) -> Tuple[float, float]:
        """
        Convert screen coordinates to complex plane coordinates.
        
        Takes into account zoom level, center position, and character
        aspect ratio to properly map screen pixels to the complex plane.
        
        Args:
            col: Column (x) position on screen
            row: Row (y) position on screen
            
        Returns:
            Tuple[float, float]: (x, y) coordinates in complex plane
        """
        # Normalize screen coordinates to -1 to 1 range
        norm_x = (col - self.config.width / 2) / (self.config.width / 2)
        norm_y = (row - self.config.height / 2) / (self.config.height / 2)
        
        # Apply aspect ratio correction
        norm_y *= self.config.height / self.config.width * self.config.aspect_ratio
        
        # Apply zoom and center
        scale = 2.0 / self.params.zoom
        x = norm_x * scale + self.params.center_x
        y = norm_y * scale + self.params.center_y
        
        return x, y
    
    def render_to_terminal(self, show_metrics: bool = True) -> None:
        """
        Render frame directly to terminal with ANSI codes.
        
        Uses escape codes to update in place without flickering.
        Optionally displays current metrics at the bottom.
        
        Args:
            show_metrics: Whether to display input metrics
        """
        # Build output with ANSI positioning
        output = [self.MOVE_HOME]
        output.append(self.render_frame())
        
        if show_metrics and self._last_metrics:
            metrics_line = self._format_metrics_line()
            output.append("\n" + metrics_line)
        
        # Write everything at once for smooth update
        sys.stdout.write("".join(output))
        sys.stdout.flush()
    
    def _format_metrics_line(self) -> str:
        """
        Format metrics for display at bottom of screen.
        
        Returns:
            str: Formatted metrics string
        """
        if not self._last_metrics:
            return ""
        
        m = self._last_metrics
        return (
            f"Speed: {m.typing_speed:.1f} cps | "
            f"Repeats: {m.repeated_chars} | "
            f"Errors: {m.error_count} | "
            f"Total: {m.total_chars} | "
            f"Zoom: {self.params.zoom:.2f}x"
        )
    
    def get_status_bar(self) -> str:
        """
        Get formatted status bar with pattern and param info.
        
        Returns:
            str: Status bar string
        """
        return (
            f"Pattern: {self.pattern.name} | "
            f"Iterations: {self.params.max_iterations} | "
            f"Center: ({self.params.center_x:.3f}, {self.params.center_y:.3f})"
        )
    
    def clear_screen(self) -> None:
        """Clear the terminal screen."""
        sys.stdout.write(self.CLEAR_SCREEN + self.MOVE_HOME)
        sys.stdout.flush()
    
    def hide_cursor(self) -> None:
        """Hide the terminal cursor for cleaner rendering."""
        sys.stdout.write(self.HIDE_CURSOR)
        sys.stdout.flush()
    
    def show_cursor(self) -> None:
        """Show the terminal cursor."""
        sys.stdout.write(self.SHOW_CURSOR)
        sys.stdout.flush()
    
    def reset(self) -> None:
        """Reset renderer to default state."""
        self.params = FractalParams()
        self._last_metrics = None
        self._frame_buffer = []


class TerminalUtils:
    """
    Utility functions for terminal operations.
    """
    
    @staticmethod
    def get_terminal_size() -> Tuple[int, int]:
        """
        Get current terminal dimensions.
        
        Returns:
            Tuple[int, int]: (width, height) in characters
        """
        try:
            size = os.get_terminal_size()
            return size.columns, size.lines
        except OSError:
            return 80, 24  # Default fallback
    
    @staticmethod
    def create_config_for_terminal() -> RenderConfig:
        """
        Create a RenderConfig sized for the current terminal.
        
        Leaves room at bottom for metrics display.
        
        Returns:
            RenderConfig: Configuration for current terminal
        """
        width, height = TerminalUtils.get_terminal_size()
        return RenderConfig(
            width=width,
            height=height - 3,  # Leave room for metrics and status
        )
