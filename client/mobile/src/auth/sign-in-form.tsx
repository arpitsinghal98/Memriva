import { zodResolver } from '@hookform/resolvers/zod';
import type { ReactElement } from 'react';
import { Controller, useForm, type SubmitHandler } from 'react-hook-form';
import { Button, Form, Input, Label, Paragraph, Spinner, YStack } from 'tamagui';
import { z } from 'zod';

import { signInWithEmailPassword } from '@/auth/auth-actions';

const signInSchema = z.object({
  email: z
    .string()
    .trim()
    .min(1, 'Email is required.')
    .email('Enter a valid email address.'),
  password: z.string().min(1, 'Password is required.'),
});

/** Values collected before Zod normalizes and validates the form. */
type SignInFormInput = z.input<typeof signInSchema>;

/** Validated credentials accepted by the Firebase sign-in action. */
type SignInFormValues = z.output<typeof signInSchema>;

/** Minimal shape needed to inspect a Firebase error without unsafe casting. */
interface ErrorWithCode {
  readonly code: string;
}

/**
 * Determines whether an unknown failure contains a usable error code.
 *
 * @param error - Unknown value rejected by Firebase authentication.
 * @returns Whether the value exposes a string error code.
 */
function hasErrorCode(error: unknown): error is ErrorWithCode {
  return (
    typeof error === 'object' &&
    error !== null &&
    'code' in error &&
    typeof error.code === 'string'
  );
}

/**
 * Converts Firebase failures into safe messages suitable for the sign-in form.
 *
 * Credential failures deliberately use the same message so the interface does
 * not reveal whether an email address is registered with Memriva.
 *
 * @param error - Unknown failure produced while authenticating.
 * @returns A user-facing authentication error message.
 */
function getSignInErrorMessage(error: unknown): string {
  if (!hasErrorCode(error)) {
    return 'Unable to sign in. Please try again.';
  }

  switch (error.code) {
    case 'auth/invalid-credential':
    case 'auth/user-not-found':
    case 'auth/wrong-password':
      return 'The email or password is incorrect.';
    case 'auth/invalid-email':
      return 'Enter a valid email address.';
    case 'auth/user-disabled':
      return 'This account has been disabled.';
    case 'auth/network-request-failed':
      return 'Check your internet connection and try again.';
    case 'auth/too-many-requests':
      return 'Too many attempts. Please wait and try again.';
    default:
      return 'Unable to sign in. Please try again.';
  }
}

/**
 * Authenticates an existing Memriva user with email and password.
 *
 * Tamagui supplies the accessible interface components, React Hook Form owns
 * field and submission state, and Zod prevents invalid values from reaching
 * Firebase. Successful authentication is observed by {@link AuthProvider}, so
 * this component does not perform navigation itself.
 *
 * @returns The email-and-password sign-in form.
 */
export function SignInForm(): ReactElement {
  const {
    clearErrors,
    control,
    formState: { errors, isSubmitting },
    handleSubmit,
    setError,
  } = useForm<SignInFormInput, undefined, SignInFormValues>({
    defaultValues: {
      email: '',
      password: '',
    },
    resolver: zodResolver(signInSchema),
  });

  const signIn: SubmitHandler<SignInFormValues> = async (values) => {
    clearErrors('root');

    try {
      await signInWithEmailPassword(values);
    } catch (error: unknown) {
      setError('root', {
        message: getSignInErrorMessage(error),
        type: 'server',
      });
    }
  };

  const submitForm = handleSubmit(signIn);

  return (
    <Form gap="$5" onSubmit={() => void submitForm()} width="100%">
      <YStack gap="$2">
        <Label htmlFor="sign-in-email">Email</Label>
        <Controller
          control={control}
          name="email"
          render={({ field: { onBlur, onChange, ref, value } }) => (
            <Input
              ref={ref}
              aria-describedby={errors.email ? 'sign-in-email-error' : undefined}
              aria-invalid={errors.email ? 'true' : 'false'}
              autoCapitalize="none"
              autoComplete="email"
              autoCorrect={false}
              disabled={isSubmitting}
              enterKeyHint="next"
              id="sign-in-email"
              onBlur={onBlur}
              onChangeText={onChange}
              placeholder="name@example.com"
              size="$5"
              type="email"
              value={value}
            />
          )}
        />
        {errors.email?.message ? (
          <Paragraph id="sign-in-email-error" color="$red10" role="alert" size="$2">
            {errors.email.message}
          </Paragraph>
        ) : null}
      </YStack>

      <YStack gap="$2">
        <Label htmlFor="sign-in-password">Password</Label>
        <Controller
          control={control}
          name="password"
          render={({ field: { onBlur, onChange, ref, value } }) => (
            <Input
              ref={ref}
              aria-describedby={errors.password ? 'sign-in-password-error' : undefined}
              aria-invalid={errors.password ? 'true' : 'false'}
              autoCapitalize="none"
              autoComplete="current-password"
              autoCorrect={false}
              disabled={isSubmitting}
              enterKeyHint="done"
              id="sign-in-password"
              onBlur={onBlur}
              onChangeText={onChange}
              onSubmitEditing={() => void submitForm()}
              placeholder="Password"
              size="$5"
              type="password"
              value={value}
            />
          )}
        />
        {errors.password?.message ? (
          <Paragraph id="sign-in-password-error" color="$red10" role="alert" size="$2">
            {errors.password.message}
          </Paragraph>
        ) : null}
      </YStack>

      <Form.Trigger asChild>
        <Button disabled={isSubmitting} size="$5">
          {isSubmitting ? <Spinner /> : null}
          {isSubmitting ? 'Signing in…' : 'Sign in'}
        </Button>
      </Form.Trigger>

      {errors.root?.message ? (
        <Paragraph color="$red10" role="alert" size="$2" text="center">
          {errors.root.message}
        </Paragraph>
      ) : null}
    </Form>
  );
}
