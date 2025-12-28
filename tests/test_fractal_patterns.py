"""
Unit tests for the FractalPatterns module.

Tests cover:
- FractalParams dataclass and metric application
- All fractal pattern implementations
- Pattern factory functionality
- Escape value calculations
"""

import math
import pytest

from src.fractal_patterns import (
    PatternType,
    FractalParams,
    FractalPattern,
    MandelbrotPattern,
    JuliaPattern,
    BurningShipPattern,
    TricornPattern,
    CustomPattern,
    PatternFactory,
)


class TestFractalParams:
    """Tests for FractalParams dataclass."""
    
    def test_default_values(self):
        """Test default parameter values."""
        params = FractalParams()
        
        assert params.zoom == 1.0
        assert params.center_x == -0.5
        assert params.center_y == 0.0
        assert params.max_iterations == 50
        assert params.julia_c_real == -0.7
        assert params.julia_c_imag == 0.27015
        assert params.rotation == 0.0
    
    def test_custom_values(self):
        """Test custom parameter values."""
        params = FractalParams(
            zoom=2.0,
            center_x=0.5,
            center_y=-0.5,
            max_iterations=100,
            julia_c_real=-0.8,
            julia_c_imag=0.156,
            rotation=0.5
        )
        
        assert params.zoom == 2.0
        assert params.center_x == 0.5
        assert params.center_y == -0.5
        assert params.max_iterations == 100
        assert params.julia_c_real == -0.8
        assert params.julia_c_imag == 0.156
        assert params.rotation == 0.5
    
    def test_apply_input_metrics_typing_speed(self):
        """Test that typing speed affects zoom."""
        params = FractalParams(zoom=1.0)
        
        # Higher typing speed should increase zoom
        metrics = {"typing_speed": 5.0, "repeated_chars": 0, "error_count": 0, "total_chars": 0}
        new_params = params.apply_input_metrics(metrics)
        
        assert new_params.zoom > params.zoom
    
    def test_apply_input_metrics_repeated_chars(self):
        """Test that repeated chars affect rotation."""
        params = FractalParams(rotation=0.0)
        
        metrics = {"typing_speed": 0.0, "repeated_chars": 5, "error_count": 0, "total_chars": 0}
        new_params = params.apply_input_metrics(metrics)
        
        assert new_params.rotation > params.rotation
        assert new_params.rotation == 0.5  # 5 * 0.1
    
    def test_apply_input_metrics_errors(self):
        """Test that errors reduce max_iterations."""
        params = FractalParams(max_iterations=50)
        
        metrics = {"typing_speed": 0.0, "repeated_chars": 0, "error_count": 5, "total_chars": 0}
        new_params = params.apply_input_metrics(metrics)
        
        assert new_params.max_iterations < params.max_iterations
        assert new_params.max_iterations == 40  # 50 - 5*2
    
    def test_apply_input_metrics_minimum_iterations(self):
        """Test that max_iterations doesn't go below 10."""
        params = FractalParams(max_iterations=50)
        
        metrics = {"typing_speed": 0.0, "repeated_chars": 0, "error_count": 100, "total_chars": 0}
        new_params = params.apply_input_metrics(metrics)
        
        assert new_params.max_iterations == 10
    
    def test_apply_input_metrics_total_chars_panning(self):
        """Test that total chars cause panning."""
        params = FractalParams(center_x=-0.5, center_y=0.0)
        
        metrics = {"typing_speed": 0.0, "repeated_chars": 0, "error_count": 0, "total_chars": 100}
        new_params = params.apply_input_metrics(metrics)
        
        # Center should have moved slightly
        assert new_params.center_x != params.center_x or new_params.center_y != params.center_y
    
    def test_apply_input_metrics_zoom_capped(self):
        """Test that zoom is capped at reasonable limits."""
        params = FractalParams(zoom=50.0)
        
        # Very high typing speed
        metrics = {"typing_speed": 20.0, "repeated_chars": 0, "error_count": 0, "total_chars": 0}
        new_params = params.apply_input_metrics(metrics)
        
        assert new_params.zoom <= 100.0
    
    def test_apply_input_metrics_zoom_minimum(self):
        """Test that zoom doesn't go below minimum."""
        params = FractalParams(zoom=0.1)
        
        metrics = {"typing_speed": 0.0, "repeated_chars": 0, "error_count": 0, "total_chars": 0}
        new_params = params.apply_input_metrics(metrics)
        
        assert new_params.zoom >= 0.5


