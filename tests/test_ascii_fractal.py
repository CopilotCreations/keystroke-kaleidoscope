"""
Unit tests for the ASCIIFractal renderer module.

Tests cover:
- RenderConfig functionality
- ASCIIFractalRenderer operations
- Terminal utilities
- Palette handling
"""

import pytest
from unittest.mock import patch, MagicMock

from src.ascii_fractal import (
    RenderConfig,
    ASCIIFractalRenderer,
    TerminalUtils,
    PALETTES,
)
from src.fractal_patterns import (
    PatternType,
    FractalParams,
    MandelbrotPattern,
    JuliaPattern,
)
from src.input_tracker import InputMetrics


class TestRenderConfig:
    """Tests for RenderConfig dataclass."""
    
    def test_default_values(self):
        """Test default configuration values."""
        config = RenderConfig()
        
        assert config.width == 80
        assert config.height == 24
        assert config.aspect_ratio == 2.0
        assert config.palette == " .:-=+*#%@"
    
    def test_custom_values(self):
        """Test custom configuration values."""
        config = RenderConfig(
            width=100,
            height=40,
            aspect_ratio=1.5,
            palette=" .oO@"
        )
        
        assert config.width == 100
        assert config.height == 40
        assert config.aspect_ratio == 1.5
        assert config.palette == " .oO@"
    
    def test_get_palette_char_low_intensity(self):
        """Test palette character selection for low intensity."""
        config = RenderConfig(palette=" .:-=+*#%@")
        
        char = config.get_palette_char(0.0)
        
        assert char == " "  # First character for lowest intensity
    
    def test_get_palette_char_high_intensity(self):
        """Test palette character selection for high intensity."""
        config = RenderConfig(palette=" .:-=+*#%@")
        
        char = config.get_palette_char(1.0)
        
        assert char == "@"  # Last character for highest intensity
    
    def test_get_palette_char_mid_intensity(self):
        """Test palette character selection for mid intensity."""
        config = RenderConfig(palette=" .:-=+*#%@")
        
        char = config.get_palette_char(0.5)
        
        # Should be somewhere in the middle of the palette
        assert char in config.palette
    
    def test_get_palette_char_clamping(self):
        """Test that intensity values are clamped."""
        config = RenderConfig(palette=" .oO@")
        
        # Values outside 0-1 should be clamped
        char_low = config.get_palette_char(-0.5)
        char_high = config.get_palette_char(1.5)
        
        assert char_low == " "  # Clamped to 0
        assert char_high == "@"  # Clamped to 1


class TestPalettes:
    """Tests for predefined palettes."""
    
    def test_default_palette_exists(self):
        """Test that default palette exists."""
        assert "default" in PALETTES
        assert len(PALETTES["default"]) > 0
    
    def test_all_palettes_non_empty(self):
        """Test that all palettes are non-empty strings."""
        for name, palette in PALETTES.items():
            assert isinstance(palette, str), f"Palette {name} should be a string"
            assert len(palette) > 0, f"Palette {name} should not be empty"
    
    def test_expected_palettes_exist(self):
        """Test that expected palettes exist."""
        expected = ["default", "dense", "simple", "blocks", "binary", "dots", "matrix"]
        
        for name in expected:
            assert name in PALETTES, f"Expected palette {name} not found"


