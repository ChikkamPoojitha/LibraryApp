from app import create_app

app = create_app()

def do():
    with app.test_client() as c:
        print('POST /login')
        r = c.post('/login', data={'username':'admin','password':'adminpass'}, follow_redirects=False)
        print(' login status', r.status_code)
        print(' login location', r.headers.get('Location'))
        print(' cookies set:', r.headers.get('Set-Cookie'))

        for path in ['/admin/dashboard', '/admin/books', '/member/dashboard', '/member/books']:
            rr = c.get(path, follow_redirects=False)
            print(path, '->', rr.status_code, 'location->', rr.headers.get('Location'))

if __name__ == '__main__':
    do()
