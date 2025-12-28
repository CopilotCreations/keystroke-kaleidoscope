"""
Unit tests for the InputTracker module.

Tests cover:
- Keystroke recording and metric calculation
- Typing speed calculation
- Repeated character detection
- Error tracking
- Session management
"""

import time
import pytest
from unittest.mock import patch

from src.input_tracker import InputTracker, SimulatedInputTracker, InputMetrics


class TestInputMetrics:
    """Tests for the InputMetrics dataclass."""
    
    def test_default_values(self):
        """Test that InputMetrics has correct default values."""
        metrics = InputMetrics()
        
        assert metrics.typing_speed == 0.0
        assert metrics.repeated_chars == 0
        assert metrics.error_count == 0
        assert metrics.total_chars == 0
        assert metrics.last_char == ""
        assert metrics.char_frequency == {}
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        metrics = InputMetrics(
            typing_speed=5.0,
            repeated_chars=2,
            error_count=1,
            total_chars=10,
            last_char="a",
            char_frequency={"a": 3, "b": 2}
        )
        
        result = metrics.to_dict()
        
        assert result["typing_speed"] == 5.0
        assert result["repeated_chars"] == 2
        assert result["error_count"] == 1
        assert result["total_chars"] == 10
        assert result["last_char"] == "a"
        # Note: char_frequency is not included in to_dict
        assert "char_frequency" not in result
    
    def test_custom_values(self):
        """Test InputMetrics with custom values."""
        metrics = InputMetrics(
            typing_speed=10.5,
            repeated_chars=5,
            error_count=3,
            total_chars=100,
            last_char="x"
        )
        
        assert metrics.typing_speed == 10.5
        assert metrics.repeated_chars == 5
        assert metrics.error_count == 3
        assert metrics.total_chars == 100
        assert metrics.last_char == "x"


