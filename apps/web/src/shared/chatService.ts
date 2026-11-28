export type Mensaje = {
  id: number;
  autor: "usuario" | "ia";
  texto: string;
};

type Contexto = {
  ciudad: string | null;
  idioma: string;
};

export async function enviarMensaje(
  pregunta: string,
  contexto: Contexto
): Promise<string> {
  const response = await fetch(`${import.meta.env.VITE_API_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message: pregunta,
      city: contexto.ciudad,
      lang: contexto.idioma,
    }),
  });
  if (!response.ok) throw new Error("Error del servidor");
  const data = await response.json();
  return data.reply;
}