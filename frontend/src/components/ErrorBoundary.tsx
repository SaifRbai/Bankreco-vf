import { Component, type ErrorInfo, type ReactNode } from 'react'
import { AlertTriangle, RefreshCw, Home } from 'lucide-react'

interface Props {
  children: ReactNode
}

interface State {
  hasError: boolean
  error: Error | null
}

export default class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('[ErrorBoundary]', error, info.componentStack)
  }

  render() {
    if (!this.state.hasError) return this.props.children

    return (
      <div className="min-h-screen bg-surface flex items-center justify-center p-6">
        <div className="bg-white rounded-2xl shadow-2xl border border-modern-gray p-8 max-w-md w-full text-center space-y-5">
          <div className="w-16 h-16 bg-red-50 rounded-full flex items-center justify-center mx-auto">
            <AlertTriangle size={32} className="text-primary" />
          </div>

          <div>
            <h1 className="text-xl font-bold text-deep-blue">Une erreur inattendue s'est produite</h1>
            <p className="text-sm text-gray-500 mt-2">
              L'application a rencontré un problème. Veuillez recharger la page ou retourner à l'accueil.
            </p>
          </div>

          {this.state.error && (
            <details className="text-left bg-surface rounded-xl p-3">
              <summary className="text-xs font-semibold text-gray-500 cursor-pointer select-none">
                Détails de l'erreur
              </summary>
              <pre className="text-xs text-primary mt-2 overflow-auto max-h-32 whitespace-pre-wrap">
                {this.state.error.message}
              </pre>
            </details>
          )}

          <div className="flex gap-3">
            <button
              onClick={() => window.location.reload()}
              className="flex-1 flex items-center justify-center gap-2 btn-primary py-2.5 text-sm"
            >
              <RefreshCw size={15} /> Recharger la page
            </button>
            <button
              onClick={() => { window.location.href = '/' }}
              className="flex-1 flex items-center justify-center gap-2 btn-outline py-2.5 text-sm"
            >
              <Home size={15} /> Accueil
            </button>
          </div>
        </div>
      </div>
    )
  }
}
