import { describe, it, expect, vi, beforeEach } from 'vitest'
import * as Sentry from '@sentry/vue'
import { initGlitchtip, initUmami } from '../utils/telemetry'

vi.mock('@sentry/vue', () => ({
  init: vi.fn(),
  browserTracingIntegration: vi.fn(() => ({ name: 'BrowserTracing' })),
}))

describe('telemetry (GlitchTip + Umami)', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    document.head.innerHTML = ''
    delete window.__DELPHES_CONFIG__
  })

  it('keeps GlitchTip inactive when VITE_GLITCHTIP_DSN is empty', () => {
    const initialized = initGlitchtip({}, {}, { VITE_GLITCHTIP_DSN: '' })
    expect(initialized).toBe(false)
    expect(Sentry.init).not.toHaveBeenCalled()
  })

  it('initializes GlitchTip when VITE_GLITCHTIP_DSN is set', () => {
    const app = { name: 'app' }
    const router = { name: 'router' }
    const initialized = initGlitchtip(app, router, {
      VITE_GLITCHTIP_DSN: 'https://key@glitchtip.example.com/1',
      VITE_GLITCHTIP_TRACES_SAMPLE_RATE: '0.2',
      MODE: 'production',
    })

    expect(initialized).toBe(true)
    expect(Sentry.init).toHaveBeenCalledWith(
      expect.objectContaining({
        app,
        dsn: 'https://key@glitchtip.example.com/1',
        tunnel: '/api/r',
        environment: 'production',
        tracesSampleRate: 0.2,
        sendDefaultPii: false,
      }),
    )
  })

  it('keeps Umami inactive when variables are empty and injects script once when set', () => {
    expect(initUmami({ VITE_UMAMI_SCRIPT_URL: '', VITE_UMAMI_WEBSITE_ID: '' }, document)).toBe(
      false,
    )
    expect(document.head.querySelectorAll('script').length).toBe(0)

    expect(
      initUmami(
        {
          VITE_UMAMI_SCRIPT_URL: 'https://analytics.example.com/script.js',
          VITE_UMAMI_WEBSITE_ID: 'site-123',
        },
        document,
      ),
    ).toBe(true)

    const scripts = document.head.querySelectorAll('script[data-delphes-umami="true"]')
    expect(scripts.length).toBe(1)
    expect(scripts[0].getAttribute('src')).toBe('https://analytics.example.com/script.js')
    expect(scripts[0].dataset.websiteId).toBe('site-123')

    // Idempotent: second call does not duplicate script
    expect(
      initUmami(
        {
          VITE_UMAMI_SCRIPT_URL: 'https://analytics.example.com/script.js',
          VITE_UMAMI_WEBSITE_ID: 'site-123',
        },
        document,
      ),
    ).toBe(false)
    expect(document.head.querySelectorAll('script[data-delphes-umami="true"]').length).toBe(1)
  })

  it('prefers window.__DELPHES_CONFIG__ runtime values over build-time env', () => {
    window.__DELPHES_CONFIG__ = {
      VITE_GLITCHTIP_DSN: 'https://runtime@glitchtip.home.svdv.fr/1',
      VITE_UMAMI_SCRIPT_URL: 'https://umami.home.svdv.fr/script.js',
      VITE_UMAMI_WEBSITE_ID: 'runtime-site-1',
    }
    expect(initGlitchtip({}, {}, { VITE_GLITCHTIP_DSN: '' })).toBe(true)
    expect(initUmami({ VITE_UMAMI_SCRIPT_URL: '', VITE_UMAMI_WEBSITE_ID: '' }, document)).toBe(true)
  })

  it('sets data-host-url for same-origin prefixed Umami script paths', () => {
    expect(
      initUmami(
        {
          VITE_UMAMI_SCRIPT_URL: '/_p/lib.js',
          VITE_UMAMI_WEBSITE_ID: 'site-proxy-1',
        },
        document,
      ),
    ).toBe(true)

    const script = document.head.querySelector('script[data-delphes-umami="true"]')
    expect(script.getAttribute('src')).toBe('/_p/lib.js')
    expect(script.getAttribute('data-host-url')).toBe(`${window.location.origin}/_p`)
  })
})
