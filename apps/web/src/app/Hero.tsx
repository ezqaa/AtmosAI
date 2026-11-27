import type { ReactNode } from "react";
import "./Hero.css";
import { useTranslation } from "react-i18next"; 
import LanguageSwitcher from "./LanguageSwitcher";

type HeroProps = {
  map: ReactNode;
  actions: ReactNode;
};

export default function Hero({ map, actions }: HeroProps) {
  const { t } = useTranslation();

  return (
    <section className="hero">
      <nav className="hero__nav">
        <span className="hero__logo">AtmosAI</span>
        <ul>
          <li><a href="#inicio">{t("nav.inicio")}</a></li>
          <li><a href="#datos">{t("nav.datos")}</a></li>
          <li><a href="#datos">{t("nav.alertas")}</a></li>
        </ul>
        <LanguageSwitcher />
        <a className="hero__contact" href="#datos">{t("nav.contacto")}</a>
      </nav>

      <div className="hero__content" id="inicio">
        <div className="hero__text">
          <h1>
            {t("hero.titulo1")} <span>{t("hero.titulo2")}</span> {t("hero.titulo3")}
          </h1>
          <p>{t("hero.descripcion")}</p>
          <div className="hero__actions">{actions}</div>
        </div>

        <div className="hero__map">{map}</div>
      </div>
    </section>
  );
}
