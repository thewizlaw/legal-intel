const API_BASE_URL = "http://127.0.0.1:8000";

export async function searchBNS(
  query,
  candidates = 50,
  limit = 10
) {
  const params = new URLSearchParams({
    q: query,
    candidates: String(candidates),
    limit: String(limit),
  });

  const response = await fetch(
    `${API_BASE_URL}/search/bns?${params.toString()}`
  );

  if (!response.ok) {
    throw new Error(
      `Search failed: ${response.status}`
    );
  }

  return response.json();
}