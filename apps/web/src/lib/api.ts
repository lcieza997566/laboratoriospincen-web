/**
 * Cliente de API para DiptoKill
 * Usa la variable de entorno PUBLIC_API_URL configurada en Vercel
 */

const API_BASE_URL = import.meta.env.PUBLIC_API_URL || 'https://institucional.laboratoriospincen.com.ar/api';
const APP_API_KEY = import.meta.env.PUBLIC_APP_API_KEY || '';

export interface ApiClientOptions {
  headers?: Record<string, string>;
}

async function apiRequest(
  endpoint: string,
  options: ApiClientOptions = {}
): Promise<Response> {
  const url = `${API_BASE_URL}${endpoint}`;
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  // Agregar API key si está configurada
  if (APP_API_KEY) {
    headers['X-API-Key'] = APP_API_KEY;
  }

  const response = await fetch(url, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorText = await response.text().catch(() => 'Error desconocido');
    throw new Error(`API Error ${response.status}: ${errorText}`);
  }

  return response;
}

export async function apiGet(endpoint: string, options?: ApiClientOptions): Promise<any> {
  const response = await apiRequest(endpoint, { ...options, method: 'GET' });
  return response.json();
}

export async function apiPost(endpoint: string, body: any, options?: ApiClientOptions): Promise<any> {
  const response = await apiRequest(endpoint, {
    ...options,
    method: 'POST',
    body: JSON.stringify(body),
  });
  return response.json();
}

// Endpoints específicos
export const api = {
  health: () => apiGet('/health'),
  catalog: () => apiGet('/catalog'),
  quote: (body: { items: Array<{product_id: string; quantity: number}>; shipping_method?: string; payment_method?: string }) =>
    apiPost('/quote', body),
  orders: (body: any) => apiPost('/orders', body),
  order: (code: string, token: string) =>
    apiGet(`/orders/${code}`, { headers: { 'X-Order-Token': token } }),
  privacy: () => apiGet('/privacy'),
};