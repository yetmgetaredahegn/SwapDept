import { useEffect, useMemo, useState } from 'react'

type AuthStatus = 'idle' | 'authing' | 'authed' | 'error'

type SwapPost = {
  id: number
  owner: number
  owner_username: string | null
  current_department: string
  desired_department: string
  year: number
  semester: number
  description: string
  created_at: string
}

const apiBase = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')
const apiUrl = (path: string) => `${apiBase}${path}`

const setThemeVars = (params?: Record<string, string>) => {
  const root = document.documentElement
  const get = (key: string, fallback: string) => params?.[key] ?? fallback

  root.style.setProperty('--tg-bg-color', get('bg_color', '#ffffff'))
  root.style.setProperty('--tg-text-color', get('text_color', '#111827'))
  root.style.setProperty('--tg-hint-color', get('hint_color', '#6b7280'))
  root.style.setProperty('--tg-link-color', get('link_color', '#3b82f6'))
  root.style.setProperty('--tg-button-color', get('button_color', '#3b82f6'))
  root.style.setProperty('--tg-button-text-color', get('button_text_color', '#ffffff'))
  root.style.setProperty(
    '--tg-secondary-bg-color',
    get('secondary_bg_color', '#f3f4f6'),
  )
}

function App() {
  const [status, setStatus] = useState<AuthStatus>('idle')
  const [error, setError] = useState<string | null>(null)
  const [accessToken, setAccessToken] = useState<string | null>(null)
  const [posts, setPosts] = useState<SwapPost[]>([])
  const [loadingPosts, setLoadingPosts] = useState(false)

  const telegram = useMemo(() => window.Telegram?.WebApp, [])

  const handleAuth = async () => {
    if (!telegram) {
      setStatus('error')
      setError('Telegram WebApp not detected. Open inside Telegram.')
      return
    }

    const initData = telegram.initData
    if (!initData) {
      setStatus('error')
      setError('Missing initData from Telegram.')
      return
    }

    setStatus('authing')
    setError(null)

    try {
      const response = await fetch(apiUrl('/api/auth/telegram/'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ init_data: initData }),
      })

      if (!response.ok) {
        const payload = await response.json().catch(() => ({}))
        throw new Error(payload.detail ?? 'Authentication failed')
      }

      const payload = await response.json()
      setAccessToken(payload.access)
      setStatus('authed')
    } catch (err) {
      setStatus('error')
      setError(err instanceof Error ? err.message : 'Authentication failed')
    }
  }

  const loadPosts = async () => {
    if (!accessToken) return
    setLoadingPosts(true)
    setError(null)

    try {
      const response = await fetch(apiUrl('/api/posts/'), {
        headers: { Authorization: `Bearer ${accessToken}` },
      })

      if (!response.ok) {
        const payload = await response.json().catch(() => ({}))
        throw new Error(payload.detail ?? 'Failed to load posts')
      }

      const payload = await response.json()
      setPosts(payload)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load posts')
    } finally {
      setLoadingPosts(false)
    }
  }

  useEffect(() => {
    if (!telegram) {
      setStatus('error')
      setError('Telegram WebApp not detected. Open inside Telegram.')
      return
    }

    const applyTheme = () => setThemeVars(telegram.themeParams)
    applyTheme()
    telegram.onEvent?.('themeChanged', applyTheme)
    telegram.ready()
    telegram.expand?.()

    const ua = navigator.userAgent || ''
    const isLowPerf = /PerformanceClass=low/i.test(ua)
    const isAndroid = /Android/i.test(ua)
    document.documentElement.classList.toggle('low-perf', isAndroid && isLowPerf)

    void handleAuth()
  }, [telegram])

  useEffect(() => {
    if (accessToken) {
      void loadPosts()
    }
  }, [accessToken])

  return (
    <div className="mx-auto grid max-w-3xl gap-4 safe-area">
      <header>
        <h1 className="text-2xl font-semibold">SwapDept</h1>
        <p className="tg-muted">Telegram Mini App</p>
      </header>

      <section className="tg-card">
        <div className="flex items-center justify-between gap-3">
          <div>
            <div className="tg-label">Auth status</div>
            <div className="text-base font-semibold">{status}</div>
          </div>
          <button
            onClick={handleAuth}
            disabled={status === 'authing'}
            aria-label="Re-authenticate"
            className="tg-button"
          >
            {status === 'authing' ? 'Authenticating…' : 'Re-auth'}
          </button>
        </div>

        {error && (
          <div className="tg-alert" role="alert">
            {error}
          </div>
        )}
      </section>

      <section className="tg-card">
        <div className="flex items-center justify-between gap-3">
          <div>
            <div className="tg-label">Swap posts</div>
            <div className="tg-muted">
              {accessToken ? `${posts.length} posts` : 'Authenticate to view posts'}
            </div>
          </div>
          <button
            onClick={loadPosts}
            disabled={!accessToken || loadingPosts}
            aria-label="Refresh posts"
            className="tg-button"
          >
            {loadingPosts ? 'Loading…' : 'Refresh'}
          </button>
        </div>

        {!accessToken && <p className="tg-muted">Authenticate to load posts.</p>}

        {accessToken && posts.length === 0 && !loadingPosts && (
          <p className="tg-muted">No posts yet.</p>
        )}

        {posts.length > 0 && (
          <div className="grid gap-3">
            {posts.map((post) => (
              <article key={post.id} className="tg-post">
                <div className="flex justify-between gap-3">
                  <div className="font-semibold">
                    {post.current_department} → {post.desired_department}
                  </div>
                  <div className="tg-muted">
                    {post.year} • Semester {post.semester}
                  </div>
                </div>
                {post.description && <p className="mt-2">{post.description}</p>}
                <div className="tg-muted text-xs mt-2">
                  @{post.owner_username ?? 'unknown'} •{' '}
                  {new Date(post.created_at).toLocaleString()}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}

export default App
