export interface ToolCall {
  name: string;
  args: Record<string, unknown>;
}

export function toolName(call: ToolCall): string {
  return call.name;
}
