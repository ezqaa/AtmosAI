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

export default function App() {
  const { t } = useTranslation();
  const [ciudad, setCiudad] = useState<string | null>(null);
  const [usuario, setUsuario] = useState<User | null>(null);
  const [verificando, setVerificando] = useState(true);
  useEffect(() => {
    const cancelar = onAuthStateChanged(auth, (u) => {
      setUsuario(u);
      setVerificando(false);
    });
    return cancelar;
  }, []);

  if (verificando) return null;
  if (!usuario) return <Login />;

  return (
    <>
      <Hero
        map={<WeatherMap onSelect={setCiudad} />}
        actions={
          <>
            <Welcome nombre={usuario.displayName || usuario.email || "usuario"} />
<Infodetallada />
<button className="btn-info" onClick={() => signOut(auth)}>
  {t("sesion.cerrar")}
</button>
<ChatBar ciudad={ciudad} />
          </>
        }
      />
      <Layout cards={<WeatherCards ciudad={ciudad} />} 
      chart={<RainChart ciudad={ciudad} />}/>
    </>
  );
}