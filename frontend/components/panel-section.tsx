import type { ReactNode } from "react";

export function PanelSection({
  title,
  icon,
  children,
}: {
  title: string;
  icon?: ReactNode;
  children: ReactNode;
}) {
  return (
    <div className="mb-6">
      <div className="mb-2 flex items-center gap-2 text-sm font-semibold text-zinc-700">
        {icon}
        {title}
      </div>
      {children}
    </div>
  );
}
