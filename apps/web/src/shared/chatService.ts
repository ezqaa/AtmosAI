export type Mensaje = {
  id: number;
  autor: "usuario" | "ia";
  texto: string;
};

type Contexto = {
  ciudad: string | null;
  idioma: string;
};


/**
 * ÚNICO punto de contacto con la IA.
 */
export async function enviarMensaje(
  pregunta: string,
  contexto: Contexto
): Promise<string> {
  // ---- VERSIÓN SIMULADA (borrar cuando haya backend) ----
  await new Promise((r) => setTimeout(r, 900));
  const lugar = contexto.ciudad ? ` sobre ${contexto.ciudad}` : "";
  return `(Respuesta simulada${lugar}) Recibí tu pregunta: "${pregunta}". Pronto estaré conectado al backend.`;

  // ---- VERSIÓN REAL----
  // const token = await auth.currentUser?.getIdToken();
  // const r = await fetch(`${import.meta.env.VITE_API_URL}/api/chat`, {
  //body: JSON.stringify({
  //message: pregunta,
  //city: contexto.ciudad,
  //lang: contexto.idioma,

  //   method: "POST",
  //   headers: {
  //     "Content-Type": "application/json",
  //     Authorization: `Bearer ${token}`,
  //   },
  //   body: JSON.stringify({ message: pregunta, city: contexto.ciudad }),
  // });
  // if (!r.ok) throw new Error("Error del servidor");
  // const data = await r.json();
  // return data.reply;
}