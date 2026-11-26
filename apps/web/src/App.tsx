import { useState } from "react";
import Layout, { Welcome, Infodetallada } from "./app/Layout";
import Hero from "./app/Hero";
import WeatherMap from "./features/map/MapaClima";
import WeatherCards from "./features/weather/WeatherCards";
import "./App.css";
import RainChart from "./features/precipitation/RainChart";

export default function App() {
  const [ciudad, setCiudad] = useState<string | null>(null);

  return (
    <>
      <Hero
        map={<WeatherMap onSelect={setCiudad} />}
        actions={
          <>
            <Welcome />
            <Infodetallada />
          </>
        }
      />
      <Layout cards={<WeatherCards ciudad={ciudad} />} 
      chart={<RainChart ciudad={ciudad} />}/>
    </>
  );
}