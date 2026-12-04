import { getRuntimeConfig } from "../runtimeConfig";

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
  ) {
    super(message);
  }
}

/** The API's base URL: from the runtime settings, else port 8000 on the page's host (development). */
export function apiBaseUrl(): string {
  return (
    getRuntimeConfig()?.apiUrl ||
    `http://${typeof window !== "undefined" ? window.location.hostname : "localhost"}:8000`
  ).replace(/\/$/, "");
}

export async function postJson<T>(path: string, body: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${apiBaseUrl()}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new ApiError("Unable to reach the server. Please try again.", 0);
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ApiError(
      data?.detail || "The request could not be completed. Please try again.",
      response.status,
    );
  }
  if (!data) throw new ApiError("The server returned an invalid response.", 0);
  return data as T;
}

export interface Registration {
  fullName: string;
  email: string;
  realName?: string;
  workName?: string;
  requestId: string;
}

export async function registerPhotoUser(data: Registration): Promise<string> {
  for (let attempt = 0; ; attempt += 1) {
    try {
      const result = await postJson<{ orderNumber: string }>(
        "/photo/register",
        data,
      );
      if (!/^[1-9]\d*$/.test(result.orderNumber))
        throw new ApiError("Missing order number.", 0);
      return result.orderNumber;
    } catch (error) {
      if (
        !(error instanceof ApiError) ||
        ![0, 503].includes(error.status) ||
        attempt >= 4
      )
        throw error;
      await new Promise((resolve) => setTimeout(resolve, 800 * 2 ** attempt));
    }
  }
}

export async function generateCaricature(
  orderNumber: string,
  photoBase64: string,
): Promise<void> {
  const result = await postJson<{
    ok: boolean;
    orderNumber: string;
    storedInSql: boolean;
  }>("/photo/generate-caricature", { orderNumber, photoBase64 });
  if (!result.ok || !result.storedInSql || result.orderNumber !== orderNumber) {
    throw new ApiError(
      "The caricature has not been saved. Please try again.",
      0,
    );
  }
}

export const submitDrawing = (userId: string, requestId: string) =>
  postJson<{ ok: boolean; status: string }>("/robot/submit-number", {
    user_id: userId,
    request_id: requestId,
  });

export function createRequestId(): string {
  if (typeof crypto.randomUUID === "function") return crypto.randomUUID();
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = (bytes[6] & 15) | 64;
  bytes[8] = (bytes[8] & 63) | 128;
  const hex = Array.from(bytes, (byte) =>
    byte.toString(16).padStart(2, "0"),
  ).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}
