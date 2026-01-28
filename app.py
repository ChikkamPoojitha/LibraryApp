from flask import Flask, redirect, url_for, render_template
from flask_jwt_extended import JWTManager
from database import init_db
import auth, admin, member


def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'change-this-secret'
    app.config['JWT_SECRET_KEY'] = 'jwt-secret-string'
    app.config['JWT_TOKEN_LOCATION'] = ['cookies']
    app.config['JWT_COOKIE_CSRF_PROTECT'] = False
    # Development cookie settings so the JWT cookie is sent over HTTP/local navigation
    app.config['JWT_COOKIE_SECURE'] = False
    app.config['JWT_COOKIE_SAMESITE'] = 'Lax'

    jwt = JWTManager(app)

    init_db()

    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(member.bp)

    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))

    @app.errorhandler(403)
    def forbidden(e):
        from flask import render_template_string
        return render_template_string(
            """{% extends 'base.html' %}{% block content %}<h2>403 Forbidden</h2><p>You are not authorized to view this page.</p>{% endblock %}"""
        ), 403

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
