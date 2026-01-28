from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_jwt_extended import create_access_token, set_access_cookies, unset_jwt_cookies, jwt_required, get_jwt
import bcrypt
from database import get_db

bp = Blueprint('auth', __name__)


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form.get('role', 'member')
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username, password, role) VALUES (?,?,?)", (username, hashed, role))
            conn.commit()
            flash('Registration successful. Please login.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            flash('User already exists or invalid input.', 'danger')
        finally:
            conn.close()
    return render_template('register.html')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cur.fetchone()
        conn.close()
        print('DEBUG: login attempt username=', repr(username))
        print('DEBUG: user row=', user)
        if user and bcrypt.checkpw(password.encode(), user['password'].encode()):
            print('DEBUG: password check passed for', username)
            additional_claims = { 'role': user['role'], 'username': user['username'] }
            access_token = create_access_token(identity=user['id'], additional_claims=additional_claims)
            resp = redirect(url_for('admin.dashboard') if user['role']=='admin' else url_for('member.dashboard'))
            set_access_cookies(resp, access_token)
            flash('Logged in successfully.', 'success')
            return resp
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')


@bp.route('/logout')
def logout():
    resp = redirect(url_for('auth.login'))
    unset_jwt_cookies(resp)
    flash('Logged out.', 'info')
    return resp


def role_required(role):
    def wrapper(fn):
        from functools import wraps

        @wraps(fn)
        @jwt_required()
        def decorated(*args, **kwargs):
            claims = get_jwt()
            if claims.get('role') != role:
                flash('Unauthorized access.', 'danger')
                return redirect(url_for('auth.login'))
            return fn(*args, **kwargs)

        return decorated

    return wrapper
