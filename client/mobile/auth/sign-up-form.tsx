import { zodResolver } from '@hookform/resolvers/zod';
import type { ReactElement } from 'react';
import { Controller, useForm } from 'react-hook-form';
import { Button, Form, Input, Label, Text, YStack } from 'tamagui';

import { signUpSchema, type SignUpValues } from './schema';

type SignUpFormProps = Readonly<{
  onSubmit: (values: SignUpValues) => Promise<void>;
}>;

/** Collects and validates credentials without owning account creation. */
export function SignUpForm({ onSubmit }: SignUpFormProps): ReactElement {
  const {
    control,
    handleSubmit,
    formState: { isSubmitting },
  } = useForm<SignUpValues>({
    defaultValues: {
      confirmPassword: '',
      email: '',
      password: '',
    },
    resolver: zodResolver(signUpSchema),
  });

  return (
    <Form gap="$4" onSubmit={handleSubmit(onSubmit)} width="100%">
      <Controller
        control={control}
        name="email"
        render={({ field: { onBlur, onChange, value }, fieldState: { error } }) => (
          <YStack gap="$2">
            <Label htmlFor="sign-up-email">Email</Label>
            <Input
              autoCapitalize="none"
              autoComplete="email"
              id="sign-up-email"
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
            <Label htmlFor="sign-up-password">Password</Label>
            <Input
              autoCapitalize="none"
              autoComplete="new-password"
              id="sign-up-password"
              onBlur={onBlur}
              onChangeText={onChange}
              secureTextEntry
              textContentType="newPassword"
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
        name="confirmPassword"
        render={({ field: { onBlur, onChange, value }, fieldState: { error } }) => (
          <YStack gap="$2">
            <Label htmlFor="sign-up-confirm-password">Confirm password</Label>
            <Input
              autoCapitalize="none"
              autoComplete="new-password"
              id="sign-up-confirm-password"
              onBlur={onBlur}
              onChangeText={onChange}
              secureTextEntry
              textContentType="newPassword"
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
        <Button disabled={isSubmitting}>
          {isSubmitting ? 'Creating account…' : 'Create account'}
        </Button>
      </Form.Trigger>
    </Form>
  );
}
