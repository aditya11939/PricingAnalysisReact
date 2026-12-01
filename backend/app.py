import os
from pathlib import Path

from flask import (
    Flask,
    jsonify,
    send_from_directory,
)

from flask_cors import CORS

from werkzeug.exceptions import (
    HTTPException,
)

from backend.routes.filter_routes import (
    filter_blueprint,
)

from backend.routes.pricing_routes import (
    pricing_blueprint,
)

from backend.routes.scenario_routes import (
    scenario_blueprint,
)


BACKEND_DIRECTORY = (
    Path(__file__)
    .resolve()
    .parent
)

STATIC_DIRECTORY = (
    BACKEND_DIRECTORY
    / "static"
)


def create_app() -> Flask:
    """
    Create the Flask API and serve the
    compiled React application.
    """

    app = Flask(
        __name__,
        static_folder=str(
            STATIC_DIRECTORY
        ),
        static_url_path="/static",
    )

    CORS(
        app,
        origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
    )

    @app.errorhandler(Exception)
    def handle_error(error):
        """
        Return predictable JSON errors while
        preserving HTTP status codes.
        """

        if isinstance(
            error,
            HTTPException,
        ):
            return (
                jsonify(
                    {
                        "error":
                            error.description,
                    }
                ),
                error.code,
            )

        if isinstance(
            error,
            ValueError,
        ):
            return (
                jsonify(
                    {
                        "error":
                            str(error),
                    }
                ),
                400,
            )

        if isinstance(
            error,
            FileNotFoundError,
        ):
            return (
                jsonify(
                    {
                        "error":
                            str(error),
                    }
                ),
                404,
            )

        app.logger.exception(
            "Unhandled application error"
        )

        return (
            jsonify(
                {
                    "error":
                        "Internal server error",
                }
            ),
            500,
        )

    @app.get("/api/health")
    def health():
        """
        Confirm that the application is running.
        """

        return jsonify(
            {
                "application":
                    "Pricing Analysis Tool",

                "status":
                    "healthy",
            }
        )

    app.register_blueprint(
        filter_blueprint
    )

    app.register_blueprint(
        pricing_blueprint
    )

    app.register_blueprint(
        scenario_blueprint
    )

    @app.get("/")
    def serve_react_index():
        """
        Serve the compiled React entry page.
        """

        index_file = (
            STATIC_DIRECTORY
            / "index.html"
        )

        if not index_file.is_file():
            return (
                jsonify(
                    {
                        "error":
                            "React production build "
                            "is missing. Run "
                            "'npm run build' from "
                            "the frontend directory.",
                    }
                ),
                500,
            )

        return send_from_directory(
            str(STATIC_DIRECTORY),
            "index.html",
        )

    @app.get("/<path:requested_path>")
    def serve_react_route(
        requested_path: str,
    ):
        """
        Serve compiled React assets.

        For client-side routes that do not match
        a physical file, return index.html.
        """

        if requested_path.startswith(
            "api/"
        ):
            return (
                jsonify(
                    {
                        "error":
                            "API route not found.",
                    }
                ),
                404,
            )

        requested_file = (
            STATIC_DIRECTORY
            / requested_path
        )

        if requested_file.is_file():
            return send_from_directory(
                str(STATIC_DIRECTORY),
                requested_path,
            )

        index_file = (
            STATIC_DIRECTORY
            / "index.html"
        )

        if not index_file.is_file():
            return (
                jsonify(
                    {
                        "error":
                            "React production build "
                            "is missing. Run "
                            "'npm run build' from "
                            "the frontend directory.",
                    }
                ),
                500,
            )

        return send_from_directory(
            str(STATIC_DIRECTORY),
            "index.html",
        )

    return app


app = create_app()


if __name__ == "__main__":
    port = int(
        os.getenv(
            "DATABRICKS_APP_PORT",
            os.getenv(
                "PORT",
                os.getenv(
                    "FLASK_PORT",
                    "5000",
                ),
            ),
        )
    )

    print(
        "Starting Pricing Analysis Tool "
        f"on port {port}",
        flush=True,
    )

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False,
    )