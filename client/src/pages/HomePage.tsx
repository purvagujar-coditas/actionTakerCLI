import { useAuth } from "../auth/AuthContext";

export function HomePage() {
  const { user, logout } = useAuth();
  return (
    <>
      <h1>Welcome, {user?.name}</h1>
      <p>{user?.email}</p>
      <button onClick={logout}>Log out</button>
    </>
  );
}
