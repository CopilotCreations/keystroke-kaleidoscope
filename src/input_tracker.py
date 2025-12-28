"""
Input Tracker Module

Tracks user typing behavior including speed, repeated characters, and typing errors.
These metrics are used to dynamically influence fractal generation parameters.
"""

import time
from collections import deque
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class InputMetrics:
    """
    Container for computed input metrics.
    
    Attributes:
        typing_speed: Characters per second (averaged over recent keystrokes)
        repeated_chars: Count of consecutively repeated characters
        error_count: Number of detected typing errors (backspaces)
        total_chars: Total characters typed in session
        last_char: Most recently typed character
        char_frequency: Dictionary tracking frequency of each character
    """
    typing_speed: float = 0.0
    repeated_chars: int = 0
    error_count: int = 0
    total_chars: int = 0
    last_char: str = ""
    char_frequency: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert metrics to dictionary for easy access."""
        return {
            "typing_speed": self.typing_speed,
            "repeated_chars": self.repeated_chars,
            "error_count": self.error_count,
            "total_chars": self.total_chars,
            "last_char": self.last_char,
        }


class InputTracker:
    """
    Tracks and analyzes user input patterns in real-time.
    
    This class monitors typing behavior to extract metrics that influence
    fractal generation. Key metrics include:
    - Typing speed: Affects fractal zoom level and iteration depth
    - Repeated characters: Influences fractal rotation and pattern selection
    - Errors (backspaces): Modifies color palette and complexity
    
    The tracker uses a sliding window approach to compute running averages,
    making the fractal response smooth and responsive.
    """
    
    # Size of the sliding window for speed calculations
    WINDOW_SIZE = 20
    
    def __init__(self):
        """Initialize the input tracker with empty state."""
        self._timestamps: deque = deque(maxlen=self.WINDOW_SIZE)
        self._characters: deque = deque(maxlen=self.WINDOW_SIZE)
        self._last_char: str = ""
        self._repeated_count: int = 0
        self._error_count: int = 0
        self._total_chars: int = 0
        self._char_frequency: dict = {}
        self._session_start: float = time.time()
    
    def record_keystroke(self, char: str) -> InputMetrics:
        """
        Record a single keystroke and update metrics.
        
        Args:
            char: The character that was typed
            
        Returns:
            InputMetrics: Current computed metrics after this keystroke
        """
        current_time = time.time()
        
        # Track character timestamps for speed calculation
        self._timestamps.append(current_time)
        self._characters.append(char)
        self._total_chars += 1
        
        # Track character frequency
        self._char_frequency[char] = self._char_frequency.get(char, 0) + 1
        
        # Detect repeated characters
        if char == self._last_char:
            self._repeated_count += 1
        else:
            self._repeated_count = 0
        
        # Detect errors (backspace simulation)
        if char == '\x7f' or char == '\b':
            self._error_count += 1
        
        self._last_char = char
        
        return self.get_metrics()
    
    def get_metrics(self) -> InputMetrics:
        """
        Compute and return current input metrics.
        
        Returns:
            InputMetrics: Current computed metrics
        """
        return InputMetrics(
            typing_speed=self._calculate_speed(),
            repeated_chars=self._repeated_count,
            error_count=self._error_count,
            total_chars=self._total_chars,
            last_char=self._last_char,
            char_frequency=self._char_frequency.copy()
        )
    
    def _calculate_speed(self) -> float:
        """
        Calculate typing speed in characters per second.
        
        Uses a sliding window of recent keystrokes to compute
        a running average speed. This smooths out variations
        and provides a stable metric for fractal generation.
        
        Returns:
            float: Characters per second (0.0 if insufficient data)
        """
        if len(self._timestamps) < 2:
            return 0.0
        
        time_span = self._timestamps[-1] - self._timestamps[0]
        if time_span <= 0:
            return 0.0
        
        # Calculate chars per second based on window
        return (len(self._timestamps) - 1) / time_span
    
    def reset(self) -> None:
        """Reset all tracking state to initial values."""
        self._timestamps.clear()
        self._characters.clear()
        self._last_char = ""
        self._repeated_count = 0
        self._error_count = 0
        self._total_chars = 0
        self._char_frequency.clear()
        self._session_start = time.time()
    
    def get_session_duration(self) -> float:
        """
        Get the duration of the current session in seconds.
        
        Returns:
            float: Session duration in seconds
        """
        return time.time() - self._session_start
    
    def get_average_session_speed(self) -> float:
        """
        Calculate average typing speed for the entire session.
        
        Returns:
            float: Average characters per second for the session
        """
        duration = self.get_session_duration()
        if duration <= 0:
            return 0.0
        return self._total_chars / duration


class SimulatedInputTracker(InputTracker):
    """
    Input tracker with simulated error detection.
    
    Extends InputTracker to detect "errors" based on unusual
    typing patterns like very fast repeated keys or uncommon
    key sequences.
    """
    
    # Threshold for detecting "too fast" typing (potential error)
    FAST_TYPING_THRESHOLD = 15.0  # chars per second
    
    def record_keystroke(self, char: str) -> InputMetrics:
        """
        Record keystroke with simulated error detection.
        
        Errors are simulated by detecting:
        - Very fast typing (likely key mashing)
        - Rapid repeated characters
        - Unusual character sequences
        
        Args:
            char: The character that was typed
            
        Returns:
            InputMetrics: Current computed metrics
        """
        metrics = super().record_keystroke(char)
        
        # Simulate error detection for very fast typing
        if metrics.typing_speed > self.FAST_TYPING_THRESHOLD:
            self._error_count += 1
        
        # Rapid repeated characters might indicate key holding
        if self._repeated_count > 3:
            self._error_count += 1
        
        return self.get_metrics()
