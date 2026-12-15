export function App() {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100 flex items-center justify-center p-6">
      <div className="max-w-md w-full rounded-2xl border border-slate-800 bg-slate-900/70 p-8 shadow-xl space-y-4">
        <span className="inline-block rounded-full bg-sky-500/10 px-3 py-1 text-xs font-medium text-sky-400 border border-sky-500/20">
          Valledupar · Short-Term Forecast (1–3h)
        </span>
        <h1 className="text-2xl font-bold tracking-tight">
          Rain Probability Forecast
        </h1>
        <p className="text-sm text-slate-400">
          Frontend client initialized with React, TypeScript, Vite, and Tailwind CSS. Ready to connect to the Spring Boot orchestrator.
        </p>
      </div>
    </main>
  )
}

export default App