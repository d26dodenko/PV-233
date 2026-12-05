const assert = require("node:assert/strict");
const { randomUUID } = require("node:crypto");
const { once } = require("node:events");
const { after, before, test } = require("node:test");
const jwt = require("jsonwebtoken");
const mongoose = require("mongoose");
const app = require("../app");
const Product = require("../models/ProductModel");
const User = require("../models/UserModel");

process.env.JWT_SECRET = "integration-test-secret";

const product = {
  title: "Running Shoes",
  category: "Shoes",
  description: "Lightweight running shoes",
  brand: "Test Brand",
  price: 40,
  images: ["shoes.png"],
  quantity: 5,
  size: "42",
};

let server;

before(async () => {
  await mongoose.connect(process.env.MONGO_TEST_URI || "mongodb://127.0.0.1:27017", {
    dbName: `ci_test_${randomUUID()}`,
    serverSelectionTimeoutMS: 10000,
  });
  server = app.listen(0, "127.0.0.1");
  await once(server, "listening");
});

after(async () => {
  if (server?.listening) await new Promise((resolve) => server.close(resolve));
  try {
    if (mongoose.connection.readyState === 1) await mongoose.connection.dropDatabase();
  } finally {
    await mongoose.disconnect();
  }
});

async function request(path, status, { method = "GET", token, body } = {}) {
  const headers = {};
  if (token) headers.authorization = `Bearer ${token}`;
  if (body) headers["content-type"] = "application/json";

  const url = `http://127.0.0.1:${server.address().port}${path}`;
  const response = await fetch(url, {
    method,
    headers,
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(5000),
  });
  const text = await response.text();
  assert.equal(response.status, status, `${method} ${path}: ${text}`);
  return JSON.parse(text);
}

test("registers a user, rejects a wrong password and logs in with the right one", async () => {
  const email = "buyer@example.com";
  const password = "test-password";

  await request("/api/users/register", 200, {
    method: "POST",
    body: { fullName: "Test Buyer", email, password },
  });
  const user = await User.findOne({ email });
  assert.ok(user);
  assert.notEqual(user.password, password);

  await request("/api/users/login", 401, { method: "POST", body: { email, password: "wrong" } });
  const login = await request("/api/users/login", 200, { method: "POST", body: { email, password } });
  assert.equal(login.userId, String(user.id));
  assert.deepEqual(await request("/api/cart", 200, { token: login.token }), []);
});

test("lists the catalog, returns a product and responds with 404 for an unknown ID", async () => {
  const { id } = await Product.create(product);

  const products = await request("/api/products", 200);
  assert.ok(products.some((item) => item._id === id && item.title === product.title));
  const item = await request(`/api/products/${id}`, 200);
  assert.equal(item.price, product.price);
  await request(`/api/products/${new mongoose.Types.ObjectId()}`, 404);
});

test("adds and updates a cart item, places an order and removes the cart item", async () => {
  const { id: productId } = await Product.create(product);
  const userId = new mongoose.Types.ObjectId().toString();
  const token = jwt.sign({ userId }, process.env.JWT_SECRET);
  const { images, title, size, price } = product;
  const orderItem = { productId, images, title, price, quantity: 2 };

  await request("/api/cart", 401);
  const { cartItem } = await request("/api/cart/add", 201, {
    method: "POST",
    token,
    body: { ...orderItem, quantity: 1, userId, size },
  });
  const cart = await request("/api/cart", 200, { token });
  assert.equal(cart.length, 1);
  assert.equal(cart[0].productId, productId);
  assert.equal(cart[0].quantity, 1);

  const updated = await request(`/api/cart/update/${cartItem._id}`, 200, {
    method: "PUT", token, body: { quantity: orderItem.quantity },
  });
  assert.equal(updated.cartItem.quantity, orderItem.quantity);

  const totalPrice = price * orderItem.quantity;
  const { order } = await request("/api/orders/create", 201, {
    method: "POST",
    token,
    body: { products: [orderItem], totalPrice, shippingAddress: "Test address" },
  });
  const orders = await request("/api/orders/get", 200, { token });
  assert.equal(orders.length, 1);
  assert.equal(orders[0]._id, order._id);
  assert.equal(orders[0].totalPrice, totalPrice);
  assert.equal(orders[0].products[0].quantity, orderItem.quantity);
  assert.equal(orders[0].orderStatus, "Pending");

  await request(`/api/cart/remove/${cartItem._id}`, 200, { method: "DELETE", token });
  assert.deepEqual(await request("/api/cart", 200, { token }), []);
});
