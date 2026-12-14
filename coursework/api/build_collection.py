"""Генератор самостоятельной коллекции: lifecycle и независимые validation probes."""

import copy
import json
from pathlib import Path

HERE = Path(__file__).parent
folders = {name: [] for name in ("Health", "Auth", "Booking")}
cases = []
BASE = {
    "firstname": "Dmitry",
    "lastname": "Krasnobrizh",
    "totalprice": 675,
    "depositpaid": False,
    "bookingdates": {"checkin": "2027-06-11", "checkout": "2027-06-18"},
    "additionalneeds": "Late arrival",
}


def add(
    folder,
    name,
    method,
    path,
    status,
    body=None,
    checks=None,
    cookie=None,
    save=None,
    category="positive",
):
    identifier = f"BK-{len(cases) + 1:02}"
    tests = [
        f'pm.test("HTTP {status}", () => pm.response.to.have.status({status}));',
        'pm.test("Response within 5 seconds", () => pm.expect(pm.response.responseTime).below(5000));',
        'pm.test("Response body present", () => pm.expect(pm.response.text().length).above(0));',
    ]
    tests += checks or []
    if save:
        tests.append(
            f'if (pm.response.code === 200) {{ const data = pm.response.json(); if (data.{save[0]}) pm.environment.set("{save[1]}", data.{save[0]}); }}'
        )
    request = {
        "method": method,
        "header": [{"key": "Accept", "value": "application/json"}],
        "url": "{{baseUrl}}" + path,
        "description": f"{identifier}: {name}. Категория: {category}. Вход: {json.dumps(body, ensure_ascii=False)}. Ожидается HTTP {status}; проверки ниже фиксируют контракт, расхождения не маскируются.",
    }
    if cookie:
        request["header"].append({"key": "Cookie", "value": "token=" + cookie})
    if body is not None:
        request["header"].append({"key": "Content-Type", "value": "application/json"})
        request["body"] = {
            "mode": "raw",
            "raw": body if isinstance(body, str) else json.dumps(body),
        }
    folders[folder].append(
        {
            "name": identifier + " " + name,
            "request": request,
            "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": tests}}],
        }
    )
    cases.append(
        {
            "id": identifier,
            "name": name,
            "method": method,
            "path": path,
            "category": category,
            "expected": status,
            "body": body,
        }
    )


add("Health", "Health probe", "GET", "/ping", 201)
add(
    "Auth",
    "Issue access token",
    "POST",
    "/auth",
    200,
    {"username": "admin", "password": "password123"},
    ['pm.test("Token is a string", () => pm.expect(pm.response.json().token).a("string"));'],
    save=("token", "token"),
)
for field in ("username", "password"):
    credentials = {"username": "admin", "password": "password123", field: "invalid"}
    add(
        "Auth",
        "Reject wrong " + field,
        "POST",
        "/auth",
        200,
        credentials,
        [
            'pm.test("Authentication denied", () => pm.expect(pm.response.json()).property("reason", "Bad credentials"));'
        ],
        category="negative",
    )
