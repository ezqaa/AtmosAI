import { ciudades, alertas, insights } from "../../shared/mockData";
import "./WeatherCards.css";
import { useTranslation } from "react-i18next";

type Props = { ciudad: string | null };

export default function WeatherCards({ ciudad }: Props) {
  const { t } = useTranslation();
  const datos = ciudades.find((c) => c.ciudad === ciudad);

  if (!datos) {
    return <div className="card">{t("datos.haceClic")}</div>;
  }

  const alerta = alertas[datos.ciudad];

  return (
    <>
      <div className="card">
        <h3>{t("datos.clima")} {datos.ciudad}</h3>
        <p className="card__big">{datos.temp}°C</p>
        <p>{t("datos.humedad")}: {datos.humedad}%</p>
      </div>

      <div className="card">
        <h3>{t("datos.precipitacion")}</h3>
        <p className="card__big">{datos.lluvia} mm</p>
        <p>{t("datos.acumulado")}</p>
      </div>

      <div className={`card alerta alerta--${alerta.nivel}`}>
        <h3>{t("datos.alerta")}: {t(`niveles.${alerta.nivel}`)}</h3>
        <p>{alerta.texto}</p>
      </div>

      <div className="card">
        <h3>{t("datos.insight")}</h3>
        <p>{insights[datos.ciudad]}</p>
      </div>
    </>
  );
}