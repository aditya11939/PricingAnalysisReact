const baseURL =
  (import.meta as ImportMeta & { env: { VITE_API_BASE_URL?: string } }).env.VITE_API_BASE_URL
  || "http://127.0.0.1:5000/api";

const request = async <T = unknown>(
  method: string,
  url: string,
  data?: unknown,
): Promise<{ data: T }> => {
  const response = await fetch(`${baseURL}${url}`, {
    method,
    headers: {
      "Content-Type": "application/json",
    },
    body: data === undefined ? undefined : JSON.stringify(data),
  });

  if (!response.ok) {
    throw new Error(`Request failed with status ${response.status}`);
  }

  const contentType = response.headers.get("Content-Type") || "";
  const responseData = contentType.includes("application/json")
    ? await response.json()
    : await response.text();

  return { data: responseData as T };
};

export const apiClient = {
  get: <T = unknown>(url: string) => request<T>("GET", url),
  post: <T = unknown>(url: string, data?: unknown) =>
    request<T>("POST", url, data),
  put: <T = unknown>(url: string, data?: unknown) =>
    request<T>("PUT", url, data),
  patch: <T = unknown>(url: string, data?: unknown) =>
    request<T>("PATCH", url, data),
  delete: <T = unknown>(url: string) => request<T>("DELETE", url),
};