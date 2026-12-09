import { useState } from 'react'
import type { FormEvent } from 'react'
import type { LoginCredentials } from '../api/auth'
import { ApiError } from '../api/client'

export type AuthMode = 'login' | 'register'

type AuthFormProps = {
  mode: AuthMode
  notice: string | null
  onSubmit: (credentials: LoginCredentials) => Promise<void>
  onModeChange: (mode: AuthMode) => void
}

export function AuthForm({
  mode,
  notice,
  onSubmit,
  onModeChange,
}: AuthFormProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const isRegister = mode === 'register'

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    if (isSubmitting) return

    setError(null)
    setIsSubmitting(true)

    try {
      await onSubmit({
        email: email.trim(),
        password,
      })
    } catch (error) {
      if (error instanceof ApiError) {
        setError(
          error.status === 401
            ? 'Invalid email or password.'
            : error.message,
        )
      } else {
        setError('Cannot connect to the server. Please try again.')
      }
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section className="card">
      <p className="eyebrow">Strength Platform</p>
      <h1>{isRegister ? 'Create your account' : 'Welcome back'}</h1>
      <p className="muted">
        {isRegister
          ? 'Create an account to start planning your training.'
          : 'Sign in to manage your training.'}
      </p>

      {notice && <p className="notice" role="status">{notice}</p>}

      <form onSubmit={handleSubmit} aria-busy={isSubmitting}>
        <label htmlFor="email">Email</label>
        <input
          id="email"
          name="email"
          type="email"
          autoComplete="username"
          required
          maxLength={255}
          value={email}
          onChange={(event) => setEmail(event.target.value)}
          disabled={isSubmitting}
        />

        <label htmlFor="password">Password</label>
        <input
          id="password"
          name="password"
          type="password"
          autoComplete={isRegister ? 'new-password' : 'current-password'}
          required
          minLength={isRegister ? 8 : 1}
          maxLength={72}
          aria-describedby={isRegister ? 'password-hint' : undefined}
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          disabled={isSubmitting}
        />

        {isRegister && (
          <p id="password-hint" className="muted password-hint">
            Use 8–72 characters.
          </p>
        )}

        {error && (
          <p className="error" role="alert">
            {error}
          </p>
        )}

        <button className="button button--primary" type="submit" disabled={isSubmitting}>
          {isSubmitting
            ? 'Please wait…'
            : isRegister
              ? 'Create account'
              : 'Sign in'}
        </button>

        <button
          className="button secondary-button"
          type="button"
          disabled={isSubmitting}
          onClick={() => onModeChange(isRegister ? 'login' : 'register')}
        >
          {isRegister
            ? 'Already have an account? Sign in'
            : 'New here? Create an account'}
        </button>
      </form>
    </section>
  )
}
