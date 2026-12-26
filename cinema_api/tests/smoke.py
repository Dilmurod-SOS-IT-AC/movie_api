"""Checks a running docker compose stack: python tests/smoke.py http://127.0.0.1:8000

Creates test data. Do not run it against the live site.
"""

import json
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = sys.argv[1]
# how to run a command next to the api, docker by default
RUN = sys.argv[2:] or ["docker", "compose", "exec", "-T", "api", "python"]


def call(method, path, body=None, token=None, form=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    data = None
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    if form:
        data = urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(BASE + path, data, headers, method=method)
    try:
        with urllib.request.urlopen(request) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def check(name, got, expected):
    print("ok  " if got == expected else "FAIL", name, got)
    if got != expected:
        sys.exit(f"{name}: expected {expected}, got {got}")


page = call("GET", "/")
check("html page", (page[0], "Кинотеатр" in page[1]), (200, True))
check("script", call("GET", "/static/app.js")[0], 200)
check("health", call("GET", "/health")[0], 200)

email = "smoke@cinema.uz"
person = {"email": email, "full_name": "Smoke", "password": "smoke-password"}
with ThreadPoolExecutor(6) as pool:
    codes = sorted(pool.map(lambda _: call("POST", "/auth/register", person)[0], range(6)))
check("same email registered 6 times at once", codes, [201] + [409] * 5)
subprocess.run([*RUN, "-m", "app.make_admin", email], check=True)
token = json.loads(call("POST", "/auth/login",
                        form={"username": email, "password": "smoke-password"})[1])["access_token"]

check("bad token", call("GET", "/auth/me", token="junk")[0], 401)
check("zero byte", call("POST", "/movies/", {"title": "a\0b", "duration_minutes": 1}, token)[0], 400)
check("huge id", call("GET", "/movies/99999999999")[0], 422)
check("last date", call("GET", "/screenings/?on_date=9999-12-31")[0], 200)

status, text = call("POST", "/movies/", {"title": "Smoke: Интерстеллар", "duration_minutes": 169}, token)
check("add movie", status, 201)
status, text = call("POST", "/screenings/", {
    "movie_id": json.loads(text)["id"], "hall": "Зал 1", "start_time": "2099-01-01T14:00:00Z",
    "price": 50000, "total_seats": 10}, token)
screening = json.loads(text)
check("utc time became Tashkent time", screening["start_time"], "2099-01-01T19:00:00")

order = {"screening_id": screening["id"], "seat_number": 1}
with ThreadPoolExecutor(8) as pool:
    codes = sorted(pool.map(lambda _: call("POST", "/tickets/", order, token)[0], range(8)))
check("8 buyers, one seat", codes, [201] + [409] * 7)
print("all good")
