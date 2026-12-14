export function Total({ items }: { items: number[] }) {
  const total = items.reduce((a, b) => a + b, 0);
  return <span>{total}</span>;
}
