"""Development entry point:  python run.py"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    # 127.0.0.1 keeps the dev server off your local network.
    # Port 5001 by default because macOS AirPlay Receiver uses 5000.
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5001)), debug=app.config.get("DEBUG", False))
