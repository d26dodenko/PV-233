const assert = require("node:assert/strict");
const { mock, test } = require("node:test");
const jwt = require("jsonwebtoken");
const { createOrder } = require("../controller/OrderController");
const { login, register } = require("../controller/UserController");
const { protect } = require("../middleware/authentication");
const User = require("../models/UserModel");

process.env.JWT_SECRET = "unit-test-secret";

function response() {
  const res = { status: mock.fn(() => res), json: mock.fn(), send: mock.fn() };
  return res;
}

test("rejects a request without a token", async () => {
  const res = response();
  const next = mock.fn();

  await protect({ headers: {} }, res, next);

  assert.equal(res.status.mock.calls[0]?.arguments[0], 401);
  assert.deepEqual(res.json.mock.calls[0]?.arguments[0], { message: "Unauthorized" });
  assert.equal(next.mock.callCount(), 0);
});

test("rejects a token with an invalid signature", async () => {
  const token = jwt.sign({ userId: "user-1" }, "different-test-secret");
  const res = response();
  const next = mock.fn();

  await protect({ headers: { authorization: `Bearer ${token}` } }, res, next);

  assert.equal(res.status.mock.calls[0]?.arguments[0], 401);
  assert.deepEqual(res.json.mock.calls[0]?.arguments[0], { message: "Invalid token" });
  assert.equal(next.mock.callCount(), 0);
});

test("passes the user ID from a valid token to the handler", async () => {
  const token = jwt.sign({ userId: "user-1" }, process.env.JWT_SECRET);
  const req = { headers: { authorization: `Bearer ${token}` } };
  const next = mock.fn();

  await protect(req, response(), next);

  assert.equal(req.userId, "user-1");
  assert.equal(next.mock.callCount(), 1);
});

test("rejects registration with an existing email", async (t) => {
  t.mock.method(User, "findOne", async () => ({ email: "buyer@example.com" }));
  const res = response();

  await register({ body: { email: "buyer@example.com" } }, res);

  assert.equal(res.status.mock.calls[0]?.arguments[0], 400);
  assert.deepEqual(res.send.mock.calls[0]?.arguments[0], { message: "Email already exists" });
});

test("rejects login for an unknown user", async (t) => {
  t.mock.method(User, "findOne", async () => null);
  const res = response();

  await login({ body: { email: "unknown@example.com" } }, res);

  assert.equal(res.status.mock.calls[0]?.arguments[0], 404);
  assert.deepEqual(res.send.mock.calls[0]?.arguments[0], { message: "User not found" });
});

test("rejects an order with no products", async () => {
  const res = response();

  await createOrder({ body: { products: [] } }, res);

  assert.equal(res.status.mock.calls[0]?.arguments[0], 400);
  assert.deepEqual(res.json.mock.calls[0]?.arguments[0], { message: "must contain products" });
});
