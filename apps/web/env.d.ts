/// <reference types="astro/client" />

interface ImportMetaEnv {
  readonly PUBLIC_SITE_URL: string;
  readonly PUBLIC_API_URL: string;
  readonly PUBLIC_APP_API_KEY: string;
  readonly PUBLIC_WHATSAPP_NUMBER: string;
  readonly PUBLIC_COMPANY_NAME: string;
  readonly PUBLIC_COMPANY_CUIT: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

declare namespace App {
  interface Locals {
    locale: 'es' | 'pt';
  }
}