import { Navigate, Route, Routes } from 'react-router-dom'
import Landing from './pages/Landing'
import AppShell from './components/AppShell'
import Assistant from './pages/Assistant'
import Experiments from './pages/Experiments'
import Ablations from './pages/Ablations'
import Runs from './pages/Runs'
import Benchmark from './pages/Benchmark'
import Sources from './pages/Sources'
import Traces from './pages/Traces'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/app" element={<AppShell />}>
        <Route index element={<Navigate to="assistant" replace />} />
        <Route path="assistant" element={<Assistant />} />
        <Route path="experiments" element={<Experiments />} />
        <Route path="ablations" element={<Ablations />} />
        <Route path="runs" element={<Runs />} />
        <Route path="runs/:runId" element={<Runs />} />
        <Route path="benchmark" element={<Benchmark />} />
        <Route path="sources" element={<Sources />} />
        <Route path="traces" element={<Traces />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
