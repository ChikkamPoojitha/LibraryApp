from app import create_app

app = create_app()

with app.test_client() as c:
    r = c.post('/login', data={'username':'admin', 'password':'adminpass'}, follow_redirects=False)
    print('status', r.status_code)
    print('location', r.headers.get('Location'))
    print('set-cookie', r.headers.get('Set-Cookie'))
    print('len', len(r.data))
    print(r.get_data(as_text=True)[:800])
