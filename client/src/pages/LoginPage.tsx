import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { AuthForm } from "../components/AuthForm";
import { useAuth } from "../auth/AuthContext";
import { LoginSchema } from "../schemas/auth";

export function LoginPage() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const from = (useLocation().state as { from?: { pathname: string } } | null)?.from?.pathname ?? "/";
  if (user) return <Navigate to={from} replace />;

  return (
    <>
      <AuthForm
        title="Log in"
        schema={LoginSchema}
        submitLabel="Log in"
        fields={[
          { name: "email", label: "Email", type: "email" },
          { name: "password", label: "Password", type: "password" },
        ]}
        onSubmit={async (v) => {
          await login(v);
          navigate(from, { replace: true });
        }}
      />
      <p>
        No account? <Link to="/register">Register</Link>
      </p>
    </>
  );
}
