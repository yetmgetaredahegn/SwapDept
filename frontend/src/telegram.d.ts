export {}

declare global {
  interface TelegramWebApp {
    initData: string
    ready: () => void
    expand?: () => void
    onEvent?: (event: string, cb: () => void) => void
    colorScheme?: 'light' | 'dark'
    themeParams?: Record<string, string>
  }

  interface Window {
    Telegram?: {
      WebApp: TelegramWebApp
    }
  }
}
