#!/usr/bin/env python3
"""
ASCII Fractal Mind-Meld - Application Entry Point

This script provides the main entry point for running the ASCII Fractal
Mind-Meld application. It handles command-line arguments and launches
the interactive fractal experience.

Usage:
    python run.py          # Start interactive mode
    python run.py --demo   # Run demo mode (non-interactive)
    python run.py --help   # Show help
"""

import sys
import argparse


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="ASCII Fractal Mind-Meld - Interactive fractal generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python run.py              Start the interactive fractal experience
    python run.py --demo       Run a non-interactive demo
    python run.py --pattern 2  Start with Julia set pattern

Your typing patterns shape the fractal in real-time!
        """
    )
    
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run in demo mode (non-interactive)"
    )
    
    parser.add_argument(
        "--pattern",
        type=int,
        choices=[1, 2, 3, 4, 5],
        default=1,
        help="Starting pattern: 1=Mandelbrot 2=Julia 3=BurningShip 4=Tricorn 5=Custom"
    )
    
    parser.add_argument(
        "--no-simulated-errors",
        action="store_true",
        help="Disable simulated error detection"
    )
    
    parser.add_argument(
        "--width",
        type=int,
        help="Override terminal width"
    )
    
    parser.add_argument(
        "--height",
        type=int,
        help="Override terminal height"
    )
    
    return parser.parse_args()


def main():
    """Main entry point."""
    args = parse_args()
    
    if args.demo:
        from src.main import run_demo
        run_demo()
    else:
        from src.main import FractalMindMeld
        from src.ascii_fractal import RenderConfig
        
        # Create application
        app = FractalMindMeld(use_simulated_errors=not args.no_simulated_errors)
        
        # Override dimensions if specified
        if args.width:
            app.config.width = args.width
        if args.height:
            app.config.height = args.height
        
        # Set starting pattern
        if args.pattern != 1:
            app._switch_pattern(args.pattern - 1)
        
        # Run the application
        app.run()


if __name__ == "__main__":
    main()
