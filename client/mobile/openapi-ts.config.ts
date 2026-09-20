import { defineConfig } from '@hey-api/openapi-ts';

/** Generate the mobile API client from FastAPI's live OpenAPI contract. */
export default defineConfig({
  input: 'http://127.0.0.1:8000/openapi.json',
  output: './api/generated',
  plugins: [
    {
      baseUrl: false,
      name: '@hey-api/client-fetch',
      throwOnError: true,
    },
    '@hey-api/typescript',
    {
      compatibilityVersion: 4,
      dates: {
        offset: true,
      },
      name: 'zod',
    },
    {
      name: '@hey-api/sdk',
      validator: {
        request: 'zod',
        response: 'zod',
      },
    },
  ],
});
