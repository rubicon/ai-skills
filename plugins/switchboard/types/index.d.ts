declare module 'claude-code' {
  interface PluginState {
    switchboard: { pending: Shaped<string[]> }
  }
}
