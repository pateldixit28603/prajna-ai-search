import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";
import { applyMotion } from "./lib/motion";

applyMotion();

/** Last line of defence: one broken panel must never blank the whole site. */
class Boundary extends React.Component<{ children: React.ReactNode }, { error: Error | null }> {
  state = { error: null as Error | null };
  static getDerivedStateFromError(error: Error) { return { error }; }
  componentDidCatch(error: Error) { console.error("Prajna UI error:", error); }
  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className="grid h-full place-items-center p-6 text-center">
        <div>
          <p className="font-display text-2xl font-semibold">Something went wrong on this page.</p>
          <p className="mt-2 text-sm text-muted">{this.state.error.message}</p>
          <button onClick={() => location.reload()} className="mt-5 rounded-xl bg-nv px-4 py-2 text-sm font-medium text-ink">Reload Prajna</button>
        </div>
      </div>
    );
  }
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <Boundary>
      <App />
    </Boundary>
  </React.StrictMode>,
);
