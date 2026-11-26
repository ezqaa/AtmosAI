import { useState} from "react";
import type { ReactNode } from "react";
import "./Layout.css";

type LayoutProps = {
  cards: ReactNode;
  chart?: ReactNode;
};

export default function Layout({ cards, chart }: LayoutProps) {
  return (
    <section className="layout" id="datos">
      <h2 className="layout__title">Datos en tiempo real</h2>
      <div className="layout__cards">{cards}</div>
      {chart}
    </section>
  );
}
 export function Welcome() {
  const usuario = "usuarioplaceholder";

  return(
    <>
    <div className="bienvenida">
      Bienvenido {usuario}, ¿En que te puede ayudar hoy AtmosAI? 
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
