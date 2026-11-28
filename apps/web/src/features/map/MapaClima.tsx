import { useEffect } from "react";
import { MapContainer, TileLayer, Marker, useMap, useMapEvents } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./MapaClima.css";
import { ciudades } from "../../shared/mockData";
import type { Punto } from "../../shared/api";

import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

const icono = L.icon({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

type Props = { onSelect: (p: Punto) => void; seleccion: Punto | null };

function ClickEnMapa({ onSelect }: { onSelect: (p: Punto) => void }) {
  useMapEvents({
    click(e) {
      const lat = Number(e.latlng.lat.toFixed(2));
      const lng = Number(e.latlng.lng.toFixed(2));
      onSelect({ ciudad: `${lat}, ${lng}`, lat, lng });
    },
  });
  return null;
}

function UbicacionInicial({ onSelect }: { onSelect: (p: Punto) => void }) {
  const map = useMap();

  useEffect(() => {
    if (!("geolocation" in navigator)) return;

    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const lat = Number(pos.coords.latitude.toFixed(2));
        const lng = Number(pos.coords.longitude.toFixed(2));
        map.setView([lat, lng], 6);
        onSelect({ ciudad: `${lat}, ${lng}`, lat, lng });
      },
      () => {
      },
      { timeout: 10000 }
    );
  }, []);

  return null;
}

export default function WeatherMap({ onSelect, seleccion }: Props) {
  return (
    <MapContainer center={[20, -30]} zoom={2} className="weather-map">
      <TileLayer
        attribution="&copy; OpenStreetMap"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <ClickEnMapa onSelect={onSelect} />
      <UbicacionInicial onSelect={onSelect} />
      {ciudades.map((c) => (
        <Marker
          key={c.ciudad}
          position={[c.lat, c.lng]}
          icon={icono}
          eventHandlers={{
            click: () => onSelect({ ciudad: c.ciudad, lat: c.lat, lng: c.lng }),
          }}
        />
      ))}
      {seleccion && !ciudades.some((c) => c.ciudad === seleccion.ciudad) && (
        <Marker position={[seleccion.lat, seleccion.lng]} icon={icono} />
      )}
    </MapContainer>
  );
}