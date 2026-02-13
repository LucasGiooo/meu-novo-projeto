import sys
import threading
import time
import webbrowser
import os
import signal
from app import run, PORT

# Helper to open browser
def open_browser():
    # Wait a bit for server to start
    time.sleep(1.5)
    webbrowser.open(f'http://localhost:{PORT}')

if __name__ == "__main__":
    print("Starting Ateliê Pro System...")
    
    # Try to start server
    server_started = False
    try:
        # We try to bind a socket to check if port is in use
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', PORT))
        if result == 0:
            print(f"Port {PORT} is already in use. Assuming server is running.")
            server_started = False
        else:
            print(f"Starting server on port {PORT}...")
            server_thread = threading.Thread(target=run, daemon=True)
            server_thread.start()
            server_started = True
        sock.close()
    except Exception as e:
        print(f"Error checking/starting server: {e}")
    
    # Open browser
    open_browser()
    
    # Keep main thread alive
    print(f"System is running at http://localhost:{PORT}")
    print("Press Ctrl+C to stop.")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Shutting down...")
        sys.exit(0)
