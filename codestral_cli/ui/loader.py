"""
Loading indicators and progress displays
"""

import time
import threading
from typing import List, Optional


class LoadingIndicator:
    """Animated loading indicator for long-running operations"""
    
    SPINNER_DOTS = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    SPINNER_BASIC = ["|", "/", "-", "\\"]
    SPINNER_ARROWS = ["←", "↖", "↑", "↗", "→", "↘", "↓", "↙"]
    
    def __init__(self, message: str = "Processing", spinner: Optional[List[str]] = None):
        self.message = message
        self.spinner = spinner or self.SPINNER_DOTS
        self.is_running = False
        self.thread = None
        self.counter = 0
    
    def _animate(self) -> None:
        """Animation loop for the loading indicator"""
        while self.is_running:
            spinner_char = self.spinner[self.counter % len(self.spinner)]
            print(f"\r{spinner_char} {self.message}...", end="", flush=True)
            self.counter += 1
            time.sleep(0.1)
    
    def start(self) -> None:
        """Start the loading animation"""
        if self.is_running:
            return
            
        self.is_running = True
        self.counter = 0
        self.thread = threading.Thread(target=self._animate, daemon=True)
        self.thread.start()
    
    def stop(self) -> None:
        """Stop the loading animation and clear the line"""
        if not self.is_running:
            return
            
        self.is_running = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=1.0)
        
        # Clear the line
        print("\r" + " " * (len(self.message) + 10) + "\r", end="", flush=True)
    
    def update_message(self, message: str) -> None:
        """Update the loading message"""
        self.message = message
    
    def __enter__(self):
        """Context manager entry"""
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()


class ProgressBar:
    """Simple progress bar for operations with known duration"""
    
    def __init__(self, total: int, width: int = 50, char: str = "█"):
        self.total = total
        self.width = width
        self.char = char
        self.current = 0
    
    def update(self, progress: int) -> None:
        """Update progress bar"""
        self.current = min(progress, self.total)
        percent = (self.current / self.total) * 100
        filled = int(self.width * self.current / self.total)
        
        bar = self.char * filled + "░" * (self.width - filled)
        print(f"\r[{bar}] {percent:.1f}%", end="", flush=True)
    
    def finish(self) -> None:
        """Complete the progress bar"""
        self.update(self.total)
        print()  # New line