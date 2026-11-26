import { MapContainer, TileLayer, Marker } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./MapaClima.css";
import { ciudades } from "../../shared/mockData";

import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerIcon2x from "leaflet/dist/images/marker-icon-2x.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

const iconoPorDefecto = L.icon({
  iconUrl: markerIcon,
  iconRetinaUrl: markerIcon2x,
  shadowUrl: markerShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41],
});

type Props = {
  onSelect: (ciudad: string) => void;
};

export default function WeatherMap({ onSelect }: Props) {
  return (
    <MapContainer center={[20, -30]} zoom={2} className="weather-map">
      <TileLayer
        attribution="&copy; OpenStreetMap"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      {ciudades.map((c) => (
        <Marker
          key={c.ciudad}
          position={[c.lat, c.lng]}
          icon={iconoPorDefecto}
          eventHandlers={{ click: () => onSelect(c.ciudad) }}
        />
      ))}
    </MapContainer>
  );
}