import os

from flask import Flask

from controllers import api_bp, web_bp

app = Flask(__name__)
app.register_blueprint(web_bp)
app.register_blueprint(api_bp)


if __name__ == "__main__":
    app.run(
        debug=True,
        host=os.environ.get("HOST", "127.0.0.1"),
        port=int(os.environ.get("PORT", "5000")),
    )
