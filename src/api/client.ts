interface ImportMetaEnv {
  readonly VITE_API_BASE_URL?: string;
  readonly [key: string]: string | boolean | undefined;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

type RequestConfig = RequestInit & {
  params?: Record<string, unknown>;
};

const baseURL =
  (import.meta as unknown as { env: ImportMetaEnv }).env.VITE_API_BASE_URL ||
  "http://127.0.0.1:5000/api";

const request = async <T = unknown>(
  method: string,
  url: string,
  data?: unknown,
  config: RequestConfig = {},
) => {
  const { params, headers: configHeaders, ...requestConfig } = config;
  const requestUrl = new URL(url, `${baseURL.replace(/\/$/, "")}/`);

  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        requestUrl.searchParams.set(key, String(value));
      }
    });
  }

  const headers = new Headers({
    "Content-Type": "application/json",
    ...configHeaders,
  });

  const response = await fetch(requestUrl.toString(), {
    ...requestConfig,
    method,
    headers,
    body:
      data === undefined
        ? requestConfig.body
        : JSON.stringify(data),
  });

  if (!response.ok) {
    throw new Error(`Request failed with status ${response.status}`);
  }

  const responseData =
    response.status === 204
      ? undefined
      : await response.json().catch(() => undefined);

  return {
    data: responseData as T,
    status: response.status,
    statusText: response.statusText,
    headers: response.headers,
  };
};

export const apiClient = {
  get: <T = unknown>(url: string, config?: RequestConfig) =>
    request<T>("GET", url, undefined, config),
  post: <T = unknown>(url: string, data?: unknown, config?: RequestConfig) =>
    request<T>("POST", url, data, config),
  put: <T = unknown>(url: string, data?: unknown, config?: RequestConfig) =>
    request<T>("PUT", url, data, config),
  patch: <T = unknown>(url: string, data?: unknown, config?: RequestConfig) =>
    request<T>("PATCH", url, data, config),
  delete: <T = unknown>(url: string, config?: RequestConfig) =>
    request<T>("DELETE", url, undefined, config),
};