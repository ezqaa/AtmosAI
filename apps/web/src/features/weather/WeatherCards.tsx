import { ciudades, alertas, insights } from "../../shared/mockData";
import "./WeatherCards.css";

type Props = { ciudad: string | null };

export default function WeatherCards({ ciudad }: Props) {
  const datos = ciudades.find((c) => c.ciudad === ciudad);

  if (!datos) {
    return <div className="card"> Haz clic en una ciudad del mapa para ver sus datos</div>;
  }

  const alerta = alertas[datos.ciudad];

  return (
    <>
      <div className="card">
        <h3> Clima en {datos.ciudad}</h3>
        <p className="card__big">{datos.temp}°C</p>
        <p>Humedad: {datos.humedad}%</p>
      </div>

      <div className="card">
        <h3> Precipitación</h3>
        <p className="card__big">{datos.lluvia} mm</p>
        <p>Acumulado reciente</p>
      </div>

      <div className={`card alerta alerta--${alerta.nivel}`}>
        <h3>Alerta: {alerta.nivel}</h3>
        <p>{alerta.texto}</p>
      </div>

      <div className="card">
        <h3> Insight de IA</h3>
        <p>{insights[datos.ciudad]}</p>
      </div>
    </>
  );
}