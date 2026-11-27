import { useState } from "react";
import {
  signInWithPopup,
  signInWithEmailAndPassword,
  createUserWithEmailAndPassword,
} from "firebase/auth";
import { auth, googleProvider } from "../shared/firebase";
import "./Login.css";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [modoRegistro, setModoRegistro] = useState(false);
  const [error, setError] = useState("");
  const [cargando, setCargando] = useState(false);

  async function entrarConCorreo() {
    setError("");
    setCargando(true);
    try {
      if (modoRegistro) {
        await createUserWithEmailAndPassword(auth, email, password);
      } else {
        await signInWithEmailAndPassword(auth, email, password);
      }
    } catch (e) {
      setError(traducirError((e as { code?: string }).code));
    } finally {
      setCargando(false);
    }
  }

  async function entrarConGoogle() {
    setError("");
    try {
      await signInWithPopup(auth, googleProvider);
    } catch (e) {
      setError(traducirError((e as { code?: string }).code));
    }
  }

  return (
    <div className="login">
      <div className="login__card">
        <h1>🌦️ AtmosAI</h1>
        <p className="login__sub">
          {modoRegistro ? "Crea tu cuenta" : "Inicia sesión para continuar"}
        </p>

        <button className="login__google" onClick={entrarConGoogle}>
          Continuar con Google
        </button>

        <div className="login__sep">o</div>

        <input
          type="email"
          placeholder="Correo electrónico"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
        <input
          type="password"
          placeholder="Contraseña (mínimo 6 caracteres)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        {error && <p className="login__error">{error}</p>}

        <button
          className="login__main"
          onClick={entrarConCorreo}
          disabled={cargando || !email || !password}
        >
          {cargando ? "Cargando..." : modoRegistro ? "Registrarme" : "Entrar"}
        </button>

        <button className="login__link" onClick={() => setModoRegistro(!modoRegistro)}>
          {modoRegistro ? "¿Ya tienes cuenta? Inicia sesión" : "¿No tienes cuenta? Regístrate"}
        </button>
      </div>
    </div>
  );
}

function traducirError(code?: string) {
  switch (code) {
    case "auth/invalid-credential":
    case "auth/wrong-password":
    case "auth/user-not-found":
      return "Correo o contraseña incorrectos.";
    case "auth/email-already-in-use":
      return "Ese correo ya está registrado.";
    case "auth/weak-password":
      return "La contraseña debe tener al menos 6 caracteres.";
    case "auth/invalid-email":
      return "El correo no es válido.";
    case "auth/popup-closed-by-user":
      return "Cerraste la ventana de Google.";
    case "auth/unauthorized-domain":
      return "Dominio no autorizado en Firebase.";
    default:
      return "No se pudo iniciar sesión. Inténtalo de nuevo.";
  }
}