class TestInputTracker:
    """Tests for the InputTracker class."""
    
    def test_initialization(self):
        """Test tracker initializes with empty state."""
        tracker = InputTracker()
        metrics = tracker.get_metrics()
        
        assert metrics.typing_speed == 0.0
        assert metrics.repeated_chars == 0
        assert metrics.error_count == 0
        assert metrics.total_chars == 0
    
    def test_record_single_keystroke(self):
        """Test recording a single keystroke."""
        tracker = InputTracker()
        metrics = tracker.record_keystroke("a")
        
        assert metrics.total_chars == 1
        assert metrics.last_char == "a"
        assert "a" in metrics.char_frequency
        assert metrics.char_frequency["a"] == 1
    
    def test_record_multiple_keystrokes(self):
        """Test recording multiple different keystrokes."""
        tracker = InputTracker()
        
        tracker.record_keystroke("a")
        tracker.record_keystroke("b")
        metrics = tracker.record_keystroke("c")
        
        assert metrics.total_chars == 3
        assert metrics.last_char == "c"
        assert metrics.repeated_chars == 0
    
    def test_repeated_character_detection(self):
        """Test detection of repeated characters."""
        tracker = InputTracker()
        
        tracker.record_keystroke("a")
        metrics = tracker.record_keystroke("a")
        assert metrics.repeated_chars == 1
        
        metrics = tracker.record_keystroke("a")
        assert metrics.repeated_chars == 2
        
        # Different character resets count
        metrics = tracker.record_keystroke("b")
        assert metrics.repeated_chars == 0
    
    def test_character_frequency_tracking(self):
        """Test character frequency is tracked correctly."""
        tracker = InputTracker()
        
        tracker.record_keystroke("a")
        tracker.record_keystroke("b")
        tracker.record_keystroke("a")
        tracker.record_keystroke("a")
        metrics = tracker.record_keystroke("b")
        
        assert metrics.char_frequency["a"] == 3
        assert metrics.char_frequency["b"] == 2
    
    def test_error_detection_backspace(self):
        """Test that backspace is counted as error."""
        tracker = InputTracker()
        
        tracker.record_keystroke("a")
        metrics = tracker.record_keystroke("\b")  # Backspace
        
        assert metrics.error_count == 1
    
    def test_error_detection_delete(self):
        """Test that delete (0x7f) is counted as error."""
        tracker = InputTracker()
        
        tracker.record_keystroke("a")
        metrics = tracker.record_keystroke("\x7f")  # Delete
        
        assert metrics.error_count == 1
    
    def test_typing_speed_calculation(self):
        """Test typing speed calculation with mocked time."""
        tracker = InputTracker()
        
        # Need at least 2 keystrokes with time difference
        with patch('time.time') as mock_time:
            mock_time.return_value = 0.0
            tracker.record_keystroke("a")
            
            mock_time.return_value = 0.5  # 0.5 seconds later
            tracker.record_keystroke("b")
            
            mock_time.return_value = 1.0  # 1 second total
            metrics = tracker.record_keystroke("c")
        
        # 2 intervals over 1 second = 2 chars/sec
        assert metrics.typing_speed == 2.0
    
    def test_typing_speed_no_data(self):
        """Test typing speed with no keystroke data."""
        tracker = InputTracker()
        metrics = tracker.get_metrics()
        
        assert metrics.typing_speed == 0.0
    
    def test_typing_speed_single_keystroke(self):
        """Test typing speed with only one keystroke."""
        tracker = InputTracker()
        metrics = tracker.record_keystroke("a")
        
        assert metrics.typing_speed == 0.0
    
    def test_reset(self):
        """Test reset clears all state."""
        tracker = InputTracker()
        
        tracker.record_keystroke("a")
        tracker.record_keystroke("a")
        tracker.record_keystroke("b")
        
        tracker.reset()
        metrics = tracker.get_metrics()
        
        assert metrics.total_chars == 0
        assert metrics.repeated_chars == 0
        assert metrics.error_count == 0
        assert metrics.typing_speed == 0.0
        assert metrics.char_frequency == {}
    
    def test_get_session_duration(self):
        """Test session duration calculation."""
        tracker = InputTracker()
        
        with patch('time.time') as mock_time:
            mock_time.return_value = 100.0
            tracker.reset()  # This sets session_start
            
            mock_time.return_value = 105.0
            duration = tracker.get_session_duration()
        
        assert duration == 5.0
    
    def test_get_average_session_speed(self):
        """Test average session speed calculation."""
        tracker = InputTracker()
        
        with patch('time.time') as mock_time:
            mock_time.return_value = 0.0
            tracker.reset()
            
            tracker.record_keystroke("a")
            tracker.record_keystroke("b")
            tracker.record_keystroke("c")
            tracker.record_keystroke("d")
            tracker.record_keystroke("e")
            
            mock_time.return_value = 5.0  # 5 seconds elapsed
            avg_speed = tracker.get_average_session_speed()
        
        assert avg_speed == 1.0  # 5 chars / 5 seconds
    
    def test_sliding_window_limit(self):
        """Test that sliding window respects size limit."""
        tracker = InputTracker()
        
        # Record more keystrokes than window size
        for i in range(30):
            tracker.record_keystroke(chr(ord('a') + (i % 26)))
        
        # Internal deques should be limited to WINDOW_SIZE
        assert len(tracker._timestamps) <= InputTracker.WINDOW_SIZE
        assert len(tracker._characters) <= InputTracker.WINDOW_SIZE


class TestSimulatedInputTracker:
    """Tests for SimulatedInputTracker with enhanced error detection."""
    
    def test_inherits_basic_functionality(self):
        """Test that basic tracking still works."""
        tracker = SimulatedInputTracker()
        
        metrics = tracker.record_keystroke("a")
        
        assert metrics.total_chars == 1
        assert metrics.last_char == "a"
    
    def test_simulated_error_on_fast_typing(self):
        """Test error detection for very fast typing."""
        tracker = SimulatedInputTracker()
        
        # Simulate very fast typing
        with patch('time.time') as mock_time:
            mock_time.return_value = 0.0
            for i in range(10):
                tracker.record_keystroke(chr(ord('a') + i))
            
            # Now type very fast (simulate 20+ chars/sec)
            mock_time.return_value = 0.4
            for i in range(10):
                mock_time.return_value += 0.01  # Very small time gaps
                metrics = tracker.record_keystroke(chr(ord('a') + i))
        
        # Should have detected some errors due to fast typing
        assert metrics.error_count > 0
    
    def test_simulated_error_on_rapid_repeats(self):
        """Test error detection for rapid repeated characters."""
        tracker = SimulatedInputTracker()
        
        # Type 5 of the same character
        for i in range(5):
            metrics = tracker.record_keystroke("a")
        
        # After 4+ repeats, should count as errors
        assert metrics.error_count > 0
    
    def test_fast_typing_threshold(self):
        """Test the fast typing threshold constant."""
        assert SimulatedInputTracker.FAST_TYPING_THRESHOLD == 15.0
