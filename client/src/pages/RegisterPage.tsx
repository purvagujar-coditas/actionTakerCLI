import { Link, Navigate, useNavigate } from "react-router-dom";
import { AuthForm } from "../components/AuthForm";
import { useAuth } from "../auth/AuthContext";
import { RegisterSchema } from "../schemas/auth";

export function RegisterPage() {
  const { user, register } = useAuth();
  const navigate = useNavigate();
  if (user) return <Navigate to="/" replace />;

  return (
    <>
      <AuthForm
        title="Register"
        schema={RegisterSchema}
        submitLabel="Create account"
        fields={[
          { name: "name", label: "Name" },
          { name: "email", label: "Email", type: "email" },
          { name: "password", label: "Password", type: "password" },
        ]}
        onSubmit={async (v) => {
          await register(v);
          navigate("/", { replace: true });
        }}
      />
      <p>
        Have an account? <Link to="/login">Log in</Link>
      </p>
    </>
  );
}
