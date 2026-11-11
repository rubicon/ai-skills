declare module 'claude-code' {
  interface PluginState {
    switchboard: {
      pending: Shaped<string[]>
      errors: Shaped<Record<string, string>>
    }
  }
}
