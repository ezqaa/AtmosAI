import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { useTranslation } from "react-i18next";
import type { Resumen } from "../../shared/api";
import "./RainChart.css";

type Props = { resumen: Resumen | null };

export default function RainChart({ resumen }: Props) {
  const { t } = useTranslation();

  if (!resumen || resumen.lluvia_semanal.length === 0) return null;

  return (
    <div className="rain-chart">
      <h3>{t("datos.semanal")} {resumen.ciudad}</h3>
      <div className="rain-chart__box">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={resumen.lluvia_semanal}>
            <XAxis dataKey="dia" stroke="#dbeafe" />
            <YAxis stroke="#dbeafe" unit=" mm" />
            <Tooltip />
            <Bar dataKey="mm" fill="#4ade80" radius={[6, 6, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}