export type LoginValues = {
  email: string
  password: string
}

export type LoginFormProps = {
  onSuccess?: (values: LoginValues) => void
}
