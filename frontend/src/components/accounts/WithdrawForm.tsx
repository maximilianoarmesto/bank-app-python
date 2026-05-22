"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { withdrawFunds } from "@/services/accountService";

const schema = z.object({
  amount: z.coerce.number().positive("Amount must be positive"),
  description: z.string().optional(),
});

type FormValues = z.infer<typeof schema>;

interface Props {
  accountId: string;
  currency: string;
}

export function WithdrawForm({ accountId, currency }: Props) {
  const queryClient = useQueryClient();

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const mutation = useMutation({
    mutationFn: (values: FormValues) =>
      withdrawFunds(accountId, { amount: values.amount, currency, description: values.description }),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["account", accountId] });
      await queryClient.invalidateQueries({ queryKey: ["transactions", accountId] });
      reset();
    },
  });

  return (
    <div className="card">
      <h2 className="mb-5 text-base font-semibold text-gray-900">Withdraw Funds</h2>
      <form onSubmit={handleSubmit((v) => mutation.mutate(v))} className="space-y-4">
        <div>
          <label className="mb-1 block text-xs font-medium text-gray-700">
            Amount ({currency})
          </label>
          <input {...register("amount")} type="number" step="0.01" className="input-field" />
          {errors.amount && (
            <p className="mt-1 text-xs text-danger-600">{errors.amount.message}</p>
          )}
        </div>
        <div>
          <label className="mb-1 block text-xs font-medium text-gray-700">
            Description <span className="text-gray-400">(optional)</span>
          </label>
          <input {...register("description")} className="input-field" />
        </div>
        <button type="submit" className="btn-primary" disabled={mutation.isPending}>
          {mutation.isPending ? "Processing…" : "Withdraw"}
        </button>
        {mutation.isSuccess && (
          <p className="text-xs text-success-600">Withdrawal successful!</p>
        )}
        {mutation.isError && (
          <p className="text-xs text-danger-600">{(mutation.error as Error).message}</p>
        )}
      </form>
    </div>
  );
}
