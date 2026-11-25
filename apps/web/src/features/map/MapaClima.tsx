import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import "./MapaClima.css";

export default function WeatherMap() {
  return (
    <MapContainer center={[14.63, -90.51]} zoom={3} className="weather-map">
      <TileLayer
        attribution="&copy; OpenStreetMap"
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      <Marker position={[14.63, -90.51]}>
        <Popup>Ciudad de Guatemala: 24°C 🌦️</Popup>
      </Marker>
    </MapContainer>
  );
}