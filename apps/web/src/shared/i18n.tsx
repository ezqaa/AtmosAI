import i18n from "i18next";
import { initReactI18next } from "react-i18next";

const resources = {
  es: {
    translation: {
      nav: { inicio: "Inicio", datos: "Datos", alertas: "Alertas", contacto: "Contáctanos" },
      hero: {
        titulo1: "Liderando la era de la",
        titulo2: "inteligencia ambiental",
        titulo3: "con IA.",
        descripcion:
          "Monitoreamos datos meteorológicos y de precipitación a escala mundial para detectar anomalías, predecir riesgos y enviar alertas locales.",
      },
      welcome: { saludo: "Bienvenido", pregunta: "¿En qué te puede ayudar hoy AtmosAI?" },
      info: {
        boton: "Esto te ofrece AtmosAI",
        titulo: "AtmosAI",
        intro: "Plataforma de inteligencia ambiental con IA avanzada",
        i1: "Mostrar datos meteorológicos mundiales en tiempo real",
        i2: "Analizar la precipitación y sus patrones",
        i3: "Detectar anomalías y prevenir riesgos",
        i4: "Enviar y explicar alertas locales",
        i5: "Promover educación ambiental",
        i6: "Apto para todas las edades",
        cerrar: "Cerrar",
      },
      chat: { placeholder: "Chatea con AtmosAI", enviar: "Enviar", escribiendo: "Escribiendo…" },
      datos: {
        titulo: "Datos en tiempo real",
        haceClic: "Haz clic en una ciudad del mapa para ver sus datos",
        clima: "Clima en",
        humedad: "Humedad",
        precipitacion: "Precipitación",
        acumulado: "Acumulado reciente",
        alerta: "Alerta",
        insight: "Insight de IA",
        semanal: "Precipitación semanal en",
      },
      niveles: { alto: "alto", medio: "medio", bajo: "bajo" },
      sesion: { cerrar: "Cerrar sesión" },
    },
  },
  en: {
    translation: {
      nav: { inicio: "Home", datos: "Data", alertas: "Alerts", contacto: "Contact us" },
      hero: {
        titulo1: "Leading the era of",
        titulo2: "environmental intelligence",
        titulo3: "with AI.",
        descripcion:
          "We monitor weather and precipitation data worldwide to detect anomalies, predict risks and send local alerts.",
      },
      welcome: { saludo: "Welcome", pregunta: "How can AtmosAI help you today?" },
      info: {
        boton: "What AtmosAI offers",
        titulo: "AtmosAI",
        intro: "Environmental intelligence platform with advanced AI",
        i1: "Show worldwide weather data in real time",
        i2: "Analyze precipitation and its patterns",
        i3: "Detect anomalies and prevent risks",
        i4: "Send and explain local alerts",
        i5: "Promote environmental education",
        i6: "Suitable for all ages",
        cerrar: "Close",
      },
      chat: { placeholder: "Chat with AtmosAI", enviar: "Send", escribiendo: "Typing…" },
      datos: {
        titulo: "Real-time data",
        haceClic: "Click a city on the map to see its data",
        clima: "Weather in",
        humedad: "Humidity",
        precipitacion: "Precipitation",
        acumulado: "Recent accumulation",
        alerta: "Alert",
        insight: "AI Insight",
        semanal: "Weekly precipitation in",
      },
      niveles: { alto: "high", medio: "medium", bajo: "low" },
      sesion: { cerrar: "Log out" },
    },
  },
  zh: {
    translation: {
      nav: { inicio: "首页", datos: "数据", alertas: "警报", contacto: "联系我们" },
      hero: {
        titulo1: "引领",
        titulo2: "环境智能",
        titulo3: "的人工智能时代。",
        descripcion: "我们监测全球气象和降水数据，检测异常、预测风险并发送本地警报。",
      },
      welcome: { saludo: "欢迎", pregunta: "今天 AtmosAI 能帮您什么？" },
      info: {
        boton: "AtmosAI 能做什么",
        titulo: "AtmosAI",
        intro: "基于先进人工智能的环境智能平台",
        i1: "实时显示全球气象数据",
        i2: "分析降水及其规律",
        i3: "检测异常并预防风险",
        i4: "发送并解释本地警报",
        i5: "推广环境教育",
        i6: "适合所有年龄",
        cerrar: "关闭",
      },
      chat: { placeholder: "与 AtmosAI 聊天", enviar: "发送", escribiendo: "正在输入…" },
      datos: {
        titulo: "实时数据",
        haceClic: "点击地图上的城市查看数据",
        clima: "天气：",
        humedad: "湿度",
        precipitacion: "降水量",
        acumulado: "近期累计",
        alerta: "警报",
        insight: "AI 洞察",
        semanal: "每周降水量：",
      },
      niveles: { alto: "高", medio: "中", bajo: "低" },
      sesion: { cerrar: "退出登录" },
    },
  },
};

i18n.use(initReactI18next).init({
  resources,
  lng: localStorage.getItem("idioma") || "es",
  fallbackLng: "es",
  interpolation: { escapeValue: false },
});

i18n.on("languageChanged", (l) => localStorage.setItem("idioma", l));

export default i18n;