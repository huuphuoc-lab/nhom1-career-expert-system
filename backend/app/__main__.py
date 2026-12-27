"""Entry point for running the backend via ``python -m backend.app``."""

from __future__ import annotations

from backend.app import create_app


def main() -> None:
    """Create the Flask app and start the development server."""
    app = create_app()
    app.run(
        host=str(app.config["HOST"]),
        port=int(app.config["PORT"]),
        debug=bool(app.config["DEBUG"]),
    )


if __name__ == "__main__":
    main()
