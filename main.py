#!/usr/bin/env python3
"""
Codestral CLI - Entry Point with BULLETPROOF Exit Handling
"""

import sys
import signal
import os
import atexit

def force_exit():
    """Force exit immediately - no exceptions"""
    try:
        os._exit(0)
    except:
        try:
            sys.exit(0)
        except:
            exit(0)

def setup_bulletproof_exit():
    """Setup absolutely bulletproof exit handlers"""
    
    def bulletproof_handler(signum, frame):
        print(f"\n🛑 BULLETPROOF EXIT (Signal {signum})")
        force_exit()
    
    # Handle ALL possible interrupt signals
    signals = [signal.SIGINT, signal.SIGTERM]
    
    try:
        signals.extend([signal.SIGQUIT, signal.SIGHUP])
    except AttributeError:
        pass
    
    for sig in signals:
        try:
            signal.signal(sig, bulletproof_handler)
        except (OSError, ValueError):
            pass
    
    # Register cleanup function
    atexit.register(force_exit)

if __name__ == "__main__":
    # Setup bulletproof exit FIRST
    setup_bulletproof_exit()
    
    try:
        from codestral_cli.core.cli import main
        main()
    except:
        force_exit()
