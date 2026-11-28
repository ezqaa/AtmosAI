import { useTranslation } from "react-i18next";
import type { Resumen } from "../../shared/api";
import "./WeatherCards.css";

type Props = { resumen: Resumen | null; cargando: boolean };

export default function WeatherCards({ resumen, cargando }: Props) {
  const { t } = useTranslation();

  if (cargando) return <div className="card">⏳ ...</div>;
  if (!resumen) return <div className="card">{t("datos.haceClic")}</div>;

  const { alerta } = resumen;

  return (
    <>
      <div className="card">
        <h3> {t("datos.clima")} {resumen.ciudad}</h3>
        <p className="card__big">{resumen.temp}°C</p>
        <p>{t("datos.humedad")}: {resumen.humedad}%</p>
      </div>

      <div className="card">
        <h3> {t("datos.precipitacion")}</h3>
        <p className="card__big">{resumen.lluvia} mm</p>
        <p>{t("datos.acumulado")}</p>
      </div>

      <div className={`card alerta alerta--${alerta.nivel}`}>
        <h3> {t("datos.alerta")}: {t(`niveles.${alerta.nivel}`)}</h3>
        <p>{alerta.texto}</p>
      </div>

      <div className="card">
        <h3> {t("datos.insight")}</h3>
        <p>{resumen.insight}</p>
      </div>
    </>
  );
}