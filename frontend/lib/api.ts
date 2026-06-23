export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function automadevFetch<T>(
  path: string,
  options: RequestInit = {},
  role = "devops_admin"
): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "X-Automadev-Role": role,
      ...(options.headers || {})
    }
  });

  if (!response.ok) {
    const body = await response.text();
    throw new Error(body || `Request failed with ${response.status}`);
  }

  return response.json() as Promise<T>;
}
