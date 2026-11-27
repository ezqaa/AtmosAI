import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { enviarMensaje, type Mensaje } from "../../shared/chatService";
import "./ChatBar.css";

type Props = { ciudad: string | null };

export default function ChatBar({ ciudad }: Props) {
  const { t, i18n } = useTranslation();
  const [mensajes, setMensajes] = useState<Mensaje[]>([]);
  const [texto, setTexto] = useState("");
  const [cargando, setCargando] = useState(false);
  const finRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    finRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [mensajes, cargando]);

  async function enviar() {
    const pregunta = texto.trim();
    if (!pregunta || cargando) return;

    setMensajes((m) => [...m, { id: Date.now(), autor: "usuario", texto: pregunta }]);
    setTexto("");
    setCargando(true);

    try {
      const respuesta = await enviarMensaje(pregunta, {
        ciudad,
        idioma: i18n.resolvedLanguage ?? "es",
      });
      setMensajes((m) => [...m, { id: Date.now() + 1, autor: "ia", texto: respuesta }]);
    } catch {
      setMensajes((m) => [
        ...m,
        { id: Date.now() + 1, autor: "ia", texto: "⚠️ Error" },
      ]);
    } finally {
      setCargando(false);
    }
  }

  return (
    <section className="chat">
      {(mensajes.length > 0 || cargando) && (
        <div className="chat__mensajes">
          {mensajes.map((m) => (
            <div key={m.id} className={`chat__burbuja chat__burbuja--${m.autor}`}>
              {m.texto}
            </div>
          ))}
          {cargando && (
            <div className="chat__burbuja chat__burbuja--ia">{t("chat.escribiendo")}</div>
          )}
          <div ref={finRef} />
        </div>
      )}

      <div className="chat__barra">
        <input
          type="text"
          placeholder={t("chat.placeholder")}
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && enviar()}
        />
        <button onClick={enviar} disabled={cargando || !texto.trim()}>
          {t("chat.enviar")}
        </button>
      </div>
    </section>
  );
}