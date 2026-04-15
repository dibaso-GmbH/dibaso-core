declare global {
  namespace App {
    interface Locals {
      backendAuthHeaders: Record<string, string>;
    }
  }
}

export {};
