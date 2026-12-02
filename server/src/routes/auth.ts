import { Router } from "express";
import bcrypt from "bcryptjs";
import jwt from "jsonwebtoken";
import { config } from "../config.js";
import { LoginSchema, RegisterSchema, type LoginInput, type RegisterInput } from "../schemas/auth.js";
import { validateBody } from "../middleware/validate.js";
import { requireAuth } from "../middleware/auth.js";
import { toPublicUser, userStore, type User } from "../store/users.js";

export const authRouter = Router();

const signToken = (user: User) =>
  jwt.sign({ sub: user.id }, config.JWT_SECRET, {
    expiresIn: config.JWT_EXPIRES_IN as jwt.SignOptions["expiresIn"],
  });

authRouter.post("/register", validateBody(RegisterSchema), async (req, res) => {
  const { name, email, password } = req.body as RegisterInput;
  if (userStore.findByEmail(email)) {
    res.status(409).json({ error: "Email already registered" });
    return;
  }
  const user = userStore.create({ name, email, passwordHash: await bcrypt.hash(password, 10) });
  res.status(201).json({ token: signToken(user), user: toPublicUser(user) });
});

authRouter.post("/login", validateBody(LoginSchema), async (req, res) => {
  const { email, password } = req.body as LoginInput;
  const user = userStore.findByEmail(email);
  if (!user || !(await bcrypt.compare(password, user.passwordHash))) {
    res.status(401).json({ error: "Invalid email or password" });
    return;
  }
  res.json({ token: signToken(user), user: toPublicUser(user) });
});

authRouter.get("/me", requireAuth, (req, res) => {
  const user = userStore.findById(req.userId!);
  if (!user) {
    res.status(401).json({ error: "User no longer exists" });
    return;
  }
  res.json({ user: toPublicUser(user) });
});
