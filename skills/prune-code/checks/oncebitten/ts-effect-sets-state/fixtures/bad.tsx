import { useEffect, useState } from "react";

export function Total({ items }: { items: number[] }) {
  const [total, setTotal] = useState(0);
  useEffect(() => {
    setTotal(items.reduce((a, b) => a + b, 0));
  }, [items]);
  return <span>{total}</span>;
}
