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
        <h1>🌦️ AtmosAI</h1>
        <p>Análisis meteorológico y de precipitación a escala mundial</p>
      </header>

      <main className="layout__main">
        <section className="layout__map">{map}</section>
        <aside className="layout__cards">{cards}</aside>
      </main>
    </div>
  );
}