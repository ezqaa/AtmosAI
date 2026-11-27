import { useState} from "react";
import type { ReactNode } from "react";
import "./Layout.css";
import { useTranslation } from "react-i18next";

type LayoutProps = {
  cards: ReactNode;
  chart?: ReactNode;
};

export default function Layout({ cards, chart }: LayoutProps) {
  const { t } = useTranslation();

  return (
    <section className="layout" id="datos">
      <h2 className="layout__title">{t("datos.titulo")}</h2>
      <div className="layout__cards">{cards}</div>
      {chart}
    </section>
  );
}

 export function Welcome({ nombre }: { nombre: string }) {
  const { t } = useTranslation();
  return (
    <>
     <div className="bienvenida">{t("welcome.saludo")} {nombre}</div>
<p>{t("welcome.pregunta")}</p>
    </>
  );
}
export function Infodetallada() {
  const { t } = useTranslation();
  const [abrir, setAbrir] = useState(false);

  return (
    <>
      <button className="btn-info" onClick={() => setAbrir(true)}>
        {t("info.boton")}
      </button>

      {abrir && (
        <div className="fondoinfo" onClick={() => setAbrir(false)}>
          <div className="info-detallada" onClick={(e) => e.stopPropagation()}>
            <h2>{t("info.titulo")}</h2>
            <p>{t("info.intro")}</p>
            <ul>
              <li>{t("info.i1")}</li>
              <li>{t("info.i2")}</li>
              <li>{t("info.i3")}</li>
              <li>{t("info.i4")}</li>
              <li>{t("info.i5")}</li>
              <li>{t("info.i6")}</li>
            </ul>
            <button onClick={() => setAbrir(false)}>{t("info.cerrar")}</button>
          </div>
        </div>
      )}
    </>
  );
}