add(
    "Booking",
    "Create trip",
    "POST",
    "/booking",
    200,
    BASE,
    [
        'pm.test("Payload round trip", () => pm.expect(pm.response.json().booking.totalprice).eql(675));'
    ],
    save=("bookingid", "bookingId"),
)
add(
    "Booking",
    "Find booking by surname",
    "GET",
    "/booking?lastname=Krasnobrizh",
    200,
    checks=[
        'pm.test("Created booking found", () => pm.expect(pm.response.json().map(x => x.bookingid)).include(Number(pm.environment.get("bookingId"))));'
    ],
)
add(
    "Booking",
    "Read trip",
    "GET",
    "/booking/{{bookingId}}",
    200,
    checks=[
        'pm.test("Surname preserved", () => pm.expect(pm.response.json().lastname).eql("Krasnobrizh"));'
    ],
)
updated = {**BASE, "totalprice": 810}
add(
    "Booking",
    "Replace trip",
    "PUT",
    "/booking/{{bookingId}}",
    200,
    updated,
    ['pm.test("Price replaced", () => pm.expect(pm.response.json().totalprice).eql(810));'],
    cookie="{{token}}",
)
add(
    "Booking",
    "Change extras",
    "PATCH",
    "/booking/{{bookingId}}",
    200,
    {"additionalneeds": "Dinner"},
    [
        'pm.test("Extras updated", () => pm.expect(pm.response.json().additionalneeds).eql("Dinner"));'
    ],
    cookie="{{token}}",
)
add(
    "Booking",
    "Read persisted update",
    "GET",
    "/booking/{{bookingId}}",
    200,
    checks=[
        'pm.test("Both changes persisted", () => { const x=pm.response.json(); pm.expect(x.totalprice).eql(810); pm.expect(x.additionalneeds).eql("Dinner"); });'
    ],
)
add(
    "Booking",
    "Unauthenticated update",
    "PUT",
    "/booking/{{bookingId}}",
    403,
    updated,
    category="negative",
)
add(
    "Booking",
    "Forged token",
    "PATCH",
    "/booking/{{bookingId}}",
    403,
    {"totalprice": 1},
    cookie="not-a-token",
    category="negative",
)
add("Booking", "Unknown id", "GET", "/booking/2147483647", 404, category="negative")
add("Booking", "Broken JSON", "POST", "/booking", 400, '{"firstname":', category="negative")
probes = [
    ("Price is a string", {"totalprice": "wrong"}, 400, "negative"),
    ("Required fields missing", None, 400, "negative"),
    ("Empty names", {"firstname": "", "lastname": ""}, 400, "boundary"),
    ("Long surname 1200 chars", {"lastname": "K" * 1200}, 200, "boundary"),
    ("Zero price", {"totalprice": 0}, 200, "boundary"),
    ("Negative price", {"totalprice": -675}, 400, "boundary"),
    ("Large price", {"totalprice": 1000000000}, 200, "boundary"),
    (
        "Reversed stay",
        {"bookingdates": {"checkin": "2027-06-18", "checkout": "2027-06-11"}},
        400,
        "boundary",
    ),
    (
        "Invalid date",
        {"bookingdates": {"checkin": "June someday", "checkout": "bad-date"}},
        400,
        "boundary",
    ),
]
for name, changes, status, category in probes:
    payload = {"firstname": "Dmitry"} if changes is None else {**copy.deepcopy(BASE), **changes}
    add(
        "Booking",
        name,
        "POST",
        "/booking",
        status,
        payload,
        save=("bookingid", "probeId"),
        category=category,
    )
    # Независимо от прохождения assertions удаляем только ID ответа этого probe.
    folders["Booking"][-1]["event"].insert(
        0,
        {
            "listen": "prerequest",
            "script": {"type": "text/javascript", "exec": ['pm.environment.unset("probeId");']},
        },
    )
    add(
        "Booking",
        "Cleanup: " + name,
        "DELETE",
        "/booking/{{probeId}}",
        201,
        cookie="{{token}}",
        category="cleanup",
    )
    folders["Booking"][-1]["event"].insert(
        0,
        {
            "listen": "prerequest",
            "script": {
                "type": "text/javascript",
                "exec": ['if (!pm.environment.get("probeId")) pm.execution.skipRequest();'],
            },
        },
    )
add("Booking", "Delete own trip", "DELETE", "/booking/{{bookingId}}", 201, cookie="{{token}}")
add("Booking", "Read deleted trip", "GET", "/booking/{{bookingId}}", 404, category="negative")
add(
    "Booking",
    "Repeat delete",
    "DELETE",
    "/booking/{{bookingId}}",
    405,
    cookie="{{token}}",
    category="negative",
)
collection = {
    "info": {
        "name": "LabAPI_Krasnobrizh",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
    },
    "item": [{"name": name, "item": items} for name, items in folders.items()],
}
(HERE / "LabAPI_Krasnobrizh.postman_collection.json").write_text(
    json.dumps(collection, ensure_ascii=False, indent=2)
)
(HERE / "local.postman_environment.json").write_text(
    json.dumps(
        {
            "name": "Restful Booker lab",
            "values": [
                {"key": key, "value": value, "enabled": True}
                for key, value in {
                    "baseUrl": "https://restful-booker.herokuapp.com",
                    "token": "",
                    "bookingId": "",
                    "probeId": "",
                }.items()
            ],
            "_postman_variable_scope": "environment",
        },
        indent=2,
    )
)
(HERE / "cases.json").write_text(json.dumps(cases, ensure_ascii=False, indent=2))
print(f"Generated {len(cases)} requests")
