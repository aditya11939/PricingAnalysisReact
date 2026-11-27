from flask import (
    Flask,
    jsonify,
)

from flask_cors import CORS

from backend.routes.filter_routes import (
    filter_blueprint,
)

from backend.routes.pricing_routes import (
    pricing_blueprint,
)

from backend.routes.scenario_routes import (
    scenario_blueprint,
)


def create_app():
    """
    Create and configure the Flask API.
    """

    app = Flask(__name__)

    CORS(
        app,
        origins=[
            "http://localhost:5173",
        ],
    )

    @app.errorhandler(Exception)
    def handle_error(error):
        """
        Return predictable JSON errors.
        """

        status_code = 500

        if isinstance(
            error,
            ValueError,
        ):
            status_code = 400

        elif isinstance(
            error,
            FileNotFoundError,
        ):
            status_code = 404

        return (
            jsonify(
                {
                    "error":
                        str(error),
                }
            ),
            status_code,
        )

    @app.get("/api/health")
    def health():
        """
        Confirm that Flask is running.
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

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
    )