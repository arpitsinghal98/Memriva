import { z } from 'zod';

const emailSchema = z
  .string()
  .trim()
  .min(1, 'Email is required.')
  .pipe(z.email('Enter a valid email address.'));

/** Validates and normalizes credentials submitted by the sign-in form. */
export const signInSchema = z.object({
  email: emailSchema,
  password: z.string().min(1, 'Password is required.'),
});

export type SignInValues = z.infer<typeof signInSchema>;
