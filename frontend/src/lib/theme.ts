export type ThemeMode = "dark" | "light" | "system";

export const THEME_STORAGE_KEY = "sentimentai.theme.v1";

export function readThemePreference(): ThemeMode {
  try {
    const stored = localStorage.getItem(THEME_STORAGE_KEY);
    return stored === "dark" || stored === "light" || stored === "system" ? stored : "system";
  } catch {
    return "system";
  }
}

export function applyThemePreference(theme: ThemeMode): void {
  document.documentElement.dataset.theme = theme;
  try {
    localStorage.setItem(THEME_STORAGE_KEY, theme);
  } catch {
    // Theme selection still applies for the current session when storage is unavailable.
  }
}
