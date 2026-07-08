import { useCallback, useEffect, useState } from "react";

export type Theme = "light" | "dark";

/**
 * Applies/removes the `dark` class on <html>. Defaults to the user's OS
 * preference on first load, then toggles in-memory for the session.
 */
export function useTheme() {
  const [theme, setTheme] = useState<Theme>(() =>
    window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light"
  );

  useEffect(() => {
    const root = document.documentElement;
    if (theme === "dark") {
      root.classList.add("dark");
    } else {
      root.classList.remove("dark");
    }
  }, [theme]);

  const toggle = useCallback(() => {
    setTheme((prev) => (prev === "dark" ? "light" : "dark"));
  }, []);

  return { theme, toggle };
}
