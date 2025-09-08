// ui/src/lib/api.js
export async function recommend(question) {

  const url = `/api/recommend`;

  console.log(">> Fetching:", url);

  // timeout 45s
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort("timeout"), 45000);

  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
      signal: ctrl.signal,
    });
    if (!res.ok) throw new Error(await res.text().catch(() => `HTTP ${res.status}`));
    return res.json();
  } finally {
    clearTimeout(t);
  }
}
