"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import type { UserRole } from "@/lib/types";

interface AppContextValue {
  role: UserRole;
  setRole: (role: UserRole) => void;
  dark: boolean;
  toggleTheme: () => void;
  hydrated: boolean;
}

const AppContext = createContext<AppContextValue>({
  role: "Employee",
  setRole: () => {},
  dark: false,
  toggleTheme: () => {},
  hydrated: false,
});

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [role, setRoleState] = useState<UserRole>("Employee");
  const [dark, setDark] = useState<boolean>(false);
  const [hydrated, setHydrated] = useState<boolean>(false);

  useEffect(() => {
    const savedRole = window.localStorage.getItem("peopleops_role") as UserRole | null;
    if (savedRole && ["Employee", "Manager - Engineering", "HR Admin"].includes(savedRole)) {
      setRoleState(savedRole);
    }
    const savedTheme = window.localStorage.getItem("peopleops_theme");
    const isDark = savedTheme === "dark";
    setDark(isDark);
    document.documentElement.classList.toggle("dark", isDark);
    setHydrated(true);
  }, []);

  const setRole = (nextRole: UserRole) => {
    setRoleState(nextRole);
    window.localStorage.setItem("peopleops_role", nextRole);
  };

  const toggleTheme = () => {
    setDark((prev) => {
      const next = !prev;
      document.documentElement.classList.toggle("dark", next);
      window.localStorage.setItem("peopleops_theme", next ? "dark" : "light");
      return next;
    });
  };

  return (
    <AppContext.Provider value={{ role, setRole, dark, toggleTheme, hydrated }}>
      {children}
    </AppContext.Provider>
  );
}

export function useAppContext() {
  return useContext(AppContext);
}
