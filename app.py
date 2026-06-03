from pprint import pp

from flask import Flask
from flask_migrate import Migrate
from tomlkit import value
from extensions import db
import config

def create_app():
    app = Flask(__name__)
    app.config.from_object(config.Config)

    db.init_app(app)
    migrate = Migrate(app, db)

    from routes.invoice_routes import invoice_bp
    app.register_blueprint(invoice_bp, url_prefix="/invoice")

    # optional root redirect
    @app.route("/")
    def index():
        return "<script>location.href='/invoice/new'</script>"

    return app

if __name__ == "__main__":
    app = create_app()
    from markupsafe import Markup
    def nl2br(value):
        if not value:
            return ''
        return Markup(value.replace('\n', '<br>\n'))
    app.jinja_env.filters['nl2br'] = nl2br
    app.run(debug=True)
