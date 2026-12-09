import { useState } from 'react'
import { getCurrentUser, login, register } from './api/auth'
import type { AuthUser, LoginCredentials } from './api/auth'
import { AuthForm } from './components/AuthForm'
import type { AuthMode } from './components/AuthForm'
import { ThemeToggle } from './components/ThemeToggle'
import './App.css'

type AuthSession = {
  token: string
  user: AuthUser
}

function App() {
  const [session, setSession] = useState<AuthSession | null>(null)
  const [mode, setMode] = useState<AuthMode>('login')
  const [notice, setNotice] = useState<string | null>(null)

  function changeMode(nextMode: AuthMode) {
    setMode(nextMode)
    setNotice(null)
  }

  async function handleAuth(credentials: LoginCredentials) {
    setNotice(null)

    if (mode === 'register') {
      await register(credentials)
      setMode('login')
      setNotice('Account created. Sign in with your email and password.')
      return
    }

    const response = await login(credentials)
    const user = await getCurrentUser(response.accessToken)

    setSession({
      token: response.accessToken,
      user,
    })
  }

  function handleLogout() {
    setSession(null)
    changeMode('login')
  }

  return (
    <main className="app-shell">
      <ThemeToggle />
      {session ? (
        <section className="card">
          <p className="eyebrow">Strength Platform</p>
          <h1>Your training</h1>
          <p className="muted">Signed in as {session.user.email}</p>

          <button
            className="button secondary-button"
            type="button"
            onClick={handleLogout}
          >
            Sign out
          </button>
        </section>
      ) : (
        <AuthForm
          key={mode}
          mode={mode}
          notice={notice}
          onSubmit={handleAuth}
          onModeChange={changeMode}
        />
      )}
    </main>
  )
}

export default App
