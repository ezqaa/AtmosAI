import Layout from "./app/Layout";  

function MapPlaceholder() {
  return <p>🗺️ Aquí irá el mapa</p>;
}

function CardsPlaceholder() {
  return (
    <>
      <div className="card">🌡️ Clima (próximamente)</div>
      <div className="card">🌧️ Precipitación (próximamente)</div>
      <div className="card">🤖 Insights (próximamente)</div>
    </>
  );
}

export default function App() {
  return <Layout map={<MapPlaceholder />} cards={<CardsPlaceholder />} />;
}