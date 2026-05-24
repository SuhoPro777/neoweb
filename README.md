# neoweb 🌐

Web backend yozadigan mustaqil kutubxona. NeonServer va NeonBridge siz ham ishlaydi.

## Kalit so'zlar
`web`, `backend`, `route`, `get`, `post`, `middleware`, `dispatch`, `group`, `redirect`, `standalone`

## O'rnatish
```bash
pip install https://github.com/SuhoPro777/neoweb.git
```

## Ishlatish

```python
from neoweb import NeoWeb

app = NeoWeb(debug=True)

def logger_middleware(ctx, res=None):
    print(f"[LOG] {ctx['method']} {ctx['path']}")

app.use(logger_middleware)

@app.get("/")
def home(ctx, res):
    return res.json({"message": "neoweb ishlayapti!", "status": "ok"})

@app.get("/users/:id")
def get_user(ctx, res):
    return res.json({"user_id": ctx["params"]["id"], "name": "Ali"})

@app.post("/users")
def create_user(ctx, res):
    return res.json({"created": True, "data": ctx["body"]}, status=201)

@app.not_found
def handle_404(ctx, res):
    return res.json({"error": "Topilmadi", "path": ctx["path"]}, 404)

r = app.dispatch("GET", "/users/99")
print(r)
```

## Real misol

```python
from neoweb import NeoWeb

api = NeoWeb(prefix="/api/v1")

def auth_check(ctx, res):
    if not ctx["headers"].get("X-Token"):
        return res.json({"error": "Token kerak"}, 401)

users_db = {"1": "Ali Valiyev", "2": "Vali Aliyev", "3": "Sardor Rahimov"}

@api.get("/users")
def list_users(ctx, res):
    return res.json(list(users_db.values()))

@api.get("/users/:id", auth_check)
def get_user(ctx, res):
    uid = ctx["params"]["id"]
    user = users_db.get(uid)
    if not user:
        return res.json({"error": "Foydalanuvchi topilmadi"}, 404)
    return res.json({"id": uid, "name": user})

v = api.dispatch("GET", "/api/v1/users")
print(v)

v2 = api.dispatch("GET", "/api/v1/users/1", headers={"X-Token": "secret"})
print(v2)

v3 = api.dispatch("GET", "/api/v1/users/1")
print(v3)
```
