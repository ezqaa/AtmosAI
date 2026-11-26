import type { ReactNode } from "react";
import "./Hero.css";

type HeroProps = {
  map: ReactNode;
  actions: ReactNode;
};

export default function Hero({ map, actions }: HeroProps) {
  return (
    <section className="hero">
      <nav className="hero__nav">
        <span className="hero__logo">AtmosAI</span>
        <ul>
          <li><a href="#inicio">Inicio</a></li>
          <li><a href="#datos">Datos</a></li>
          <li><a href="#datos">Alertas</a></li>
        </ul>
        <a className="hero__contact" href="#datos">Contáctanos</a>
      </nav>

      <div className="hero__content" id="inicio">
        <div className="hero__text">
          <h1>
            Liderando la era de la <span>inteligencia ambiental</span> con IA.
          </h1>
          <p>
            Monitoreamos datos meteorológicos y de precipitación a escala
            mundial para detectar anomalías, predecir riesgos y enviar alertas locales.
          </p>
          <div className="hero__actions">{actions}</div>
        </div>

        <div className="hero__map">{map}</div>
      </div>
    </section>
  );
}