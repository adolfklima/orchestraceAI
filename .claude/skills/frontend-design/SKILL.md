---
name: frontend-design
description: >
  Creates React/Vue components with Tailwind CSS, shadcn/ui patterns,
  and accessibility best practices. Use for: UI components, forms, layouts,
  landing pages, dashboards. Triggers: component, UI, Tailwind, React, Vue.
---

# Frontend Design Skill

## Quick Component Pattern

```tsx
import { forwardRef } from 'react';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib/utils';

const buttonVariants = cva(
  'inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 disabled:pointer-events-none disabled:opacity-50',
  {
    variants: {
      variant: {
        default: 'bg-primary text-primary-foreground hover:bg-primary/90',
        outline: 'border border-input bg-background hover:bg-accent',
        ghost: 'hover:bg-accent hover:text-accent-foreground',
      },
      size: {
        default: 'h-10 px-4 py-2',
        sm: 'h-9 px-3',
        lg: 'h-11 px-8',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  }
);

interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => (
    <button
      className={cn(buttonVariants({ variant, size, className }))}
      ref={ref}
      {...props}
    />
  )
);
Button.displayName = 'Button';

export { Button, buttonVariants };
```

## Gotchas (Claude failure points)

1. **forwardRef**: Always use for reusable components
2. **displayName**: Set after forwardRef for DevTools
3. **cn()**: Use for className merging (clsx + tailwind-merge)
4. **Accessibility**: Include aria-labels, focus states, keyboard nav

## Guidelines
- Use Tailwind utility classes, no custom CSS unless necessary
- Components must be accessible (WCAG 2.1 AA)
- Test with @testing-library/react

## For Details

- Component patterns: `references/components.md`
- Layout patterns: `references/layouts.md`
- Form patterns: `references/forms.md`
- Accessibility checklist: `references/a11y.md`
