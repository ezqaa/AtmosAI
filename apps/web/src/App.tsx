import { useEffect, useState } from "react";
import { onAuthStateChanged, signOut, type User } from "firebase/auth";
import { auth } from "./shared/firebase";
import Layout, { Welcome, Infodetallada } from "./app/Layout";
import Hero from "./app/Hero";
import Login from "./app/Login";
import WeatherMap from "./features/map/MapaClima";
import WeatherCards from "./features/weather/WeatherCards";
import "./App.css";
import RainChart from "./features/precipitation/RainChart";
import ChatBar from "./features/insights/ChatBar";
import { useTranslation } from "react-i18next";
import { obtenerResumen, type Punto, type Resumen } from "./shared/api";

export default function App() {
  const { t } = useTranslation();
  const [usuario, setUsuario] = useState<User | null>(null);
  const [verificando, setVerificando] = useState(true);
  const [seleccion, setSeleccion] = useState<Punto | null>(null);
const [resumen, setResumen] = useState<Resumen | null>(null);
const [cargando, setCargando] = useState(false);

  useEffect(() => {
    const cancelar = onAuthStateChanged(auth, (u) => {
      setUsuario(u);
      setVerificando(false);
    });
    return cancelar;
  }, []);

  useEffect(() => {
    if (!seleccion) return;
    setCargando(true);
    obtenerResumen(seleccion).then((r) => {
      setResumen(r);
      setCargando(false);
    });
  }, [seleccion]);

  if (verificando) return null;
  if (!usuario) return <Login />;

  return (
    <>
      <Hero
        map={<WeatherMap onSelect={setSeleccion} seleccion={seleccion} />}
        actions={
          <>
            <Welcome nombre={usuario.displayName || usuario.email || "usuario"} />
            <Infodetallada />
            <button className="btn-info" onClick={() => signOut(auth)}>
              {t("sesion.cerrar")}
            </button>
          </>
        }
      />

      <ChatBar ciudad={seleccion?.ciudad ?? null} />

      <Layout
        cards={<WeatherCards resumen={resumen} cargando={cargando} />}
        chart={<RainChart resumen={resumen} />}
      />
    </>
  );
}