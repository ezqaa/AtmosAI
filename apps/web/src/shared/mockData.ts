export type Clima = {
  ciudad: string;
  lat: number;
  lng: number;
  temp: number;     // °C
  humedad: number;  // %
  lluvia: number;   // mm
};

export type Alerta = {
  nivel: "alto" | "medio" | "bajo";
  texto: string;
};

export const ciudades: Clima[] = [
  { ciudad: "Ciudad de Guatemala", lat: 14.63, lng: -90.51, temp: 24, humedad: 65, lluvia: 12 },
  { ciudad: "Tokio", lat: 35.68, lng: 139.69, temp: 18, humedad: 55, lluvia: 3 },
  { ciudad: "Lima", lat: -12.04, lng: -77.04, temp: 20, humedad: 80, lluvia: 1 },
  { ciudad: "Londres", lat: 51.5, lng: -0.12, temp: 9, humedad: 78, lluvia: 8 },
];

export const alertas: Record<string, Alerta> = {
  "Ciudad de Guatemala": { nivel: "alto", texto: "Riesgo de inundación por lluvias intensas" },
  "Tokio": { nivel: "bajo", texto: "Sin riesgos detectados" },
  "Lima": { nivel: "medio", texto: "Humedad elevada, posible neblina" },
  "Londres": { nivel: "medio", texto: "Lluvias moderadas en las próximas 48 h" },
};

export const insights: Record<string, string> = {
  "Ciudad de Guatemala": "La precipitación está 18% por encima del promedio mensual.",
  "Tokio": "Condiciones estables. Temperatura dentro del promedio.",
  "Lima": "Humedad alta típica de la temporada; sin anomalías graves.",
  "Londres": "Se espera que continúen las lluvias ligeras durante la semana.",
};
export type PuntoLluvia = { dia: string; mm: number };

export const lluviaSemanal: Record<string, PuntoLluvia[]> = {
  "Ciudad de Guatemala": [
    { dia: "Lun", mm: 5 }, { dia: "Mar", mm: 12 }, { dia: "Mié", mm: 20 },
    { dia: "Jue", mm: 15 }, { dia: "Vie", mm: 8 }, { dia: "Sáb", mm: 3 }, { dia: "Dom", mm: 12 },
  ],
  "Tokio": [
    { dia: "Lun", mm: 0 }, { dia: "Mar", mm: 2 }, { dia: "Mié", mm: 1 },
    { dia: "Jue", mm: 4 }, { dia: "Vie", mm: 0 }, { dia: "Sáb", mm: 1 }, { dia: "Dom", mm: 3 },
  ],
  "Lima": [
    { dia: "Lun", mm: 0 }, { dia: "Mar", mm: 0 }, { dia: "Mié", mm: 1 },
    { dia: "Jue", mm: 0 }, { dia: "Vie", mm: 1 }, { dia: "Sáb", mm: 0 }, { dia: "Dom", mm: 1 },
  ],
  "Londres": [
    { dia: "Lun", mm: 6 }, { dia: "Mar", mm: 9 }, { dia: "Mié", mm: 4 },
    { dia: "Jue", mm: 11 }, { dia: "Vie", mm: 7 }, { dia: "Sáb", mm: 2 }, { dia: "Dom", mm: 8 },
  ],
};