"""
Unit tests for the main module.

Tests cover:
- FractalMindMeld application class
- State management
- Demo functions
- Utility functions
"""

import pytest
from unittest.mock import patch, MagicMock
import threading

from src.main import (
    AppState,
    FractalMindMeld,
    create_demo_renderer,
    run_demo,
)
from src.fractal_patterns import PatternType
from src.ascii_fractal import ASCIIFractalRenderer


class TestAppState:
    """Tests for AppState enumeration."""
    
    def test_enum_values_exist(self):
        """Test that all expected states exist."""
        assert hasattr(AppState, 'RUNNING')
        assert hasattr(AppState, 'PAUSED')
        assert hasattr(AppState, 'HELP')
        assert hasattr(AppState, 'EXITING')
    
    def test_enum_count(self):
        """Test number of states."""
        assert len(AppState) == 4


class TestFractalMindMeld:
    """Tests for FractalMindMeld application class."""
    
    def test_initialization(self):
        """Test application initializes correctly."""
        app = FractalMindMeld()
        
        assert app.tracker is not None
        assert app.renderer is not None
        assert app.state == AppState.RUNNING
        assert app._stop_event is not None
    
    def test_initialization_with_simulated_errors(self):
        """Test initialization with simulated errors enabled."""
        app = FractalMindMeld(use_simulated_errors=True)
        
        # Should use SimulatedInputTracker
        from src.input_tracker import SimulatedInputTracker
        assert isinstance(app.tracker, SimulatedInputTracker)
    
    def test_initialization_without_simulated_errors(self):
        """Test initialization without simulated errors."""
        app = FractalMindMeld(use_simulated_errors=False)
        
        # Should use base InputTracker
        from src.input_tracker import InputTracker, SimulatedInputTracker
        assert isinstance(app.tracker, InputTracker)
        assert not isinstance(app.tracker, SimulatedInputTracker)
    
    def test_pattern_list_initialized(self):
        """Test that pattern list is initialized."""
        app = FractalMindMeld()
        
        assert len(app._patterns) == 5
        assert app._pattern_index == 0
    
    def test_palette_list_initialized(self):
        """Test that palette list is initialized."""
        app = FractalMindMeld()
        
        assert len(app._palette_names) > 0
        assert app._palette_index == 0
    
    def test_switch_pattern(self):
        """Test switching fractal patterns."""
        app = FractalMindMeld()
        
        app._switch_pattern(1)  # Switch to Julia
        
        assert app._pattern_index == 1
        assert app.renderer.pattern.pattern_type == PatternType.JULIA
    
    def test_cycle_palette(self):
        """Test cycling through palettes."""
        app = FractalMindMeld()
        initial_index = app._palette_index
        
        app._cycle_palette()
        
        assert app._palette_index == (initial_index + 1) % len(app._palette_names)
    
    def test_cycle_palette_wraps(self):
        """Test that palette cycling wraps around."""
        app = FractalMindMeld()
        
        # Cycle through all palettes
        for _ in range(len(app._palette_names) + 1):
            app._cycle_palette()
        
        assert app._palette_index == 1  # Should wrap to 1
    
    def test_reset_fractal(self):
        """Test resetting fractal state."""
        app = FractalMindMeld()
        
        # Modify state
        app.tracker.record_keystroke("a")
        app.renderer.params.zoom = 5.0
        
        app._reset_fractal()
        
        # State should be reset
        assert app.tracker.get_metrics().total_chars == 0
        assert app.renderer.params.zoom == 1.0
    
    def test_process_input_quit_q(self):
        """Test quit with 'q' key."""
        app = FractalMindMeld()
        
        app._process_input('q')
        
        assert app.state == AppState.EXITING
        assert app._stop_event.is_set()
    
    def test_process_input_quit_escape(self):
        """Test quit with ESC key."""
        app = FractalMindMeld()
        
        app._process_input('\x1b')
        
        assert app.state == AppState.EXITING
    
    def test_process_input_reset(self):
        """Test reset with 'r' key."""
        app = FractalMindMeld()
        app.tracker.record_keystroke("a")
        
        app._process_input('r')
        
        assert app.tracker.get_metrics().total_chars == 0
    
    def test_process_input_palette(self):
        """Test palette change with 'p' key."""
        app = FractalMindMeld()
        initial_index = app._palette_index
        
        app._process_input('p')
        
        assert app._palette_index != initial_index
    
    def test_process_input_pattern_switch(self):
        """Test pattern switching with number keys."""
        app = FractalMindMeld()
        
        app._process_input('2')
        
        assert app._pattern_index == 1
        assert app.renderer.pattern.pattern_type == PatternType.JULIA
    
    def test_process_input_regular_char(self):
        """Test regular character input."""
        app = FractalMindMeld()
        
        app._process_input('a')
        
        metrics = app.tracker.get_metrics()
        assert metrics.total_chars == 1
        assert metrics.last_char == 'a'
    
    def test_help_text_defined(self):
        """Test that help text is defined."""
        assert FractalMindMeld.HELP_TEXT is not None
        assert len(FractalMindMeld.HELP_TEXT) > 0
        assert "CONTROLS" in FractalMindMeld.HELP_TEXT
    
    def test_target_fps(self):
        """Test target FPS is reasonable."""
        assert FractalMindMeld.TARGET_FPS > 0
        assert FractalMindMeld.TARGET_FPS <= 60


class TestDemoFunctions:
    """Tests for demo utility functions."""
    
    def test_create_demo_renderer(self):
        """Test creating demo renderer."""
        renderer = create_demo_renderer()
        
        assert isinstance(renderer, ASCIIFractalRenderer)
        assert renderer.config.width == 60
        assert renderer.config.height == 20
    
    def test_run_demo(self):
        """Test run_demo executes without error."""
        with patch('builtins.print'):
            with patch('time.sleep'):
                # Should complete without raising
                run_demo()


class TestInputProcessing:
    """Additional tests for input processing edge cases."""
    
    def test_invalid_pattern_number(self):
        """Test that invalid pattern numbers are handled."""
        app = FractalMindMeld()
        initial_index = app._pattern_index
        
        # Pattern 6 doesn't exist
        app._process_input('6')
        
        # Should not change pattern
        # (6 is not in '12345' so won't trigger pattern switch)
        # It will be treated as regular input
        assert app.tracker.get_metrics().total_chars == 1
    
    def test_pattern_5_custom(self):
        """Test switching to custom pattern."""
        app = FractalMindMeld()
        
        app._process_input('5')
        
        assert app._pattern_index == 4
        assert app.renderer.pattern.pattern_type == PatternType.CUSTOM
    
    def test_all_pattern_keys(self):
        """Test all pattern switching keys."""
        expected_patterns = [
            ('1', PatternType.MANDELBROT),
            ('2', PatternType.JULIA),
            ('3', PatternType.BURNING_SHIP),
            ('4', PatternType.TRICORN),
            ('5', PatternType.CUSTOM),
        ]
        
        for key, expected_type in expected_patterns:
            app = FractalMindMeld()
            app._process_input(key)
            assert app.renderer.pattern.pattern_type == expected_type
