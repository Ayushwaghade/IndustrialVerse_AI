"use client";
import React, { createContext, useContext, useState, useEffect, useCallback } from "react";
import {
  UserProfile,
  loginUser,
  registerUser,
  demoLoginUser,
  getMe,
  LoginPayload,
  RegisterPayload,
} from "@/lib/api";

interface AuthContextType {
  user: UserProfile | null;
  token: string | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (payload: LoginPayload) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<void>;
  loginDemo: () => Promise<void>;
  logout: () => void;
  error: string;
  clearError: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const TOKEN_STORAGE_KEY = "industrialverse_token";

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string>("");

  const clearError = useCallback(() => setError(""), []);

  // Check saved JWT token on mount
  useEffect(() => {
    const savedToken = typeof window !== "undefined" ? localStorage.getItem(TOKEN_STORAGE_KEY) : null;
    if (!savedToken) {
      setIsLoading(false);
      return;
    }

    setToken(savedToken);
    getMe()
      .then((res) => {
        setUser(res.data);
      })
      .catch(() => {
        // Token expired or invalid
        if (typeof window !== "undefined") {
          localStorage.removeItem(TOKEN_STORAGE_KEY);
        }
        setToken(null);
        setUser(null);
      })
      .finally(() => {
        setIsLoading(false);
      });
  }, []);

  const login = useCallback(async (payload: LoginPayload) => {
    setIsLoading(true);
    setError("");
    try {
      const res = await loginUser(payload);
      const access_token = res.data.access_token;
      if (typeof window !== "undefined") {
        localStorage.setItem(TOKEN_STORAGE_KEY, access_token);
      }
      setToken(access_token);
      setUser(res.data.user);
    } catch (err: any) {
      const msg = err?.response?.data?.detail || "Invalid credentials. Please try again.";
      setError(msg);
      throw new Error(msg);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const register = useCallback(async (payload: RegisterPayload) => {
    setIsLoading(true);
    setError("");
    try {
      const res = await registerUser(payload);
      const access_token = res.data.access_token;
      if (typeof window !== "undefined") {
        localStorage.setItem(TOKEN_STORAGE_KEY, access_token);
      }
      setToken(access_token);
      setUser(res.data.user);
    } catch (err: any) {
      const msg = err?.response?.data?.detail || "Registration failed. Please check inputs.";
      setError(msg);
      throw new Error(msg);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const loginDemo = useCallback(async () => {
    setIsLoading(true);
    setError("");
    try {
      const res = await demoLoginUser();
      const access_token = res.data.access_token;
      if (typeof window !== "undefined") {
        localStorage.setItem(TOKEN_STORAGE_KEY, access_token);
      }
      setToken(access_token);
      setUser(res.data.user);
    } catch (err: any) {
      const msg = err?.response?.data?.detail || "Demo access failed. Please try again.";
      setError(msg);
      throw new Error(msg);
    } finally {
      setIsLoading(false);
    }
  }, []);

  const logout = useCallback(() => {
    if (typeof window !== "undefined") {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
    setToken(null);
    setUser(null);
    setError("");
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isLoading,
        isAuthenticated: !!user && !!token,
        login,
        register,
        loginDemo,
        logout,
        error,
        clearError,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