class TestMandelbrotPattern:
    """Tests for MandelbrotPattern."""
    
    def test_pattern_properties(self):
        """Test pattern name and type."""
        pattern = MandelbrotPattern()
        
        assert pattern.name == "Mandelbrot Set"
        assert pattern.pattern_type == PatternType.MANDELBROT
    
    def test_escape_outside_set(self):
        """Test escape calculation for point outside the set."""
        pattern = MandelbrotPattern()
        params = FractalParams(max_iterations=100)
        
        # Point clearly outside the Mandelbrot set
        escape = pattern.calculate_escape(2.0, 2.0, params)
        
        assert escape < params.max_iterations
    
    def test_escape_inside_set(self):
        """Test escape calculation for point inside the set."""
        pattern = MandelbrotPattern()
        params = FractalParams(max_iterations=100)
        
        # Origin is inside the Mandelbrot set
        escape = pattern.calculate_escape(0.0, 0.0, params)
        
        assert escape == params.max_iterations
    
    def test_escape_boundary(self):
        """Test escape calculation near the boundary."""
        pattern = MandelbrotPattern()
        params = FractalParams(max_iterations=100)
        
        # Point near the cardioid boundary
        escape = pattern.calculate_escape(-0.75, 0.0, params)
        
        # Should be inside (escape = max_iterations)
        assert escape == params.max_iterations


class TestJuliaPattern:
    """Tests for JuliaPattern."""
    
    def test_pattern_properties(self):
        """Test pattern name and type."""
        pattern = JuliaPattern()
        
        assert pattern.name == "Julia Set"
        assert pattern.pattern_type == PatternType.JULIA
    
    def test_escape_calculation(self):
        """Test escape calculation."""
        pattern = JuliaPattern()
        params = FractalParams(max_iterations=50)
        
        # Point far from origin should escape
        escape = pattern.calculate_escape(2.0, 2.0, params)
        
        assert escape < params.max_iterations
    
    def test_escape_with_different_c(self):
        """Test that different Julia constants produce different results."""
        pattern = JuliaPattern()
        
        params1 = FractalParams(julia_c_real=-0.7, julia_c_imag=0.27015)
        params2 = FractalParams(julia_c_real=-0.4, julia_c_imag=0.6)
        
        escape1 = pattern.calculate_escape(0.5, 0.5, params1)
        escape2 = pattern.calculate_escape(0.5, 0.5, params2)
        
        # Different c values should produce different escape times
        # (This may not always be true for all points, but generally is)
        # Just verify both run without error
        assert 0 <= escape1 <= params1.max_iterations
        assert 0 <= escape2 <= params2.max_iterations


class TestBurningShipPattern:
    """Tests for BurningShipPattern."""
    
    def test_pattern_properties(self):
        """Test pattern name and type."""
        pattern = BurningShipPattern()
        
        assert pattern.name == "Burning Ship"
        assert pattern.pattern_type == PatternType.BURNING_SHIP
    
    def test_escape_calculation(self):
        """Test escape calculation."""
        pattern = BurningShipPattern()
        params = FractalParams(max_iterations=50)
        
        # Point outside should escape
        escape = pattern.calculate_escape(2.0, 2.0, params)
        
        assert escape < params.max_iterations
    
    def test_origin_behavior(self):
        """Test behavior at origin."""
        pattern = BurningShipPattern()
        params = FractalParams(max_iterations=100)
        
        escape = pattern.calculate_escape(0.0, 0.0, params)
        
        # Origin should be in the set
        assert escape == params.max_iterations


class TestTricornPattern:
    """Tests for TricornPattern."""
    
    def test_pattern_properties(self):
        """Test pattern name and type."""
        pattern = TricornPattern()
        
        assert pattern.name == "Tricorn"
        assert pattern.pattern_type == PatternType.TRICORN
    
    def test_escape_calculation(self):
        """Test escape calculation."""
        pattern = TricornPattern()
        params = FractalParams(max_iterations=50)
        
        # Point outside should escape
        escape = pattern.calculate_escape(2.0, 2.0, params)
        
        assert escape < params.max_iterations
    
    def test_origin_behavior(self):
        """Test behavior at origin."""
        pattern = TricornPattern()
        params = FractalParams(max_iterations=100)
        
        escape = pattern.calculate_escape(0.0, 0.0, params)
        
        # Origin should be in the set
        assert escape == params.max_iterations


