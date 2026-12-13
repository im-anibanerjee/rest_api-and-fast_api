import { useEffect, useState } from "react";

// loads data when a page opens, and again whenever one of deps changes (react doc 05 section 4: a custom hook)
export function useLoad<T>(load: () => Promise<T>, deps: unknown[]) {
  // three pieces of state: the data, an error message, and whether we're waiting (react doc 03 section 5)
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  // bumping this number re-runs the effect, which is how reload() works
  const [attempt, setAttempt] = useState(0);

  // runs after render, and again when deps change (react doc 03 sections 1 and 2)
  useEffect(() => {
    let stale = false;
    setLoading(true);
    load()
      .then((result) => {
        if (!stale) {
          setData(result);
          setError(null);
        }
      })
      .catch((err: Error) => {
        if (!stale) setError(err.message);
      })
      .finally(() => {
        if (!stale) setLoading(false);
      });
    // cleanup: if deps change before the answer arrives, ignore the old answer (react doc 03 section 3)
    return () => {
      stale = true;
    };
    // deps come from the page that calls this hook: when any of them changes, the data loads again
  }, [...deps, attempt]);

  return { data, error, loading, reload: () => setAttempt((n) => n + 1), setData };
}
