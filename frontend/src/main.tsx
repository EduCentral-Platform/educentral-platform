import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { isServiceReady } from "./health";
import "./style.css";

function App() {
  const [ready, setReady] = useState<boolean | null>(null);

  async function refresh() {
    setReady(null);
    setReady(await isServiceReady());
  }

  useEffect(() => { void refresh(); }, []);

  const message = ready === null ? "Comprobando conexión…" :
    ready ? "API y PostgreSQL disponibles" : "Servicio no disponible";

  return (
    <main>
      <h1>EduCentral</h1>
      <h2>Estado del entorno</h2>
      <p role="status">{message}</p>
      <button disabled={ready === null} onClick={refresh}>Comprobar conexión</button>
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