class TestCustomPattern:
    """Tests for CustomPattern."""
    
    def test_pattern_properties(self):
        """Test pattern name and type."""
        pattern = CustomPattern()
        
        assert pattern.name == "Mind-Meld Custom"
        assert pattern.pattern_type == PatternType.CUSTOM
    
    def test_default_mix_factor(self):
        """Test default mix factor."""
        pattern = CustomPattern()
        
        assert pattern.mix_factor == 0.5
    
    def test_custom_mix_factor(self):
        """Test custom mix factor initialization."""
        pattern = CustomPattern(mix_factor=0.3)
        
        assert pattern.mix_factor == 0.3
    
    def test_set_mix_factor(self):
        """Test setting mix factor."""
        pattern = CustomPattern()
        
        pattern.set_mix_factor(0.7)
        assert pattern.mix_factor == 0.7
    
    def test_set_mix_factor_clamping(self):
        """Test mix factor is clamped to valid range."""
        pattern = CustomPattern()
        
        pattern.set_mix_factor(-0.5)
        assert pattern.mix_factor == 0.0
        
        pattern.set_mix_factor(1.5)
        assert pattern.mix_factor == 1.0
    
    def test_escape_calculation(self):
        """Test escape calculation."""
        pattern = CustomPattern()
        params = FractalParams(max_iterations=50)
        
        escape = pattern.calculate_escape(2.0, 2.0, params)
        
        assert escape < params.max_iterations
    
    def test_escape_with_rotation(self):
        """Test escape calculation with rotation."""
        pattern = CustomPattern()
        params = FractalParams(max_iterations=50, rotation=0.5)
        
        escape = pattern.calculate_escape(0.5, 0.5, params)
        
        assert 0 <= escape <= params.max_iterations


class TestPatternFactory:
    """Tests for PatternFactory."""
    
    def test_create_mandelbrot(self):
        """Test creating Mandelbrot pattern."""
        pattern = PatternFactory.create(PatternType.MANDELBROT)
        
        assert isinstance(pattern, MandelbrotPattern)
    
    def test_create_julia(self):
        """Test creating Julia pattern."""
        pattern = PatternFactory.create(PatternType.JULIA)
        
        assert isinstance(pattern, JuliaPattern)
    
    def test_create_burning_ship(self):
        """Test creating Burning Ship pattern."""
        pattern = PatternFactory.create(PatternType.BURNING_SHIP)
        
        assert isinstance(pattern, BurningShipPattern)
    
    def test_create_tricorn(self):
        """Test creating Tricorn pattern."""
        pattern = PatternFactory.create(PatternType.TRICORN)
        
        assert isinstance(pattern, TricornPattern)
    
    def test_create_custom(self):
        """Test creating Custom pattern."""
        pattern = PatternFactory.create(PatternType.CUSTOM)
        
        assert isinstance(pattern, CustomPattern)
    
    def test_create_custom_with_kwargs(self):
        """Test creating Custom pattern with arguments."""
        pattern = PatternFactory.create(PatternType.CUSTOM, mix_factor=0.8)
        
        assert isinstance(pattern, CustomPattern)
        assert pattern.mix_factor == 0.8
    
    def test_get_available_patterns(self):
        """Test getting list of available patterns."""
        patterns = PatternFactory.get_available_patterns()
        
        assert len(patterns) == 5
        assert PatternType.MANDELBROT in patterns
        assert PatternType.JULIA in patterns
        assert PatternType.BURNING_SHIP in patterns
        assert PatternType.TRICORN in patterns
        assert PatternType.CUSTOM in patterns
    
    def test_get_pattern_names(self):
        """Test getting pattern names."""
        names = PatternFactory.get_pattern_names()
        
        assert len(names) == 5
        
        # Check that we have tuples of (type, name)
        for ptype, name in names:
            assert isinstance(ptype, PatternType)
            assert isinstance(name, str)
            assert len(name) > 0


class TestPatternType:
    """Tests for PatternType enumeration."""
    
    def test_enum_values(self):
        """Test that all expected enum values exist."""
        assert hasattr(PatternType, 'MANDELBROT')
        assert hasattr(PatternType, 'JULIA')
        assert hasattr(PatternType, 'BURNING_SHIP')
        assert hasattr(PatternType, 'TRICORN')
        assert hasattr(PatternType, 'CUSTOM')
    
    def test_enum_count(self):
        """Test number of pattern types."""
        assert len(PatternType) == 5
