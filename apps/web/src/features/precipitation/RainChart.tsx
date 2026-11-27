import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { lluviaSemanal } from "../../shared/mockData";
import "./RainChart.css";
import { useTranslation } from "react-i18next";

type Props = { ciudad: string | null };

export default function RainChart({ ciudad }: Props) {
    const { t } = useTranslation();

  if (!ciudad) return null;

  const datos = lluviaSemanal[ciudad];

  return (
    <div className="rain-chart">
      <h3>{t("datos.semanal")} {ciudad}</h3>
      <div className="rain-chart__box">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={datos}>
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