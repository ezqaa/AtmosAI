import { MapContainer, TileLayer, Marker } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import "./MapaClima.css";
import { ciudades } from "../../shared/mockData";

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
          eventHandlers={{ click: () => onSelect(c.ciudad) }}
        />
      ))}
    </MapContainer>
  );
}