class TestASCIIFractalRenderer:
    """Tests for ASCIIFractalRenderer."""
    
    def test_initialization_defaults(self):
        """Test renderer initializes with defaults."""
        renderer = ASCIIFractalRenderer()
        
        assert renderer.config is not None
        assert renderer.pattern is not None
        assert isinstance(renderer.pattern, MandelbrotPattern)
        assert renderer.params is not None
    
    def test_initialization_custom_config(self):
        """Test renderer with custom config."""
        config = RenderConfig(width=40, height=20)
        renderer = ASCIIFractalRenderer(config=config)
        
        assert renderer.config.width == 40
        assert renderer.config.height == 20
    
    def test_initialization_custom_pattern(self):
        """Test renderer with custom pattern."""
        pattern = JuliaPattern()
        renderer = ASCIIFractalRenderer(pattern=pattern)
        
        assert isinstance(renderer.pattern, JuliaPattern)
    
    def test_set_pattern(self):
        """Test setting a new pattern."""
        renderer = ASCIIFractalRenderer()
        new_pattern = JuliaPattern()
        
        renderer.set_pattern(new_pattern)
        
        assert renderer.pattern is new_pattern
    
    def test_set_pattern_by_type(self):
        """Test setting pattern by type."""
        renderer = ASCIIFractalRenderer()
        
        renderer.set_pattern_by_type(PatternType.JULIA)
        
        assert isinstance(renderer.pattern, JuliaPattern)
    
    def test_set_params(self):
        """Test setting fractal parameters."""
        renderer = ASCIIFractalRenderer()
        new_params = FractalParams(zoom=2.0, max_iterations=100)
        
        renderer.set_params(new_params)
        
        assert renderer.params.zoom == 2.0
        assert renderer.params.max_iterations == 100
    
    def test_set_palette(self):
        """Test setting palette by name."""
        renderer = ASCIIFractalRenderer()
        
        renderer.set_palette("simple")
        
        assert renderer.config.palette == PALETTES["simple"]
    
    def test_set_palette_invalid(self):
        """Test that invalid palette name is ignored."""
        renderer = ASCIIFractalRenderer()
        original_palette = renderer.config.palette
        
        renderer.set_palette("nonexistent")
        
        assert renderer.config.palette == original_palette
    
    def test_render_frame(self):
        """Test rendering a frame."""
        config = RenderConfig(width=20, height=10)
        renderer = ASCIIFractalRenderer(config=config)
        
        frame = renderer.render_frame()
        
        # Should have correct number of lines
        lines = frame.split("\n")
        assert len(lines) == config.height
        
        # Each line should have correct width
        for line in lines:
            assert len(line) == config.width
    
    def test_render_frame_content(self):
        """Test that frame contains palette characters."""
        config = RenderConfig(width=20, height=10, palette=" .oO@")
        renderer = ASCIIFractalRenderer(config=config)
        
        frame = renderer.render_frame()
        
        # All characters should be from palette
        for char in frame:
            if char != '\n':
                assert char in config.palette
    
    def test_update_from_metrics(self):
        """Test updating from input metrics."""
        renderer = ASCIIFractalRenderer()
        original_zoom = renderer.params.zoom
        
        metrics = InputMetrics(
            typing_speed=5.0,
            repeated_chars=2,
            error_count=0,
            total_chars=50
        )
        
        renderer.update_from_metrics(metrics)
        
        # Metrics should affect parameters
        assert renderer._last_metrics is metrics
    
    def test_screen_to_complex(self):
        """Test screen to complex plane conversion."""
        config = RenderConfig(width=80, height=24)
        renderer = ASCIIFractalRenderer(config=config)
        renderer.set_params(FractalParams(zoom=1.0, center_x=0.0, center_y=0.0))
        
        # Center of screen should be center of complex plane
        x, y = renderer._screen_to_complex(40, 12)
        
        assert abs(x) < 0.1  # Should be near 0
        assert abs(y) < 0.1  # Should be near 0
    
    def test_screen_to_complex_with_zoom(self):
        """Test screen to complex conversion with zoom."""
        config = RenderConfig(width=80, height=24)
        renderer = ASCIIFractalRenderer(config=config)
        
        # Set high zoom
        renderer.set_params(FractalParams(zoom=4.0, center_x=0.0, center_y=0.0))
        
        # At higher zoom, edges should be closer to center
        x1, _ = renderer._screen_to_complex(0, 12)
        
        renderer.set_params(FractalParams(zoom=1.0, center_x=0.0, center_y=0.0))
        x2, _ = renderer._screen_to_complex(0, 12)
        
        assert abs(x1) < abs(x2)  # Higher zoom = narrower range
    
    def test_format_metrics_line(self):
        """Test metrics line formatting."""
        renderer = ASCIIFractalRenderer()
        renderer._last_metrics = InputMetrics(
            typing_speed=5.5,
            repeated_chars=2,
            error_count=1,
            total_chars=100
        )
        
        line = renderer._format_metrics_line()
        
        assert "Speed:" in line
        assert "5.5" in line
        assert "Repeats:" in line
        assert "Errors:" in line
    
    def test_format_metrics_line_no_metrics(self):
        """Test metrics line with no metrics."""
        renderer = ASCIIFractalRenderer()
        
        line = renderer._format_metrics_line()
        
        assert line == ""
    
    def test_get_status_bar(self):
        """Test status bar generation."""
        renderer = ASCIIFractalRenderer()
        
        status = renderer.get_status_bar()
        
        assert "Pattern:" in status
        assert "Mandelbrot" in status
        assert "Iterations:" in status
        assert "Center:" in status
    
    def test_reset(self):
        """Test resetting renderer state."""
        renderer = ASCIIFractalRenderer()
        
        # Modify state
        renderer.set_params(FractalParams(zoom=5.0))
        renderer._last_metrics = InputMetrics(typing_speed=10.0)
        
        renderer.reset()
        
        assert renderer.params.zoom == 1.0
        assert renderer._last_metrics is None
        assert renderer._frame_buffer == []
    
    def test_ansi_codes_defined(self):
        """Test that ANSI codes are defined."""
        assert ASCIIFractalRenderer.CLEAR_SCREEN == "\033[2J"
        assert ASCIIFractalRenderer.MOVE_HOME == "\033[H"
        assert ASCIIFractalRenderer.HIDE_CURSOR == "\033[?25l"
        assert ASCIIFractalRenderer.SHOW_CURSOR == "\033[?25h"


class TestTerminalUtils:
    """Tests for TerminalUtils."""
    
    def test_get_terminal_size(self):
        """Test getting terminal size."""
        with patch('os.get_terminal_size') as mock_size:
            mock_size.return_value = MagicMock(columns=120, lines=40)
            
            width, height = TerminalUtils.get_terminal_size()
            
            assert width == 120
            assert height == 40
    
    def test_get_terminal_size_fallback(self):
        """Test fallback when terminal size unavailable."""
        with patch('os.get_terminal_size') as mock_size:
            mock_size.side_effect = OSError("No terminal")
            
            width, height = TerminalUtils.get_terminal_size()
            
            assert width == 80
            assert height == 24
    
    def test_create_config_for_terminal(self):
        """Test creating config for terminal."""
        with patch('os.get_terminal_size') as mock_size:
            mock_size.return_value = MagicMock(columns=100, lines=30)
            
            config = TerminalUtils.create_config_for_terminal()
            
            assert config.width == 100
            assert config.height == 27  # 30 - 3 for metrics/status
