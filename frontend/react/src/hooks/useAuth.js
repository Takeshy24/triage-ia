import { useEffect, useState } from 'react';

export function useAuth() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Simular verificación de autenticación
    const checkAuth = () => {
      try {
        const storedUser = localStorage.getItem('triage_user');
        if (storedUser) {
          setUser(JSON.parse(storedUser));
        }
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    checkAuth();
  }, []);

  const login = async (username, password) => {
    try {
      // Aquí iría la llamada real a la API
      const credentials = btoa(`${username}:${password}`);
      const response = await fetch('http://localhost:5000/api/dashboard/operacional', {
        headers: {
          'Authorization': `Basic ${credentials}`
        }
      });

      if (response.ok) {
        const userData = { username, role: 'medico' };
        localStorage.setItem('triage_user', JSON.stringify(userData));
        setUser(userData);
        return true;
      }
      return false;
    } catch (err) {
      setError(err.message);
      return false;
    }
  };

  const logout = () => {
    localStorage.removeItem('triage_user');
    setUser(null);
  };

  return { user, loading, error, login, logout };
}