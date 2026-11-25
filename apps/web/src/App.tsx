import Layout, {Welcome, Infodetallada} from "./app/Layout";
import WeatherMap from "./features/map/MapaClima";
import "./App.css";

function CardsPlaceholder() {
  return (
    <>
    <Welcome />
      <Infodetallada />
      <div className="card">Clima (próximamente)</div>
      <div className="card">Precipitación (próximamente)</div>
      <div className="card">Insights (próximamente)</div>
    </>
  );
}

export default function App() {
  return <Layout map={<WeatherMap />} cards={<CardsPlaceholder />} />;
}
