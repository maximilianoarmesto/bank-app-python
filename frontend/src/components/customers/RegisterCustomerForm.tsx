"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { registerCustomer } from "@/services/customerService";

const schema = z.object({
  first_name: z.string().min(1, "Required"),
  last_name: z.string().min(1, "Required"),
  email: z.string().email("Invalid email"),
  date_of_birth: z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Use YYYY-MM-DD"),
  national_id: z.string().min(1, "Required"),
  phone_number: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

interface Props {
  onSuccess: () => void;
}

export function RegisterCustomerForm({ onSuccess }: Props) {
  const queryClient = useQueryClient();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const mutation = useMutation({
    mutationFn: registerCustomer,
    onSuccess: async (customer) => {
      await queryClient.invalidateQueries({ queryKey: ["customer", customer.customer_id] });
      reset();
      onSuccess();
    },
  });

  const onSubmit = (values: FormValues) => mutation.mutate(values);

  return (
    <div className="card">
      <h2 className="mb-5 text-base font-semibold text-gray-900">Register New Customer</h2>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="mb-1 block text-xs font-medium text-gray-700">First name</label>
            <input {...register("first_name")} className="input-field" />
            {errors.first_name && (
              <p className="mt-1 text-xs text-danger-600">{errors.first_name.message}</p>
            )}
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-gray-700">Last name</label>
            <input {...register("last_name")} className="input-field" />
            {errors.last_name && (
              <p className="mt-1 text-xs text-danger-600">{errors.last_name.message}</p>
            )}
          </div>
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-gray-700">Email</label>
          <input {...register("email")} type="email" className="input-field" />
          {errors.email && (
            <p className="mt-1 text-xs text-danger-600">{errors.email.message}</p>
          )}
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-gray-700">Date of birth</label>
          <input {...register("date_of_birth")} type="date" className="input-field" />
          {errors.date_of_birth && (
            <p className="mt-1 text-xs text-danger-600">{errors.date_of_birth.message}</p>
          )}
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-gray-700">National ID</label>
          <input {...register("national_id")} className="input-field" />
          {errors.national_id && (
            <p className="mt-1 text-xs text-danger-600">{errors.national_id.message}</p>
          )}
        </div>

        <div>
          <label className="mb-1 block text-xs font-medium text-gray-700">
            Phone number <span className="text-gray-400">(optional)</span>
          </label>
          <input {...register("phone_number")} type="tel" className="input-field" />
        </div>

        <div className="flex items-center gap-3 pt-2">
          <button type="submit" className="btn-primary" disabled={mutation.isPending}>
            {mutation.isPending ? "Registering…" : "Register Customer"}
          </button>
          {mutation.isError && (
            <p className="text-xs text-danger-600">{(mutation.error as Error).message}</p>
          )}
          {mutation.isSuccess && (
            <p className="text-xs text-success-600">Customer registered successfully!</p>
          )}
        </div>
      </form>
    </div>
  );
}
