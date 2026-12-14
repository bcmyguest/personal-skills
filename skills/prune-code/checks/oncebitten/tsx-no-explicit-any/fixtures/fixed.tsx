interface ToolCall {
  name: string;
}

export function ToolName({ call }: { call: ToolCall }) {
  return <span>{call.name}</span>;
}
