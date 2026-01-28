from flask import Blueprint, render_template, request, redirect, url_for, flash
from auth import role_required
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from database import get_db

bp = Blueprint('admin', __name__, url_prefix='/admin')


@bp.route('/dashboard')
@role_required('admin')
def dashboard():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books')
    books = cur.fetchall()
    cur.execute('SELECT id, username FROM users')
    users = cur.fetchall()
    conn.close()
    return render_template('admin/dashboard.html', books=books, users=users)


@bp.route('/books')
@role_required('admin')
def books():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books')
    books = cur.fetchall()
    conn.close()
    return render_template('admin/books.html', books=books)


@bp.route('/books/add', methods=['GET', 'POST'])
@role_required('admin')
def add_book():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        conn = get_db()
        cur = conn.cursor()
        cur.execute('INSERT INTO books (title, author, available) VALUES (?,?,1)', (title, author))
        conn.commit()
        conn.close()
        flash('Book added.', 'success')
        return redirect(url_for('admin.books'))
    # show add form inside admin/books.html
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books')
    books = cur.fetchall()
    conn.close()
    return render_template('admin/books.html', books=books, show_add=True)


@bp.route('/books/edit/<int:id>', methods=['GET', 'POST'])
@role_required('admin')
def edit_book(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute('SELECT * FROM books WHERE id = ?', (id,))
    book = cur.fetchone()
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        cur.execute('UPDATE books SET title = ?, author = ? WHERE id = ?', (title, author, id))
        conn.commit()
        conn.close()
        flash('Book updated.', 'success')
        return redirect(url_for('admin.books'))
    # render edit form inside admin/books.html
    cur.execute('SELECT * FROM books')
    books = cur.fetchall()
    conn.close()
    return render_template('admin/books.html', books=books, edit_book=book)


@bp.route('/books/delete/<int:id>', methods=['POST'])
@role_required('admin')
def delete_book(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM books WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Book deleted.', 'info')
    return redirect(url_for('admin.books'))


@bp.route('/history')
@role_required('admin')
def history():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''SELECT b.id as bid, b.title, u.username, br.borrowed_at
                   FROM borrowed_books br
                   JOIN books b ON b.id = br.book_id
                   JOIN users u ON u.id = br.user_id
                   ORDER BY br.borrowed_at DESC''')
    rows = cur.fetchall()
    # reuse admin/dashboard.html to show history (no separate history template)
    cur.execute('SELECT * FROM books')
    books = cur.fetchall()
    cur.execute('SELECT id, username FROM users')
    users = cur.fetchall()
    conn.close()
    return render_template('admin/dashboard.html', books=books, users=users, rows=rows)
