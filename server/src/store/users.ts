import { randomUUID } from "node:crypto";

export interface User {
  id: string;
  name: string;
  email: string;
  passwordHash: string;
}

// In-memory store. Swap this module for a real DB later; keep the same functions.
const users = new Map<string, User>();

export const userStore = {
  findByEmail: (email: string) => [...users.values()].find((u) => u.email === email),
  findById: (id: string) => users.get(id),
  create: (data: Omit<User, "id">): User => {
    const user = { id: randomUUID(), ...data };
    users.set(user.id, user);
    return user;
  },
};

export const toPublicUser = ({ id, name, email }: User) => ({ id, name, email });
