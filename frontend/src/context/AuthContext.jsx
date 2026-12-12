
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState
} from "react";

import axios from "axios";

const AuthContext = createContext(null);

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:5000";

export function AuthProvider({ children }) {

  const [user, setUser] = useState(null);

  const [token, setToken] = useState(
    () => localStorage.getItem("solarguard-token")
  );

  const [loading, setLoading] = useState(true);

  // Logout user.
  const logout = useCallback(() => {

    localStorage.removeItem("solarguard-token");

    setToken(null);
    setUser(null);

  }, []);

  // Refresh user information.
  const refreshUser = useCallback(async (accessToken) => {

    const response = await axios.get(
      `${API_URL}/api/auth/me`,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`
        }
      }
    );

    setUser(response.data.user);

    return response.data.user;

  }, []);

  // Verify existing login session.
  useEffect(() => {

    let active = true;

    const verifySession = async () => {

      if (!token) {
        setLoading(false);
        return;
      }

      try {

        const response = await axios.get(
          `${API_URL}/api/auth/me`,
          {
            headers: {
              Authorization: `Bearer ${token}`
            }
          }
        );

        if (active) {
          setUser(response.data.user);
        }

      } catch (error) {

        if (active) {

          localStorage.removeItem("solarguard-token");

          setToken(null);
          setUser(null);

        }

      } finally {

        if (active) {
          setLoading(false);
        }

      }
    };

    verifySession();

    return () => {
      active = false;
    };

  }, [token]);

  // Register a new account.
  const register = async (name, email, phone_number, password) => {

    const response = await axios.post(
      `${API_URL}/api/auth/register`,
      {
        name,
        email,
        phone_number,
        password
      }
    );

    return response.data;
  };

  // Login using email OR phone number.
  const login = async (identifier, password) => {

    const response = await axios.post(
      `${API_URL}/api/auth/login`,
      {
        identifier,
        password
      }
    );

    const accessToken = response.data.access_token;

    localStorage.setItem("solarguard-token", accessToken);

    setToken(accessToken);
    setUser(response.data.user);

    return response.data;
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        register,
        login,
        logout,
        refreshUser,
        isAuthenticated: Boolean(token && user)
      }}
    >
      {children}
    </AuthContext.Provider>
  );

}

export function useAuth() {

  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;

}
