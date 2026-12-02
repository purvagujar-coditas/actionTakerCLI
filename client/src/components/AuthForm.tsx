import { useState, type FormEvent } from "react";
import type { ZodType } from "zod";
import { ApiError } from "../api/client";

export interface Field {
  name: string;
  label: string;
  type?: string;
}

interface Props<T> {
  title: string;
  fields: Field[];
  schema: ZodType<T>;
  submitLabel: string;
  onSubmit: (values: T) => Promise<void>;
}

export function AuthForm<T>({ title, fields, schema, submitLabel, onSubmit }: Props<T>) {
  const [values, setValues] = useState<Record<string, string>>({});
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [formError, setFormError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setFormError("");
    const parsed = schema.safeParse(values);
    if (!parsed.success) {
      const fieldErrors: Record<string, string> = {};
      for (const issue of parsed.error.issues) fieldErrors[String(issue.path[0])] ??= issue.message;
      setErrors(fieldErrors);
      return;
    }
    setErrors({});
    setSubmitting(true);
    try {
      await onSubmit(parsed.data);
    } catch (err) {
      setFormError(err instanceof ApiError ? err.message : "Something went wrong");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} noValidate style={{ display: "grid", gap: 12, maxWidth: 320 }}>
      <h1>{title}</h1>
      {fields.map((f) => (
        <label key={f.name} style={{ display: "grid", gap: 4 }}>
          {f.label}
          <input
            type={f.type ?? "text"}
            value={values[f.name] ?? ""}
            onChange={(e) => setValues((v) => ({ ...v, [f.name]: e.target.value }))}
          />
          {errors[f.name] && <small style={{ color: "crimson" }}>{errors[f.name]}</small>}
        </label>
      ))}
      {formError && <p style={{ color: "crimson" }}>{formError}</p>}
      <button disabled={submitting}>{submitting ? "Please wait..." : submitLabel}</button>
    </form>
  );
}
