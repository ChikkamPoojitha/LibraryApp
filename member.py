from flask import Blueprint, render_template, request, redirect, url_for, flash
from auth import role_required
from database import get_db
from datetime import datetime

bp = Blueprint('member', __name__, url_prefix='/member')


@bp.route('/dashboard')
@role_required('member')
def dashboard():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books')
    books = cur.fetchall()
    conn.close()
    return render_template('member/dashboard.html', books=books)


@bp.route('/books')
@role_required('member')
def books():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books WHERE available = 1')
    books = cur.fetchall()
    conn.close()
    return render_template('member/books.html', books=books)


@bp.route('/borrow/<int:book_id>', methods=['POST'])
@role_required('member')
def borrow(book_id):
    user_id = request.cookies.get('access_token_cookie')
    # identity is available via JWT, but role_required used jwt_required; fetch identity using get_jwt identity on server
    from flask_jwt_extended import get_jwt_identity
    uid = get_jwt_identity()
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT available FROM books WHERE id = ?', (book_id,))
    b = cur.fetchone()
    if not b or b['available'] == 0:
        flash('Book not available.', 'danger')
        conn.close()
        return redirect(url_for('member.books'))
    cur.execute('INSERT INTO borrowed_books (user_id, book_id, borrowed_at) VALUES (?,?,?)', (uid, book_id, datetime.utcnow()))
    cur.execute('UPDATE books SET available = 0 WHERE id = ?', (book_id,))
    conn.commit()
    conn.close()
    flash('Book borrowed.', 'success')
    return redirect(url_for('member.books'))


@bp.route('/return/<int:book_id>', methods=['POST'])
@role_required('member')
def return_book(book_id):
    from flask_jwt_extended import get_jwt_identity
    uid = get_jwt_identity()
    conn = get_db()
    cur = conn.cursor()
    # allow return if record exists
    cur.execute('SELECT * FROM borrowed_books WHERE book_id = ? AND user_id = ?', (book_id, uid))
    rec = cur.fetchone()
    if not rec:
        flash('No record of borrowing found.', 'danger')
        conn.close()
        return redirect(url_for('member.dashboard'))
    cur.execute('DELETE FROM borrowed_books WHERE id = ?', (rec['id'],))
    cur.execute('UPDATE books SET available = 1 WHERE id = ?', (book_id,))
    conn.commit()
    conn.close()
    flash('Book returned.', 'success')
    return redirect(url_for('member.dashboard'))
