import { zodResolver } from '@hookform/resolvers/zod';
import type { ReactElement } from 'react';
import { Controller, useForm } from 'react-hook-form';
import { Button, Form, Input, Label, Text, YStack } from 'tamagui';

import { signInSchema, type SignInValues } from './sign-in-schema';

type SignInFormProps = Readonly<{
  onSubmit: (values: SignInValues) => Promise<void>;
}>;

/** Collects and validates email credentials without owning authentication flow. */
export function SignInForm({ onSubmit }: SignInFormProps): ReactElement {
  const {
    control,
    handleSubmit,
    formState: { isSubmitting },
  } = useForm<SignInValues>({
    defaultValues: {
      email: '',
      password: '',
    },
    resolver: zodResolver(signInSchema),
  });

  return (
    <Form gap="$4" onSubmit={handleSubmit(onSubmit)} width="100%">
      <Controller
        control={control}
        name="email"
        render={({ field: { onBlur, onChange, value }, fieldState: { error } }) => (
          <YStack gap="$2">
            <Label htmlFor="sign-in-email">Email</Label>
            <Input
              autoCapitalize="none"
              autoComplete="email"
              id="sign-in-email"
              keyboardType="email-address"
              onBlur={onBlur}
              onChangeText={onChange}
              textContentType="emailAddress"
              value={value}
            />
            {error?.message ? (
              <Text color="$red10" fontSize="$2">
                {error.message}
              </Text>
            ) : null}
          </YStack>
        )}
      />

      <Controller
        control={control}
        name="password"
        render={({ field: { onBlur, onChange, value }, fieldState: { error } }) => (
          <YStack gap="$2">
            <Label htmlFor="sign-in-password">Password</Label>
            <Input
              autoCapitalize="none"
              autoComplete="current-password"
              id="sign-in-password"
              onBlur={onBlur}
              onChangeText={onChange}
              secureTextEntry
              textContentType="password"
              value={value}
            />
            {error?.message ? (
              <Text color="$red10" fontSize="$2">
                {error.message}
              </Text>
            ) : null}
          </YStack>
        )}
      />

      <Form.Trigger asChild>
        <Button disabled={isSubmitting}>{isSubmitting ? 'Signing in…' : 'Sign in'}</Button>
      </Form.Trigger>
    </Form>
  );
}
