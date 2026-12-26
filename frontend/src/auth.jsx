import { createContext, useContext, useState } from "react";
import { authApi, SESSION_KEY } from "./api";

const AuthContext = createContext(null);

function readSession() {
  try {
    const session = JSON.parse(localStorage.getItem(SESSION_KEY) || "null");
    return session?.token ? session : null;
  } catch {
    return null;
  }
}

// Session = { token, user }. The token comes from the backend (JWT).
export function AuthProvider({ children }) {
  const [session, setSession] = useState(readSession);

  const save = (data) => {
    const next = { token: data.access_token, user: data.user };
    localStorage.setItem(SESSION_KEY, JSON.stringify(next));
    setSession(next);
  };

  const login = async (email, password) => save(await authApi.login(email, password));
  const register = async (name, email, password) => save(await authApi.register(name, email, password));

  const logout = () => {
    // Stateless JWTs cannot be revoked on the server, so the client just discards the token.
    localStorage.removeItem(SESSION_KEY);
    setSession(null);
  };

  return (
    <AuthContext.Provider value={{ user: session?.user ?? null, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
