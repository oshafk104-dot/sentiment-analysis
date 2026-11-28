import { getCurrentUser as requestCurrentUser, loginAccount, logoutAccount, registerAccount } from "../api/client";
import { saveAccessToken } from "./tokenStorage";

export type LoginCredentials = { email: string; password: string };
export type RegistrationDetails = { fullName: string; email: string; password: string };

export async function login(credentials: LoginCredentials): Promise<void> {
  const response = await loginAccount(credentials.email, credentials.password);
  if (response.token_type.toLowerCase() !== "bearer") {
    throw new Error("The authentication service returned an unsupported token type.");
  }
  saveAccessToken(response.access_token, response.expires_in);
}

export function register(details: RegistrationDetails): Promise<void> {
  return registerAccount(details.fullName, details.email, details.password);
}

export function getCurrentUser(): Promise<unknown> {
  return requestCurrentUser();
}

export function logout(): Promise<void> {
  return logoutAccount();
}
