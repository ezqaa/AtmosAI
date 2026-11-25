import { useState} from "react";
import type { ReactNode } from "react";
import "./Layout.css";

type LayoutProps = {
  map: ReactNode;
  cards: ReactNode;
};

export default function Layout({ map, cards }: LayoutProps) {
  return (
    <div className="layout">
      <header className="layout__header">
        <h1> AtmosAI</h1>
        <p>Análisis meteorológico y de precipitación a escala mundial</p>
      </header>
      <main className="layout__main">
        <section className="layout__map">{map}</section>
        <aside className="layout__cards">{cards}</aside>
      </main>
    </div>
  );
}
 export function Welcome() {
  const usuario = "usuarioplaceholder";

  return(
    <>
    <div className="bienvenida">
      Bienvenido {usuario} 
    </div>
    <div className="bienvenida">
      <p>¿En que te puede ayudar hoy AtmosAI?</p>
       </div>
    </>
  );
}
export function Infodetallada() {
  const [Abrir, setAbrir] = useState(false);
  return(
    <>
    <button className="btn-info" onClick={()=> setAbrir(true)}>
      Esto te ofrece AtmosAI
    </button>

    {Abrir &&(
      <div className="fondoinfo" onClick= {()=> setAbrir(false)}>
      <div className="info-detallada" onClick={(e)=> e.stopPropagation()}> 
        <h2> AtmosAI</h2>
        <p> Platanforma de inteligencia ambiental con IA avanzada</p>
        <ul>
          <li>Mostrar datos meteorolicos mundiales en tiempo real</li>
          <li>Analizar la precipitación y sus patrones</li>
          <li>Detectar anomalias y prevenir riesgos</li>
          <li>Enviar y explicar alertas locales</li>
          <li>Promover educación ambiental</li>
          <li>Apto para todas las edades</li>
        </ul>
      <button onClick={()=> setAbrir(false)}>Cerrar</button>
      </div>
      </div>
    )}
    </>
  )
}
