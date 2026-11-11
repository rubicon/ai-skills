declare module 'claude-code' {
  interface PluginState {
    'breaker-box-mod': {
      pending: Shaped<string[]>
      errors: Shaped<Record<string, string>>
    }
  }
}
