import { ciudades, alertas, insights, lluviaSemanal } from "./mockData";
import type { PuntoLluvia } from "./mockData";

export type Resumen = {
  ciudad: string;
  temp: number;
  humedad: number;
  lluvia: number;
  alerta: { nivel: "alto" | "medio" | "bajo"; texto: string };
  insight: string;
  lluvia_semanal: PuntoLluvia[];
};

export type Punto = { ciudad: string; lat: number; lng: number };

export async function obtenerResumen(p: Punto): Promise<Resumen> {
  try {
    const url =
      `${import.meta.env.VITE_API_URL}/summary` +
      `?latitude=${p.lat}&longitude=${p.lng}&city=${encodeURIComponent(p.ciudad)}`;
    const r = await fetch(url);
    if (!r.ok) throw new Error("Error del servidor");
    const d = await r.json();
    return { ...d, ciudad: p.ciudad };
  } catch {
    // Respaldo: datos de prueba
    const c = ciudades.find((x) => x.ciudad === p.ciudad);
    return {
      ciudad: p.ciudad,
      temp: c?.temp ?? 0,
      humedad: c?.humedad ?? 0,
      lluvia: c?.lluvia ?? 0,
      alerta: alertas[p.ciudad] ?? { nivel: "bajo", texto: "-" },
      insight: insights[p.ciudad] ?? "-",
      lluvia_semanal: lluviaSemanal[p.ciudad] ?? [],
    };
  }
}