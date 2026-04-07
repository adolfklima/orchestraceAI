# Form Component Patterns

## React Hook Form + Zod
```tsx
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";

const schema = z.object({
  email: z.string().email("Invalid email"),
  password: z.string().min(8, "Min 8 characters"),
});

type FormData = z.infer<typeof schema>;

export function LoginForm() {
  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
  });

  const onSubmit = (data: FormData) => {
    console.log(data);
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div>
        <label className="block text-sm font-medium">Email</label>
        <input
          {...register("email")}
          className="mt-1 block w-full rounded-md border-gray-300"
        />
        {errors.email && (
          <p className="text-red-500 text-sm">{errors.email.message}</p>
        )}
      </div>
      
      <button type="submit" className="btn-primary">
        Submit
      </button>
    </form>
  );
}
```

## Input Components

### Text Input
```tsx
interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label: string;
  error?: string;
}

export function Input({ label, error, ...props }: InputProps) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700">
        {label}
      </label>
      <input
        className={cn(
          "mt-1 block w-full rounded-md shadow-sm",
          error ? "border-red-500" : "border-gray-300"
        )}
        {...props}
      />
      {error && <p className="mt-1 text-sm text-red-500">{error}</p>}
    </div>
  );
}
```

### Select
```tsx
export function Select({ label, options, error, ...props }) {
  return (
    <div>
      <label className="block text-sm font-medium">{label}</label>
      <select className="mt-1 block w-full rounded-md" {...props}>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
}
```

### Checkbox
```tsx
export function Checkbox({ label, ...props }) {
  return (
    <label className="flex items-center gap-2">
      <input type="checkbox" className="rounded" {...props} />
      <span className="text-sm">{label}</span>
    </label>
  );
}
```

## Accessibility Checklist
- [ ] All inputs have labels (visible or aria-label)
- [ ] Error messages linked with aria-describedby
- [ ] Required fields marked with aria-required
- [ ] Focus states visible
- [ ] Form errors announced to screen readers
