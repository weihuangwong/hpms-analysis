#!/usr/bin/env python3
"""
HPMS Road Visualization App - Startup Script
Run this script to start the web application.
"""

import os
import sys
import webbrowser
import threading
import time

def open_browser():
    """Open browser after a short delay to let server start."""
    time.sleep(1.5)
    webbrowser.open('http://localhost:8888')

if __name__ == "__main__":
    # Change to app directory
    app_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(app_dir)

    # Add app directory to path
    sys.path.insert(0, app_dir)

    print("=" * 60)
    print("  HPMS Road Segment Visualization")
    print("  Highway Performance Monitoring System 2023")
    print("=" * 60)
    print()
    print("Starting server...")
    print("Open http://localhost:8888 in your browser")
    print()
    print("Press Ctrl+C to stop the server")
    print()

    # Import and run the Flask app
    from server import app

    # Open browser in background thread (optional - comment out if not needed)
    # threading.Thread(target=open_browser, daemon=True).start()

    # Run the Flask development server
    app.run(host="0.0.0.0", port=8888, debug=False)
