import { cn } from '../../utils/constants';

export default function Card({ className, children, ...props }) {
  return (
    <div
      {...props}
      className={cn(
        'rounded-2xl border border-slate-800 bg-slate-900/70 p-6 backdrop-blur',
        className
      )}
    >
      {children}
    </div>
  );
}
